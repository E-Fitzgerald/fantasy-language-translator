from phonemizer import phonemize
from phonemizer.backend.espeak.wrapper import EspeakWrapper
from phonemizer.separator import Separator
from progressbar import ProgressBar
import pickle
import random
import os
import sys

# Resolve the cache folder from this file, so it works from any working directory.
CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cacher", "data")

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

# generates a list of words broken down into their phonemes
# returns: List
def generate_phonemes(sentence, printout=False, lang="en-us"):
        cleanSent = ''.join(char for char in sentence if char.isalnum() or char.isspace())
        words = cleanSent.split()

        res = []
        pbar = ProgressBar().start()
        jobs = len(words)
        for word in words:
            phonemizedWord = phonemize(word, language=lang, separator=Separator(phone="|", word='', syllable='||'))
            res.append(phonemizedWord)
            if printout:
                print(phonemizedWord)
                chars = phonemizedWord.split("|")
                print(chars)
            pbar.update(int((len(res)/jobs)*100))

        return res


# generates english phonemes from a sentence
# returns: Set
def generate_english_phonemes(sentence, printout=False, regen=False, name=None):
    if regen:
        phonemes = generate_phonemes(sentence, False, lang="en-us")
        pickle.dump(phonemes, open(os.path.join(CACHE_DIR, name + ".p"), "wb"))
    else:
        print("Loading from cache...")
        phonemes = pickle.load(open(os.path.join(CACHE_DIR, name + ".p"), "rb"))
    wordSet = set(phonemes)
    if printout:
        print("English phonemes set:")
        print(wordSet)

    res = []
    for w in wordSet:
        res += w.split("|")
    
    return set(res) - set([''])

# shuffles a list of phonemes
# returns: List
def remix_phonemes(phonemes1):
    phoneme_list = list(phonemes1)
    random.shuffle(phoneme_list)
    return phoneme_list

# generates a mapping dict from phonemes1 to phonemes2
# returns: Dict
def generate_mapping(phonemes1, phonemes2):
    mapping = {}
    for i in range(len(phonemes1)):
        mapping[phonemes1[i]] = phonemes2[i]
    return mapping

# transcribes a phonetic sentence using a mapping
# returns: String
def transcribe(sentence, mapping):
    print(sentence)
    cleanSent = ''.join(char for char in sentence if char.isalnum() or char.isspace())
    words = cleanSent.split()

    res = []
    for word in words:
        phonemizedWord = phonemize(word, language="en-us", separator=Separator(phone="|", word='', syllable='||'))
        chars = phonemizedWord.split("|")
        print("".join(chars))
        for i in range(len(chars)):
            if chars[i] in mapping:
                chars[i] = mapping[chars[i]]
        word = "".join(chars)
        res.append(word)

    return " ".join(res)

# generates a mapping dict from consonants to phonemes2
def generate_unique_consonant_vowel_mappings(consonants, vowels, i, printout=False, remix_v = True, remix_c = True):
    
    if remix_v:
        remixed_v = remix_phonemes(vowels)
    else:
        remixed_v = list(vowels)

    if remix_c:
        remixed_c = remix_phonemes(consonants)
    else:
        remixed_c = list(consonants)
    
    remixed_c = remix_phonemes(consonants)
    mapping_c = generate_mapping(list(consonants), remixed_c)

    remixed_v = remix_phonemes(vowels)
    mapping_v = generate_mapping(list(vowels), remixed_v)

    mapping = {**mapping_c, **mapping_v}

    if printout:
        print("Consonants mapping:")
        print(mapping_c)
        print("Vowels mapping:")
        print(mapping_v)
        print("Full mapping:")   
        print(mapping)

    return mapping, mapping_v, mapping_c

def remix_mapping(mapping, printout=False):
    keys = list(mapping.keys())
    values = list(mapping.values())
    random.shuffle(values)
    new_mapping = dict(zip(keys, values))
    if printout:
        print("Remixed mapping:")
        print(new_mapping)
    return new_mapping