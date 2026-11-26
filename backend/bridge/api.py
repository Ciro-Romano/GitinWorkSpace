import platform

from backend.core.version import APP_NAME, APP_VERSION


class DesktopBridge:
    """Public desktop application API."""

    def get_app_info(self) -> dict[str, str]:
        """Return application and runtime information."""
        return {
            "name": APP_NAME,
            "version": APP_VERSION,
            "platform": platform.system(),
            "python_version": platform.python_version(),
        }
