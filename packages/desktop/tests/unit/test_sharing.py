"""What the desktop app offers the Remote add-on."""

import pytest

from penzo_desktop._sharing import _DesktopHost


@pytest.mark.parametrize(
    "path",
    [
        "/api/window",
        "/api/window/close",
        "/api/bridge/open_files",
        "/api/v1/addons/actions/remote.start",
        "/api/v1/addons/actions/remote.status",
    ],
)
def test_the_window_and_sharing_stay_on_this_computer(path: str) -> None:
    assert _DesktopHost().refused(path)


@pytest.mark.parametrize("path", ["/", "/api/bridge/get_theme", "/api/v1/transactions"])
def test_the_rest_is_shared(path: str) -> None:
    assert not _DesktopHost().refused(path)


def test_only_statement_uploads_may_be_large() -> None:
    assert _DesktopHost().body_limit("/api/v1/transactions") is None
