"""Saving and loading mappings and phoneme caches, as readable JSON files.

  data/mappings/<lang>/<number>.json   {"consonants": {...}, "vowels": {...}}
  data/cache/<lang>/<name>.json        list of phonemized words
"""
import json
import os

from . import config


def _read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


# --- Mappings ---

def mapping_path(lang, number):
    return os.path.join(config.MAPPINGS_DIR, lang, f"{number}.json")


def mapping_exists(lang, number):
    return os.path.exists(mapping_path(lang, number))


def save_mapping(lang, number, mapping_c, mapping_v):
    path = mapping_path(lang, number)
    _write_json(path, {"consonants": mapping_c, "vowels": mapping_v})
    return path


# returns: (consonant mapping, vowel mapping)
def load_mapping(lang, number):
    data = _read_json(mapping_path(lang, number))
    return data["consonants"], data["vowels"]


# returns: True if a file was deleted
def delete_mapping(lang, number):
    path = mapping_path(lang, number)
    if os.path.exists(path):
        os.remove(path)
        return True
    return False


# --- Phoneme caches ---

def cache_path(lang, name):
    return os.path.join(config.CACHE_DIR, lang, f"{name}.json")


# returns: List, or None if there is no cache yet
def load_cached_phonemes(lang, name):
    path = cache_path(lang, name)
    if not os.path.exists(path):
        return None
    return _read_json(path)


def save_cached_phonemes(lang, name, words):
    _write_json(cache_path(lang, name), list(words))
