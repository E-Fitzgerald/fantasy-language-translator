from fantasy_lang import session as session_module
from fantasy_lang import speech, storage
from fantasy_lang.session import MappingSession

CONSONANTS = {"p", "t", "k", "s"}
VOWELS = {"a", "i", "u"}


def new_session():
    s = MappingSession(CONSONANTS, VOWELS)
    s.go_to(0)
    return s


def test_new_number_gets_a_fresh_mapping(tmp_data):
    s = new_session()
    assert not s.is_saved
    assert set(s.mapping_c.values()) == CONSONANTS
    assert set(s.mapping_v.values()) == VOWELS


def test_keep_then_come_back_loads_the_same_mapping(tmp_data):
    s = new_session()
    s.keep()
    kept = s.mapping
    s.next()
    assert s.number == 1 and not s.is_saved
    assert s.previous() is True  # loaded from the file
    assert s.number == 0 and s.mapping == kept


def test_previous_stops_at_zero(tmp_data):
    s = new_session()
    s.previous()
    assert s.number == 0


def test_delete(tmp_data):
    s = new_session()
    assert s.delete() is False
    s.keep()
    assert s.is_saved
    assert s.delete() is True
    assert not s.is_saved


def test_broken_file_falls_back_to_a_new_mapping(tmp_data):
    s = new_session()
    path = s.keep()
    with open(path, "w") as f:
        f.write("not json")
    assert s.go_to(0) is False
    assert s.load_error is not None
    assert set(s.mapping_v) == VOWELS


def test_freeze_as_original(tmp_data):
    s = new_session()
    s.set_vowel_mode("original")
    assert s.mapping_v == {v: v for v in VOWELS}
    s.set_consonant_mode("original")
    assert s.mapping == {p: p for p in CONSONANTS | VOWELS}
    s.set_vowel_mode("remix")
    s.remix_vowels()
    assert s.remix_v and set(s.mapping_v.values()) == VOWELS


def test_remix_buttons_only_touch_their_half(tmp_data):
    s = new_session()
    consonants_before = dict(s.mapping_c)
    s.remix_vowels()
    assert s.mapping_c == consonants_before
    assert set(s.mapping_v.values()) == VOWELS


def test_translate(tmp_data, monkeypatch):
    fake = {"pat": "p|a|t|", "sip": "s|i|p|"}
    monkeypatch.setattr(session_module, "phonemize_word", lambda word, lang: fake[word])
    s = new_session()
    s.mapping_c = {"p": "t", "t": "k", "s": "p", "k": "s"}
    s.mapping_v = {"a": "u", "i": "a", "u": "i"}
    assert s.translate("pat, sip!") == ("pat sip", "tuk pat")


def test_synthesize_joins_word_clips(monkeypatch):
    monkeypatch.setattr(speech, "_polly", lambda: None)
    monkeypatch.setattr(speech, "synthesize_word", lambda word, voice, polly: word.encode())
    assert speech.synthesize("ab cd") == b"abcd"


def test_storage_paths_follow_the_session_language(tmp_data):
    s = MappingSession(CONSONANTS, VOWELS, lang="pt")
    s.go_to(2)
    assert s.path == storage.mapping_path("pt", 2)


def test_remix_all_follows_the_switches(tmp_data, monkeypatch):
    s = new_session()
    s.set_consonant_mode("original")
    calls = []
    monkeypatch.setattr(s, "remix_vowels", lambda: calls.append("v"))
    assert s.remix_all() is True
    assert calls == ["v"]  # consonants are switched off, so only vowels remix
    assert s.mapping_c == {c: c for c in CONSONANTS}
    s.set_vowel_mode("original")
    calls.clear()
    assert s.remix_all() is False and calls == []
    assert s.mapping == {p: p for p in CONSONANTS | VOWELS}


def test_matches_saved(tmp_data):
    s = new_session()
    assert s.matches_saved() is False
    s.keep()
    assert s.matches_saved() is True
    s.mapping_v = {v: v + "!" for v in VOWELS}
    assert s.matches_saved() is False


def test_freeze_as_original_and_current(tmp_data):
    s = new_session()
    current_c = dict(s.mapping_c)
    s.set_consonant_mode("current")
    assert s.mapping_c == current_c and not s.remix_c
    s.set_vowel_mode("original")
    assert s.mapping_v == {v: v for v in VOWELS}
    assert s.remix_all() is False
    assert s.mapping_c == current_c
    s.set_consonant_mode("remix")
    assert s.mapping_c == current_c  # unfreezing alone changes nothing
    assert s.remix_all() is True


def test_bad_mode_is_refused(tmp_data):
    import pytest
    with pytest.raises(ValueError):
        new_session().set_vowel_mode("frozen")
