"""Which phonemes a language has, split into consonants and vowels.

The English sets are worked out from two sample texts, whose phonemes are
cached in data/cache/ so eSpeak only has to run once.
"""
from . import storage
from .phonemes import generate_phonemes, phoneme_set

TIGER_WOLF_TEXT = "A tiger and a mouse were walking in a field when they saw a big lump of cheese lying on the ground. The mouse said: \"Please, tiger, let me have it. You don't even like cheese. Be kind and find something else to eat.\" But the tiger put his paw on the cheese and said: \"It's mine! And if you don't go I'll eat you too.\" The mouse was very sad and went away. The tiger tried to swallow all of the cheese at once but it got stuck in his throat and whatever he tried to do he could not move it. After a while, a dog came along and the tiger asked it for help. \"There is nothing I can do.\" said the dog and continued on his way. Then, a frog hopped along and the tiger asked it for help. \"There is nothing I can do.\" said the frog and hopped away. Finally, the tiger went to where the mouse lived. She lay in her bed in a hole which she had dug in the ground. \"Please help me,\" said the tiger. \"The cheese is stuck in my throat and I cannot remove it." "You are a very bad animal,\" said the mouse. \"You wouldn't let me have the cheese, but I'll help you nonetheless. Open your mouth and let me jump in. I'll nibble at the cheese until it is small enough to fall down your throat.\" The tiger opened his mouth, the mouse jumped in and began nibbling at the cheese. The tiger thought: \"I really am very hungry..\" "

ENG_VOWELS_TEXT = "pit pet pat cut put dog about week hard fork heard boot place home mouse clear care boy find tour ee ooo ou uo eh ah oh ih uh ae ai oi au er ar or ur"

# Consonants that show up in the vowel words, taken out of the vowel set
ENG_NOT_VOWELS = {'k', 'ᵻ', "p", "t", "d", "b", "g", "f", "v", "ɡ", "s", "z", "m", "n", "l", "r", "w", "h", "j",
                  "ng", "sh", "ch", "th", "zh", "dh", "hh", "jh", "wh"}

# Vowels added by hand
ENG_EXTRA_VOWELS = {'i', 'y', 'ə', 'iə', 'eɪ', 'əl', 'ᵻ'}


# Phonemes used in a text, from the cache when there is one.
# regen=True phonemizes the text again and refreshes the cache.
# returns: Set
def text_phonemes(text, name, lang="eng", regen=False):
    words = None if regen else storage.load_cached_phonemes(lang, name)
    if words is None:
        words = generate_phonemes(text, lang="en-us")
        storage.save_cached_phonemes(lang, name, words)
    else:
        print("Loading from cache...")
    return phoneme_set(words)


# returns: (Set of consonants, Set of vowels)
def english_inventory():
    all_phonemes = text_phonemes(TIGER_WOLF_TEXT, "tiger_wolf")
    vowels = text_phonemes(ENG_VOWELS_TEXT, "eng_vowels") - ENG_NOT_VOWELS
    vowels |= ENG_EXTRA_VOWELS
    consonants = all_phonemes - vowels
    return consonants, vowels
