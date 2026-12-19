"""The text menus: pick a language, type sentences, and try out mappings."""
import sys
import time

from . import storage
from .inventory import english_inventory
from .mapping import combine, generate_unique_consonant_vowel_mappings, remix_mapping, transcribe
from .phonemes import generate_phonemes
from .speech import speak

LANGUAGES = {"eng": "English", "pt": "Portuguese"}

ENG_MAPPING = None


def lang_choice(lang):
    while lang == "":
        choice = input("Please select one of the two languages to begin: eng, pt (or type 'QUIT' to exit):")
        if choice == "QUIT":
            break
        if choice in LANGUAGES:
            lang = choice

    return lang


def run_menu(lang, printout=False):
    sentence = ""
    while True:
        if sentence == "CHANGE" or sentence == "":
            lang = lang_choice(lang)
            if lang == "":
                print("Exiting program...")
                return

        instruction_word = LANGUAGES[lang]
        mapping = None
        if instruction_word == "English" and ENG_MAPPING is not None:
            mapping = ENG_MAPPING

        sentence = input("Please enter an " + instruction_word + " sentence (otherwise, type 'QUIT' to exit, or 'CHANGE' to change the language): ")

        if sentence == "QUIT":
            print("Exiting program...")
            break
        elif sentence == "CHANGE":
            continue
        else:
            if printout:
                phonemes = generate_phonemes(sentence, lang=lang)
                print(phonemes)

            if mapping is None:
                test_phonemes(sentence, lang="eng", printout=False)

            transcribed = transcribe(sentence, mapping)
            print(transcribed)
            speak(transcribed)


# Lets you hear a sentence through mapping after mapping, and keep the ones you like.
def test_phonemes(sentence, lang="eng", printout=False):
    if lang == "eng":
        eng_consonants, eng_vowel_phonemes = english_inventory()
        speaker = "Amy"
        print("Using Amazon Polly's Amy voice for English.")
    else:
        exit("Language not supported.")

    if printout:
        print(eng_consonants | eng_vowel_phonemes)
        print(len(eng_consonants | eng_vowel_phonemes))
        print(eng_vowel_phonemes)
    print("\n\n")

    c = 0
    choice = ""
    remix_c = True
    remix_v = True

    while True:
        if choice not in ("r", "y", "n", "v", "C", "V"):
            print("Mapping #" + str(c))
            print("=====================================")

            if storage.mapping_exists(lang, c):
                print("Loading from file: " + storage.mapping_path(lang, c))
                try:
                    mapping_c, mapping_v = storage.load_mapping(lang, c)
                    mapping = combine(mapping_c, mapping_v)
                except Exception:
                    print("Error loading file: " + storage.mapping_path(lang, c))
                    c += 1
                    print("Mapping #" + str(c))
                    print("=====================================")
                    mapping, mapping_v, mapping_c = generate_unique_consonant_vowel_mappings(eng_consonants, eng_vowel_phonemes, c, printout=True, remix_v=remix_v, remix_c=remix_c)
            else:
                mapping, mapping_v, mapping_c = generate_unique_consonant_vowel_mappings(eng_consonants, eng_vowel_phonemes, c, printout=True, remix_v=remix_v, remix_c=remix_c)

        if choice != 'y':
            transcribed = transcribe(sentence, mapping)
            print(transcribed)
            speak(transcribed, speaker)
            print("\n")

        print_menu(remix_c, remix_v)
        choice = input("Enter your choice now: ")
        time.sleep(.5)
        if choice == "y":
            storage.save_mapping(lang, c, mapping_c, mapping_v)
            print(f"Mapping {c} saved successfully.")
            print(combine(*storage.load_mapping(lang, c)))
            time.sleep(.5)

        elif choice == "q":
            sys.exit()

        elif choice == "c":
            c += 1

        elif choice == "d":
            confirm = input("Are you sure you want to delete this mapping? 'y' to confirm, 'n' to cancel: ")
            if confirm == "y":
                if storage.delete_mapping(lang, c):
                    print(f"Mapping {c} deleted successfully.")
                else:
                    print(f"Mapping {c} was never saved, so there is nothing to delete.")

        elif choice == "s":
            c = int(input("Enter the mapping number to jump to: "))

        elif choice == "v":
            print("Remapping vowel phonemes...")
            mapping_v = remix_mapping(mapping_v, printout=True)
            mapping = combine(mapping_c, mapping_v)

        elif choice == "n":
            print("Remapping consonant phonemes...")
            mapping_c = remix_mapping(mapping_c, printout=True)
            mapping = combine(mapping_c, mapping_v)

        elif choice == "C":
            if remix_c:
                remix_c = False
                mapping_c = {p: p for p in eng_consonants}
                print("Consonant phonemes will not be remixed anymore.")
            else:
                remix_c = True
                mapping_c = remix_mapping(mapping_c, printout=True)
                print("Consonant phonemes will be remixed again.")
            mapping = combine(mapping_c, mapping_v)
            print(mapping_c)

        elif choice == "V":
            if remix_v:
                remix_v = False
                mapping_v = {p: p for p in eng_vowel_phonemes}
                print("Vowel phonemes will not be remixed anymore.")
            else:
                remix_v = True
                mapping_v = remix_mapping(mapping_v, printout=True)
                print("Vowel phonemes will be remixed again.")
            mapping = combine(mapping_c, mapping_v)
            print(mapping_v)

        elif choice == "p":
            print("Printing current mapping:")
            print(mapping)
            print("Consonant mapping:")
            print(mapping_c)
            print("Vowel mapping:")
            print(mapping_v)

        elif choice != "r":
            sentence = choice
            choice = "r"


def print_menu(remix_c, remix_v):
    print("'y' to keep this mapping")
    print("'c' to continue to the next mapping")
    print("'d' to delete this mapping")
    print("'q' to quit")
    print("'r' to repeat the sentence")
    print("'s' to jump to a specific entry")
    print("'v' to remix vowel phonemes")
    print("'n' to remix consonant phonemes")
    print("'C' to stop/start remixing consonant phonemes. Currently: " + str(remix_c))
    print("'V' to stop/start remixing vowel phonemes. Currently: " + str(remix_v))


def main():
    run_menu("eng")


if __name__ == "__main__":
    main()
