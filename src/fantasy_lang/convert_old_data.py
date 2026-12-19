"""One-time converter from the old pickle files (.p) to the new JSON files.

Run it from the top of the repository:
    python -m fantasy_lang.convert_old_data              # converts data/
    python -m fantasy_lang.convert_old_data OLD_FOLDER   # e.g. main/cacher/data

It reads:   OLD_FOLDER/tiger_wolf.p, OLD_FOLDER/eng_vowels.p
            OLD_FOLDER/<lang>/<number>.p_c.p and <number>.p_v.p
and writes: data/cache/eng/<name>.json and data/mappings/<lang>/<number>.json
Existing JSON files are left alone. The old .p files are not deleted.
"""
import os
import pickle
import re
import sys

from . import config, storage

MAPPING_FILE = re.compile(r"^(\d+)\.p_c\.p$")


def convert(old_dir):
    converted = []

    for name in ("tiger_wolf", "eng_vowels"):
        old = os.path.join(old_dir, name + ".p")
        if os.path.exists(old) and storage.load_cached_phonemes("eng", name) is None:
            with open(old, "rb") as f:
                storage.save_cached_phonemes("eng", name, pickle.load(f))
            converted.append(storage.cache_path("eng", name))

    for lang in sorted(os.listdir(old_dir)):
        lang_dir = os.path.join(old_dir, lang)
        if not os.path.isdir(lang_dir):
            continue
        for file in sorted(os.listdir(lang_dir)):
            match = MAPPING_FILE.match(file)
            if not match:
                continue
            number = int(match.group(1))
            vowel_file = os.path.join(lang_dir, f"{number}.p_v.p")
            if not os.path.exists(vowel_file) or storage.mapping_exists(lang, number):
                continue
            with open(os.path.join(lang_dir, file), "rb") as f:
                mapping_c = pickle.load(f)
            with open(vowel_file, "rb") as f:
                mapping_v = pickle.load(f)
            converted.append(storage.save_mapping(lang, number, mapping_c, mapping_v))

    return converted


def main(args=None):
    args = sys.argv[1:] if args is None else args
    old_dir = os.path.abspath(args[0]) if args else config.DATA_DIR
    converted = convert(old_dir)
    if converted:
        print("Converted:")
        for path in converted:
            print("  " + os.path.relpath(path, config.PROJECT_ROOT))
    else:
        print("Nothing new to convert in " + old_dir)


if __name__ == "__main__":
    main()
