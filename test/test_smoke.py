from corvo_nfse import VERSION, __version__


def test_version() -> None:
    assert VERSION == "0.6.0"
    assert __version__ == VERSION
