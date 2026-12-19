import os
import pickle

from fantasy_lang import convert_old_data, storage


def test_mapping_round_trip(tmp_data):
    storage.save_mapping("eng", 3, {"p": "b"}, {"ɪ": "ə"})
    assert storage.mapping_exists("eng", 3)
    assert storage.load_mapping("eng", 3) == ({"p": "b"}, {"ɪ": "ə"})


def test_delete_mapping_removes_the_saved_file(tmp_data):
    storage.save_mapping("eng", 0, {"p": "b"}, {"ɪ": "ə"})
    assert storage.delete_mapping("eng", 0) is True
    assert not storage.mapping_exists("eng", 0)
    assert storage.delete_mapping("eng", 0) is False


def test_cache_round_trip(tmp_data):
    assert storage.load_cached_phonemes("eng", "sample") is None
    storage.save_cached_phonemes("eng", "sample", ["p|ɪ|t|"])
    assert storage.load_cached_phonemes("eng", "sample") == ["p|ɪ|t|"]


def test_convert_old_pickles(tmp_data, tmp_path):
    old = tmp_path / "old"
    (old / "eng").mkdir(parents=True)
    for name, value in {"tiger_wolf.p": ["t|aɪ|ɡ|ɚ|"], "eng/0.p_c.p": {"p": "t"},
                        "eng/0.p_v.p": {"ɪ": "æ"}, "eng/0.p_f.p": {"p": "t", "ɪ": "æ"}}.items():
        with open(old / name, "wb") as f:
            pickle.dump(value, f)

    convert_old_data.convert(str(old))

    assert storage.load_cached_phonemes("eng", "tiger_wolf") == ["t|aɪ|ɡ|ɚ|"]
    assert storage.load_mapping("eng", 0) == ({"p": "t"}, {"ɪ": "æ"})


def test_real_data_loads():
    # The mapping and caches committed in data/ are valid JSON in the new format
    mapping_c, mapping_v = storage.load_mapping("eng", 0)
    assert mapping_c and mapping_v
    assert storage.load_cached_phonemes("eng", "tiger_wolf")
