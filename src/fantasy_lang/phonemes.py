"""Stage A: turn text into phonemes with eSpeak NG (through phonemizer)."""
import os
import sys

from phonemizer import phonemize
from phonemizer.backend.espeak.wrapper import EspeakWrapper
from phonemizer.separator import Separator
from progressbar import ProgressBar

# Phonemes inside a word are joined with "|", e.g. "p|ɪ|t|"
SEPARATOR = Separator(phone="|", word='', syllable='||')


# Finds the eSpeak NG library for this OS.
# Set PHONEMIZER_ESPEAK_LIBRARY to a full path to override the search.
# returns: String path, or None to let phonemizer search on its own
def find_espeak_library():
    if os.environ.get("PHONEMIZER_ESPEAK_LIBRARY"):
        return os.environ["PHONEMIZER_ESPEAK_LIBRARY"]
    if sys.platform == "win32":
        candidates = ["C:/Program Files/eSpeak NG/libespeak-ng.dll",
                      "C:/Program Files (x86)/eSpeak NG/libespeak-ng.dll"]
    elif sys.platform == "darwin":
        # Homebrew on Apple Silicon, then Homebrew on Intel
        candidates = ["/opt/homebrew/lib/libespeak-ng.dylib",
                      "/usr/local/lib/libespeak-ng.dylib"]
    else:
        candidates = []
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


_espeak_library = find_espeak_library()
if _espeak_library:
    EspeakWrapper.set_library(_espeak_library)


# Removes punctuation and splits a sentence into words.
# returns: List
def split_words(sentence):
    clean = ''.join(char for char in sentence if char.isalnum() or char.isspace())
    return clean.split()


# Phonemizes one word.
# returns: String like "p|ɪ|t|"
def phonemize_word(word, lang="en-us"):
    return phonemize(word, language=lang, separator=SEPARATOR)


# generates a list of words broken down into their phonemes
# returns: List
def generate_phonemes(sentence, printout=False, lang="en-us"):
    words = split_words(sentence)

    res = []
    pbar = ProgressBar().start()
    jobs = len(words)
    for word in words:
        phonemized_word = phonemize_word(word, lang=lang)
        res.append(phonemized_word)
        if printout:
            print(phonemized_word)
            print(phonemized_word.split("|"))
        pbar.update(int((len(res) / jobs) * 100))

    return res


# Turns phonemized words into the set of single phonemes they use.
# returns: Set
def phoneme_set(phonemized_words):
    res = set()
    for w in set(phonemized_words):
        res.update(w.split("|"))
    return res - {''}
