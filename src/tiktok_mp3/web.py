"""Local web UI: paste a TikTok link, review the tags, download the MP3."""

from __future__ import annotations

from urllib.parse import quote

from flask import Flask, Response, jsonify, request, send_from_directory

from .core import InvalidURL, Tags, TikTokError, download_mp3, preview

app = Flask(__name__, static_folder="static", static_url_path="/static")


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/info")
def api_info():
    url = (request.get_json(silent=True) or {}).get("url", "")
    try:
        return jsonify(preview(url))
    except TikTokError as e:
        return _error(e)


@app.post("/api/download")
def api_download():
    body = request.get_json(silent=True) or {}
    t = body.get("tags") or {}
    tags = None
    if t:
        tags = Tags(
            artist=str(t.get("artist", "")).strip(),
            title=str(t.get("title", "")).strip(),
            comment=str(t.get("comment", "")).strip(),
            album=str(t.get("album", "")).strip(),
            date=str(t.get("date", "")).strip(),
            source_url=str(t.get("source_url", "")).strip(),
            sound=str(t.get("sound", "")).strip(),
        )
    try:
        filename, data = download_mp3(body.get("url", ""), tags)
    except TikTokError as e:
        return _error(e)
    ascii_name = filename.encode("ascii", "ignore").decode() or "tiktok.mp3"
    return Response(
        data,
        mimetype="audio/mpeg",
        headers={
            "Content-Disposition": f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(filename)}"
        },
    )


def _error(e: TikTokError):
    body = {"error": str(e)}
    if isinstance(e, InvalidURL):
        body["field"] = "url"
    return jsonify(body), 400
