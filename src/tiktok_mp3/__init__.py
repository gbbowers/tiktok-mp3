import argparse
import webbrowser


def main() -> None:
    parser = argparse.ArgumentParser(description="TikTok → tagged MP3, as a local web app.")
    parser.add_argument("--port", type=int, default=5055)
    parser.add_argument("--no-browser", action="store_true", help="don't open a browser tab")
    args = parser.parse_args()

    from .web import app

    url = f"http://127.0.0.1:{args.port}"
    if not args.no_browser:
        webbrowser.open(url)
    print(f"TikTok → MP3 running at {url}  (Ctrl+C to stop)")
    app.run(host="127.0.0.1", port=args.port)
