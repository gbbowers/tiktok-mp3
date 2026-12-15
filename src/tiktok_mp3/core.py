"""Fetch TikTok metadata, extract audio to MP3 and write ID3 tags."""

from __future__ import annotations

import re
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp
from mutagen.id3 import APIC, COMM, ID3, TALB, TDRC, TIT2, TPE1, TXXX, WOAS, ID3NoHeaderError

ALLOWED_HOSTS = ("tiktok.com",)


class TikTokError(Exception):
    """A problem the user should see (bad URL, private video, etc.)."""


class InvalidURL(TikTokError):
    """The link itself is wrong, so the UI shows it on the URL field."""


@dataclass
class Tags:
    artist: str  # the creator
    title: str
    comment: str  # the full caption
    album: str = "TikTok"
    date: str = ""  # YYYY-MM-DD
    source_url: str = ""
    sound: str = ""  # the TikTok sound/track name, if any

    def to_dict(self) -> dict:
        return asdict(self)


def validate_url(url: str) -> str:
    url = (url or "").strip()
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme not in ("http", "https") or not any(
        host == h or host.endswith("." + h) for h in ALLOWED_HOSTS
    ):
        raise InvalidURL(
            "That isn't a TikTok link. Use one that starts with https://www.tiktok.com/ or https://vm.tiktok.com/."
        )
    return url


def _ydl_opts(**extra) -> dict:
    return {"quiet": True, "no_warnings": True, "noprogress": True, "noplaylist": True, **extra}


def fetch_info(url: str) -> dict:
    url = validate_url(url)
    try:
        with yt_dlp.YoutubeDL(_ydl_opts()) as ydl:
            return ydl.extract_info(url, download=False)
    except yt_dlp.utils.DownloadError as e:
        raise TikTokError(_clean_error(e)) from e


def tags_from_info(info: dict) -> Tags:
    # yt-dlp's TikTok fields: channel = display name, uploader = @handle.
    creator = info.get("channel") or info.get("creator") or ""
    handle = info.get("uploader") or ""
    caption = (info.get("description") or "").strip()
    # TikTok has no real titles: build one from the caption's first line,
    # minus the trailing #hashtags / @mentions.
    first = (caption or info.get("title") or "").strip().splitlines()
    first = first[0].strip() if first else ""
    title = re.sub(r"(\s*[#@]\S+)+\s*$", "", first).strip() or first
    title = title or f"TikTok {info.get('id', '')}"
    if len(title) > 80:
        title = title[:77].rstrip() + "…"
    d = info.get("upload_date") or ""
    date = f"{d[:4]}-{d[4:6]}-{d[6:8]}" if len(d) == 8 else ""
    sound = info.get("track") or ""
    if sound and info.get("artists"):
        sound = f"{', '.join(info['artists'])} – {sound}"
    return Tags(
        artist=creator or handle,
        title=title,
        comment=caption,
        date=date,
        source_url=info.get("webpage_url") or "",
        sound=sound,
    )


def preview(url: str) -> dict:
    info = fetch_info(url)
    return {
        "tags": tags_from_info(info).to_dict(),
        "thumbnail": info.get("thumbnail"),
        "duration": info.get("duration"),
        "handle": info.get("uploader"),
    }


def download_mp3(url: str, tags: Tags | None = None, bitrate: str = "192") -> tuple[str, bytes]:
    """Download, convert and tag. Returns (filename, mp3 bytes)."""
    url = validate_url(url)
    with tempfile.TemporaryDirectory(prefix="tiktok-mp3-") as tmp:
        opts = _ydl_opts(
            format="bestaudio/best",
            outtmpl=str(Path(tmp) / "%(id)s.%(ext)s"),
            writethumbnail=True,
            postprocessors=[
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": bitrate},
                {"key": "FFmpegThumbnailsConvertor", "format": "jpg", "when": "before_dl"},
            ],
        )
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
        except yt_dlp.utils.DownloadError as e:
            raise TikTokError(_clean_error(e)) from e

        mp3 = next(Path(tmp).glob("*.mp3"), None)
        if mp3 is None:
            raise TikTokError("Couldn't extract audio from that video.")
        cover = next(Path(tmp).glob("*.jpg"), None)

        tags = tags or tags_from_info(info)
        if not tags.source_url:
            tags.source_url = info.get("webpage_url") or url
        write_tags(mp3, tags, cover)
        return filename_for(tags), mp3.read_bytes()


def write_tags(path: Path, tags: Tags, cover: Path | None = None) -> None:
    try:
        id3 = ID3(path)
    except ID3NoHeaderError:
        id3 = ID3()
    for frame in ("TIT2", "TPE1", "TALB", "COMM", "TDRC", "TXXX", "APIC"):
        id3.delall(frame)  # drop container junk ffmpeg copied over
    id3.add(TIT2(encoding=3, text=tags.title))
    id3.add(TPE1(encoding=3, text=tags.artist))
    if tags.album:
        id3.add(TALB(encoding=3, text=tags.album))
    if tags.comment:
        id3.add(COMM(encoding=3, lang="eng", desc="", text=tags.comment))
    if tags.date:
        id3.add(TDRC(encoding=3, text=tags.date))
    if tags.source_url:
        id3.add(WOAS(url=tags.source_url))
    if tags.sound:
        id3.add(TXXX(encoding=3, desc="TikTok Sound", text=tags.sound))
    if cover and cover.exists():
        id3.add(APIC(encoding=3, mime="image/jpeg", type=3, desc="Cover", data=cover.read_bytes()))
    id3.save(path, v2_version=3)  # v2.3 for the widest player support


def filename_for(tags: Tags) -> str:
    name = f"{tags.artist} - {tags.title}" if tags.artist else tags.title
    name = re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", name)
    name = re.sub(r"\s+", " ", name).strip(" .")[:120] or "tiktok"
    return f"{name}.mp3"


def _clean_error(e: Exception) -> str:
    msg = re.sub(r"\x1b\[[0-9;]*m", "", str(e))
    return msg.removeprefix("ERROR: ").strip() or "Download failed."
