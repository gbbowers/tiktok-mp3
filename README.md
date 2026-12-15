# tiktok-mp3

A local web app: paste a TikTok link, review the ID3 tags, and download the audio as an MP3.

## Run

Needs [uv](https://docs.astral.sh/uv/) and `ffmpeg` (`brew install ffmpeg`).

```bash
uv run tiktok-mp3            # opens http://127.0.0.1:5055
uv run tiktok-mp3 --port 8080 --no-browser
```

## Tags written (ID3 v2.3)

| Frame | Source |
|---|---|
| TPE1 Artist | Creator's display name (falls back to the @handle) |
| TIT2 Title | First line of the caption, minus trailing #hashtags/@mentions |
| COMM Comment | Full caption |
| TALB Album | `TikTok` (editable) |
| TDRC Date | Upload date |
| APIC Cover | Video thumbnail |
| WOAS | Source URL |
| TXXX "TikTok Sound" | Sound/track name |

Every field can be edited in the UI before downloading.

## Layout

- `src/tiktok_mp3/core.py`: yt-dlp download, ffmpeg MP3 extraction, mutagen tagging
- `src/tiktok_mp3/web.py`: Flask API (`/api/info`, `/api/download`)
- `src/tiktok_mp3/static/index.html`: the UI

## Notes

- TikTok changes often. If downloads break, update yt-dlp with `uv lock --upgrade-package yt-dlp`.
- Some posts are geo- or IP-blocked; yt-dlp's error is shown in the UI.
- The server only binds to 127.0.0.1, and only tiktok.com URLs are accepted.
- Only download content you have the right to use.
