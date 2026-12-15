# tiktok-mp3

A local web app: paste a TikTok link, review the ID3 tags, and download the audio as an MP3.

## Run

Needs [uv](https://docs.astral.sh/uv/) and `ffmpeg` (`brew install ffmpeg`).

```bash
uv run tiktok-mp3            # opens http://127.0.0.1:8742
uv run tiktok-mp3 --port 8080 --no-browser
```

## Run with Docker

Needs a Docker engine and the Compose plugin. Docker Desktop and OrbStack include both. With
Homebrew's `docker` command-line tool, use Colima:

```bash
brew install colima docker-compose docker-buildx
colima start                 # or `brew services start colima` to start at login
```

Homebrew's plugins also need this in `~/.docker/config.json`, or `docker compose` won't be found:

```json
{ "cliPluginsExtraDirs": ["/opt/homebrew/lib/docker/cli-plugins"] }
```

Then:

```bash
docker compose up -d --build   # http://127.0.0.1:8742
docker compose logs -f
docker compose down
```

- The image includes ffmpeg and runs gunicorn as a non-root user, on a read-only filesystem.
- Settings go in a `.env` file next to `compose.yaml` (start from `.env.example`). Compose reads it
  automatically, and git ignores it, so `git pull` won't conflict with your changes.
  - `TIKTOK_MP3_BIND` (default `127.0.0.1`): set it to `0.0.0.0` to reach the app from other
    devices on your network.
  - `TIKTOK_MP3_PORT` (default `8742`): the port on the host.
- The app has no login. Keep it on your home network, or put it behind a reverse proxy with
  authentication (or a VPN such as Tailscale) before exposing it more widely.
- To update yt-dlp after TikTok changes something:
  `uv lock --upgrade-package yt-dlp && docker compose up -d --build`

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
- `src/tiktok_mp3/static/index.html`: the UI, built with the [Baseline](https://github.com/gbbowers/baseline) design system
- `src/tiktok_mp3/static/baseline/`: Baseline's CSS and icon sprite, copied in by
  `scripts/sync-baseline.sh [path-to-baseline]` (default `../baseline`). Re-run it after Baseline changes.
- `Dockerfile`, `compose.yaml`: container setup

## Notes

- TikTok changes often. If downloads break, update yt-dlp with `uv lock --upgrade-package yt-dlp`.
- Some posts are geo- or IP-blocked; yt-dlp's error is shown in the UI.
- The server only binds to 127.0.0.1, and only tiktok.com URLs are accepted.
- Only download content you have the right to use.

## Install on a Linux server

```bash
sudo apt install docker.io docker-compose-v2 git
sudo usermod -aG docker $USER        # then log out and back in
git clone https://github.com/gbbowers/tiktok-mp3.git && cd tiktok-mp3
cp .env.example .env && sed -i 's/^TIKTOK_MP3_BIND=.*/TIKTOK_MP3_BIND=0.0.0.0/' .env
docker compose up -d --build         # http://<server-ip>:8742
```

To update: `git pull && docker compose up -d --build`. The container restarts on its own after a reboot.
