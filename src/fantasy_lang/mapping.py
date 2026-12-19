"""Stage B: remap phonemes into new phonemes."""
import random

from .phonemes import phonemize_word, split_words


# shuffles a list of phonemes
# returns: List
def remix_phonemes(phonemes):
    phoneme_list = list(phonemes)
    random.shuffle(phoneme_list)
    return phoneme_list


# generates a mapping dict from phonemes1 to phonemes2
# returns: Dict
def generate_mapping(phonemes1, phonemes2):
    return dict(zip(phonemes1, phonemes2))


# Combines consonant and vowel mappings into one.
# returns: Dict
def combine(mapping_c, mapping_v):
    return {**mapping_c, **mapping_v}


# generates random consonant and vowel mappings
# returns: (full mapping, vowel mapping, consonant mapping)
def generate_unique_consonant_vowel_mappings(consonants, vowels, i, printout=False, remix_v=True, remix_c=True):
    # Note: remix_v and remix_c are not used yet (known bug, kept as it was).
    remixed_c = remix_phonemes(consonants)
    mapping_c = generate_mapping(list(consonants), remixed_c)

    remixed_v = remix_phonemes(vowels)
    mapping_v = generate_mapping(list(vowels), remixed_v)

    mapping = combine(mapping_c, mapping_v)

    if printout:
        print("Consonants mapping:")
        print(mapping_c)
        print("Vowels mapping:")
        print(mapping_v)
        print("Full mapping:")
        print(mapping)

    return mapping, mapping_v, mapping_c


# Shuffles which phoneme each key maps to.
# returns: Dict
def remix_mapping(mapping, printout=False):
    keys = list(mapping.keys())
    values = list(mapping.values())
    random.shuffle(values)
    new_mapping = dict(zip(keys, values))
    if printout:
        print("Remixed mapping:")
        print(new_mapping)
    return new_mapping


# Maps one phonemized word ("p|ɪ|t|") to the new language.
# Phonemes missing from the mapping stay as they are.
# returns: String
def apply_mapping(phonemized_word, mapping):
    return "".join(mapping.get(p, p) for p in phonemized_word.split("|"))


# transcribes a sentence into the new language using a mapping
# returns: String
def transcribe(sentence, mapping):
    print(sentence)
    res = []
    for word in split_words(sentence):
        phonemized_word = phonemize_word(word, lang="en-us")
        print(phonemized_word.replace("|", ""))
        res.append(apply_mapping(phonemized_word, mapping))
    return " ".join(res)
