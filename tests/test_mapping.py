from fantasy_lang.mapping import (apply_mapping, combine, generate_mapping,
                                  generate_unique_consonant_vowel_mappings, remix_mapping)
from fantasy_lang.phonemes import phoneme_set, split_words


def test_generate_mapping_pairs_in_order():
    assert generate_mapping(["a", "b"], ["x", "y"]) == {"a": "x", "b": "y"}


def test_remix_keeps_same_keys_and_values():
    mapping = {"a": "1", "b": "2", "c": "3", "d": "4"}
    remixed = remix_mapping(mapping)
    assert set(remixed) == set(mapping)
    assert sorted(remixed.values()) == sorted(mapping.values())


def test_unique_mappings_are_shuffles_of_each_group():
    consonants = {"p", "t", "k", "s"}
    vowels = {"a", "i", "u"}
    full, mapping_v, mapping_c = generate_unique_consonant_vowel_mappings(consonants, vowels, 0)
    # consonants only map to consonants, vowels only to vowels
    assert set(mapping_c) == set(mapping_c.values()) == consonants
    assert set(mapping_v) == set(mapping_v.values()) == vowels
    assert full == combine(mapping_c, mapping_v)


def test_apply_mapping_keeps_unknown_phonemes():
    assert apply_mapping("p|ɪ|t|", {"p": "b", "ɪ": "a"}) == "bat"


def test_split_words_drops_punctuation():
    assert split_words("Hello, my good friend -- nice!") == ["Hello", "my", "good", "friend", "nice"]


def test_phoneme_set():
    assert phoneme_set(["p|ɪ|t|", "p|ɛ|t|"]) == {"p", "ɪ", "ɛ", "t"}
