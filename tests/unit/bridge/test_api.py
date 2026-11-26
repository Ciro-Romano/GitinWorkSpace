import platform

from backend.bridge.api import DesktopBridge
from backend.core.version import APP_NAME, APP_VERSION


def test_app_info():
    bridge = DesktopBridge()
    info = bridge.get_app_info()

    assert info["name"] == APP_NAME
    assert info["version"] == APP_VERSION
    assert info["platform"] == platform.system()
    assert info["python_version"] == platform.python_version()


def test_app_info_contract():
    bridge = DesktopBridge()
    info = bridge.get_app_info()

    assert set(info) == {
        "name",
        "version",
        "platform",
        "python_version",
    }

    assert all(isinstance(value, str) for value in info.values())
