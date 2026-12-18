import penzo_package


def test_version_is_defined() -> None:
    assert isinstance(penzo_package.__version__, str)
