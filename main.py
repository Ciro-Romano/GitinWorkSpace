
from pathlib import Path

import webview

from backend.bridge.api import DesktopBridge
from backend.core.bootstrap import bootstrap
from backend.core.version import APP_NAME, APP_VERSION


BASE_DIR = Path(__file__).resolve().parent
FRONTEND_PATH = BASE_DIR / "frontend" / "dist" / "index.html"


def main() -> None:
    """Initialize Gitin WorkSpace."""

    if not FRONTEND_PATH.is_file():
        raise FileNotFoundError(
            "Frontend not compiled. Run npm run build."
        )

    bootstrap()

    bridge = DesktopBridge()

    webview.create_window(
        title=f"{APP_NAME} — {APP_VERSION}",
        url=str(FRONTEND_PATH),
        js_api=bridge,
        width=1440,
        height=900,
        min_size=(1024, 640),
    )

    webview.start(gui="edgechromium", debug=False)


if __name__ == "__main__":
    main()
