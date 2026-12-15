import argparse
import os
import webbrowser


def main() -> None:
    parser = argparse.ArgumentParser(description="TikTok → tagged MP3, as a local web app.")
    parser.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8742)))
    parser.add_argument("--no-browser", action="store_true", help="don't open a browser tab")
    args = parser.parse_args()

    from .web import app

    url = f"http://127.0.0.1:{args.port}"
    if not args.no_browser:
        webbrowser.open(url)
    print(f"TikTok → MP3 running at {url}  (Ctrl+C to stop)")
    app.run(host=args.host, port=args.port)
