import argparse
import os
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path
from typing import Optional, Sequence

from . import __version__


def default_data_directory() -> Path:
    if sys.platform == "win32":
        root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return root / "SquatProof"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "SquatProof"
    root = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return root / "squatproof"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="squatproof",
        description="启动本地杠铃深蹲视频分析器并打开浏览器。",
    )
    parser.add_argument("--host", default="127.0.0.1", help="监听地址，默认仅本机可访问")
    parser.add_argument("--port", default=8765, type=int, help="监听端口，默认 8765")
    parser.add_argument("--no-browser", action="store_true", help="启动后不自动打开浏览器")
    parser.add_argument("--data-dir", type=Path, help="视频与分析产物的本地保存目录")
    parser.add_argument("--version", action="version", version="SquatProof %s" % __version__)
    return parser


def _open_when_ready(url: str) -> None:
    health_url = url.rstrip("/") + "/api/health"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(80):
        try:
            with opener.open(health_url, timeout=0.3) as response:
                if response.status == 200:
                    webbrowser.open(url)
                    return
        except (OSError, urllib.error.URLError):
            time.sleep(0.15)


def main(argv: Optional[Sequence[str]] = None) -> None:
    args = build_parser().parse_args(argv)
    if not 1 <= args.port <= 65535:
        raise SystemExit("端口必须在 1–65535 之间。")
    data_directory = (args.data_dir or default_data_directory()).expanduser().resolve()
    data_directory.mkdir(parents=True, exist_ok=True)
    os.environ["SQUATPROOF_DATA_DIR"] = str(data_directory)
    matplotlib_directory = data_directory / "cache" / "matplotlib"
    matplotlib_directory.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(matplotlib_directory))

    import uvicorn

    display_host = "127.0.0.1" if args.host in {"0.0.0.0", "::"} else args.host
    url = "http://%s:%d" % (display_host, args.port)
    if not args.no_browser:
        threading.Thread(target=_open_when_ready, args=(url,), daemon=True).start()

    print("SquatProof 已启动：%s" % url)
    print("本地数据目录：%s" % data_directory)
    print("按 Ctrl+C 停止服务。")
    uvicorn.run("squatproof.main:app", host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
