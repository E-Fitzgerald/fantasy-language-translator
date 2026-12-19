import pytest

from fantasy_lang import config


@pytest.fixture
def tmp_data(tmp_path, monkeypatch):
    """Point every data folder at a temporary folder, so tests never touch data/."""
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(config, "CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.setattr(config, "MAPPINGS_DIR", str(tmp_path / "mappings"))
    monkeypatch.setattr(config, "AUDIO_DIR", str(tmp_path / "audio"))
    return tmp_path
