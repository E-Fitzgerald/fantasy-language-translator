"""The text menus: pick a language, type sentences, and try out mappings.

Deprecated: use the window instead (``fantasy-lang-ui``). The text menu still
works for now but gets no new features and will be removed later.
"""
import sys
import time

from . import storage
from .inventory import english_inventory
from .mapping import combine, transcribe
from .phonemes import generate_phonemes
from .session import MappingSession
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

    session = MappingSession(eng_consonants, eng_vowel_phonemes, lang=lang, printout=True)
    load_next = True  # load or make the mapping at session.number before speaking
    choice = ""

    while True:
        if load_next:
            print("Mapping #" + str(session.number))
            print("=====================================")
            if session.is_saved:
                print("Loading from file: " + session.path)
            session.go_to(session.number)
            if session.load_error is not None:
                print("Error loading file: " + session.path + " (made a new mapping instead)")
            load_next = False

        if choice != 'y':
            transcribed = transcribe(sentence, session.mapping)
            print(transcribed)
            speak(transcribed, speaker)
            print("\n")

        print_menu(session.remix_c, session.remix_v)
        choice = input("Enter your choice now: ")
        time.sleep(.5)
        if choice == "y":
            session.keep()
            print(f"Mapping {session.number} saved successfully.")
            print(combine(*storage.load_mapping(lang, session.number)))
            time.sleep(.5)

        elif choice == "q":
            sys.exit()

        elif choice == "c":
            session.number += 1
            load_next = True

        elif choice == "d":
            confirm = input("Are you sure you want to delete this mapping? 'y' to confirm, 'n' to cancel: ")
            if confirm == "y":
                if session.delete():
                    print(f"Mapping {session.number} deleted successfully.")
                else:
                    print(f"Mapping {session.number} was never saved, so there is nothing to delete.")
            load_next = True

        elif choice == "s":
            session.number = int(input("Enter the mapping number to jump to: "))
            load_next = True

        elif choice == "v":
            print("Remapping vowel phonemes...")
            session.remix_vowels()

        elif choice == "n":
            print("Remapping consonant phonemes...")
            session.remix_consonants()

        elif choice == "C":
            session.set_remix_consonants(not session.remix_c)
            if session.remix_c:
                print("Consonant phonemes will be remixed again.")
            else:
                print("Consonant phonemes will not be remixed anymore.")
            print(session.mapping_c)

        elif choice == "V":
            session.set_remix_vowels(not session.remix_v)
            if session.remix_v:
                print("Vowel phonemes will be remixed again.")
            else:
                print("Vowel phonemes will not be remixed anymore.")
            print(session.mapping_v)

        elif choice == "p":
            print("Printing current mapping:")
            print(session.mapping)
            print("Consonant mapping:")
            print(session.mapping_c)
            print("Vowel mapping:")
            print(session.mapping_v)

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


DEPRECATION_MESSAGE = (
    "The text menu (fantasy-lang) is deprecated and will be removed in a future "
    "version. Use the window instead: fantasy-lang-ui"
)


def main():
    print("Note: " + DEPRECATION_MESSAGE + "\n", file=sys.stderr)
    run_menu("eng")


if __name__ == "__main__":
    main()
