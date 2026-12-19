"""The state of one mapping test session, shared by the text menu and the window.

A session walks through numbered mappings. Each number is loaded from
data/mappings/<lang>/N.json when it was saved, otherwise a new random mapping
is made for it. The vowel and consonant halves can be remixed on their own,
and remixing each half can be switched off or frozen:

  "remix"     the half can be remixed
  "original"  frozen as the original sounds (every sound maps to itself)
  "current"   frozen as it is now (remixes skip it)
"""
from . import storage
from .mapping import (apply_mapping, combine, generate_unique_consonant_vowel_mappings,
                      remix_mapping)
from .phonemes import phonemize_word, split_words


class MappingSession:
    def __init__(self, consonants, vowels, lang="eng", printout=False):
        self.consonants = consonants
        self.vowels = vowels
        self.lang = lang
        self.printout = printout  # print mappings as they're made, like the text menu does
        self.number = 0
        self.mode_c = "remix"  # "remix", "original" or "current" (see the top of this file)
        self.mode_v = "remix"
        self.mapping_c = {}
        self.mapping_v = {}
        self.load_error = None  # set when a saved file couldn't be read

    # True while a half can be remixed (the text menu's C and V switches)
    @property
    def remix_c(self):
        return self.mode_c == "remix"

    @property
    def remix_v(self):
        return self.mode_v == "remix"

    @property
    def mapping(self):
        return combine(self.mapping_c, self.mapping_v)

    @property
    def path(self):
        return storage.mapping_path(self.lang, self.number)

    @property
    def is_saved(self):
        return storage.mapping_exists(self.lang, self.number)

    def matches_saved(self):
        """returns: True if the current mapping is the same as its saved file"""
        try:
            return storage.load_mapping(self.lang, self.number) == (self.mapping_c, self.mapping_v)
        except Exception:
            return False

    # --- Moving between mappings ---

    def go_to(self, number):
        """Loads mapping `number`, or makes a new one if it was never saved.

        returns: True if it was loaded from a file
        """
        self.number = max(0, int(number))
        self.load_error = None
        if self.is_saved:
            try:
                self.mapping_c, self.mapping_v = storage.load_mapping(self.lang, self.number)
                return True
            except Exception as error:
                self.load_error = error
        self._generate()
        return False

    def next(self):
        return self.go_to(self.number + 1)

    def previous(self):
        return self.go_to(self.number - 1)

    def _generate(self):
        _, self.mapping_v, self.mapping_c = generate_unique_consonant_vowel_mappings(
            self.consonants, self.vowels, self.number, printout=self.printout,
            remix_v=self.remix_v, remix_c=self.remix_c)

    # --- Keeping and deleting ---

    def keep(self):
        """Saves the current mapping. returns: the file path"""
        return storage.save_mapping(self.lang, self.number, self.mapping_c, self.mapping_v)

    def delete(self):
        """Deletes the saved file. returns: True if there was one"""
        return storage.delete_mapping(self.lang, self.number)

    # --- Remixing ---

    def remix_vowels(self):
        self.mapping_v = remix_mapping(self.mapping_v, printout=self.printout)

    def remix_consonants(self):
        self.mapping_c = remix_mapping(self.mapping_c, printout=self.printout)

    def remix_all(self):
        """Remixes every half that isn't frozen.

        returns: True if anything was remixed
        """
        if self.remix_v:
            self.remix_vowels()
        if self.remix_c:
            self.remix_consonants()
        return self.remix_v or self.remix_c

    def set_vowel_mode(self, mode):
        """mode: "remix", "original" or "current". Only "original" changes the vowels."""
        self.mode_v = _check_mode(mode)
        if mode == "original":
            self.mapping_v = {p: p for p in self.vowels}

    def set_consonant_mode(self, mode):
        """mode: "remix", "original" or "current". Only "original" changes the consonants."""
        self.mode_c = _check_mode(mode)
        if mode == "original":
            self.mapping_c = {p: p for p in self.consonants}

    # The text menu's V and C switches.
    def set_remix_vowels(self, on):
        """Off: every vowel maps to itself. On again: the vowels are remixed."""
        self.set_vowel_mode("remix" if on else "original")
        if on:
            self.remix_vowels()

    def set_remix_consonants(self, on):
        """Off: every consonant maps to itself. On again: the consonants are remixed."""
        self.set_consonant_mode("remix" if on else "original")
        if on:
            self.remix_consonants()

    # --- Using the mapping ---

    def translate(self, sentence):
        """returns: (the sentence's phonemes, the sentence in the new language)"""
        phonemes, result = [], []
        mapping = self.mapping
        for word in split_words(sentence):
            phonemized_word = phonemize_word(word, lang="en-us")
            phonemes.append(phonemized_word.replace("|", ""))
            result.append(apply_mapping(phonemized_word, mapping))
        return " ".join(phonemes), " ".join(result)


MODES = ("remix", "original", "current")


def _check_mode(mode):
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}, not {mode!r}")
    return mode
