from collections.abc import Callable, Iterator
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from typing import Any

import pytest

from penzo.feed import Feed, FeedError, FeedUnavailableError
from penzo.feed._download import _download
from penzo.importers._profiles import _load


def _script(name: str) -> Any:
    """Load a script of ``packages/core/scripts/feed``, which is not an installed package."""
    path = Path(__file__).parents[3] / "scripts" / "feed" / f"{name}.py"
    spec = spec_from_file_location(f"_feed_{name}", path)
    assert spec is not None
    assert spec.loader is not None
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_build, _keygen = _script("build"), _script("keygen")

# A function that publishes the feed and returns its folder, and the keys that trust it.
_Signed = tuple[Callable[..., Path], dict[str, str]]


def _monzo(read: Callable[[str], bytes | None]) -> bytes:
    data = read(_ID)
    assert data is not None
    return data


_KID = "test"
_ID = "gb/monzo"


@pytest.fixture(autouse=True)
def _bundled_only() -> Iterator[None]:
    yield
    _load._use_downloaded({})


@pytest.fixture
def signed(tmp_path: Path) -> _Signed:
    """A published feed whose Monzo profile is newer than the bundled one."""
    from base64 import b64decode

    line = _keygen.generate(_KID, tmp_path / "key")
    keys = {_KID: line.split('"')[3]}
    key = b64decode((tmp_path / "key").read_bytes())
    newer = _monzo(_load._bundled).replace(b'banks = ["Monzo"]', b'banks = ["Monzo", "Monzo Flex"]')

    def publish(release: str | None = "9.0.0", profile: bytes = newer) -> Path:
        output = tmp_path / "site"
        with pytest.MonkeyPatch.context() as patch:
            files = {**_build._files(), _ID: profile.replace(b"\r\n", b"\n")}
            patch.setattr(_build, "_files", lambda: files)
            _build.build(output, key, _KID, release, keys)
        return output

    return publish, keys


def _feed(folder: Path, site: Path, keys: dict[str, str]) -> Feed:
    def download(url: str, max_bytes: int, timeout: float) -> bytes:
        return (site / url.split("/feed/v1/")[1]).read_bytes()

    return Feed(folder, keys=keys, download=download)


def test_check_install_and_load(tmp_path: Path, signed: _Signed) -> None:
    publish, keys = signed
    feed = _feed(tmp_path / "data", publish(), keys)

    found = feed.check()
    assert [p.id for p in found.profiles] == [_ID]
    assert found.release_url is not None
    assert found.release_url.endswith("/releases/tag/v9.0.0")
    assert _ID not in _load._downloaded

    assert feed.install().profiles == ()
    assert b"Monzo Flex" in _monzo(_load._current)

    _load._use_downloaded({})
    feed._load()
    assert b"Monzo Flex" in _monzo(_load._current)


def test_tampered_files_are_not_used(tmp_path: Path, signed: _Signed) -> None:
    publish, keys = signed
    site = publish()
    feed = _feed(tmp_path / "data", site, keys)
    feed.install()

    installed = tmp_path / "data" / "feed" / "installed" / "profiles" / f"{_ID}.toml"
    installed.write_bytes(installed.read_bytes() + b"# changed")
    feed._load()
    assert _load._downloaded == {}

    (site / "manifest.json").write_bytes((site / "manifest.json").read_bytes() + b" ")
    with pytest.raises(FeedError, match="signature"):
        feed.check()


def test_wrong_profile_and_old_feed_are_refused(tmp_path: Path, signed: _Signed) -> None:
    publish, keys = signed
    site = publish()
    feed = _feed(tmp_path / "data", site, keys)
    profile = site / "profiles" / f"{_ID}.toml"
    profile.write_bytes(profile.read_bytes().replace(b"Flex", b"Flux"))
    with pytest.raises(FeedError, match="does not match"):
        feed.install()
    assert not (tmp_path / "data" / "feed" / "installed").exists()

    feed._store._save(sequence=2**40)
    with pytest.raises(FeedError, match="older"):
        feed.check()


def test_auto_check_and_no_keys(tmp_path: Path) -> None:
    feed = Feed(tmp_path, keys={})
    assert feed.status() == (False, True, (), None, None)
    assert feed.set_auto_check(False).auto_check is False
    with pytest.raises(FeedError, match="not set up"):
        feed.check()


def test_only_https_is_read() -> None:
    with pytest.raises(FeedUnavailableError, match="HTTPS"):
        _download("http://example.com/manifest.json", 10, 1)
