"""A window for the mapping test loop, with the same controls as the text menu.

Start it with:  fantasy-lang-ui   (or  python -m fantasy_lang.ui)
It opens as a page in your browser. Press Quit in the page to stop it
(or Ctrl+C in the terminal).
"""
import argparse
import base64

from nicegui import app, run, ui

from .inventory import english_inventory
from .session import MappingSession
from .speech import synthesize

# The choices for each of the vowels and the consonants (see session.py)
MODE_LABELS = {"remix": "Remix", "original": "Freeze as original", "current": "Freeze as current"}
VOICE = "Amy"  # the text menu's test loop uses Amazon Polly's Amy voice too


def build_page():
    consonants, vowels = english_inventory()
    # The text menu always tests with the English sounds and saves to data/mappings/eng/.
    session = MappingSession(consonants, vowels, lang="eng")
    session.go_to(0)

    ui.page_title("Fantasy Language Generator")

    async def play(text):
        """Speaks `text` in the page. Polly runs in the background so the page doesn't freeze."""
        if not text:
            return
        spinner.visible = True
        try:
            audio_bytes = await run.io_bound(synthesize, text, VOICE)
        except Exception as error:
            ui.notify(f"Couldn't reach Amazon Polly: {error}", type="negative", multi_line=True)
            return
        finally:
            spinner.visible = False
        player.set_source("data:audio/mpeg;base64," + base64.b64encode(audio_bytes).decode())
        player.play()

    async def translate():
        """Runs the sentence through the current mapping and speaks it, like the text menu."""
        sentence = sentence_box.value.strip()
        if not sentence:
            phonemes_label.set_text("")
            result_label.set_text("")
            return
        spinner.visible = True
        try:
            phonemes, result = await run.io_bound(session.translate, sentence)
        except Exception as error:
            ui.notify(f"Couldn't turn the sentence into sounds: {error}", type="negative", multi_line=True)
            return
        finally:
            spinner.visible = False
        phonemes_label.set_text(phonemes)
        result_label.set_text(result)
        await play(result)

    def show_mapping_state():
        number_box.value = session.number
        if session.load_error is not None:
            ui.notify(f"Mapping {session.number} couldn't be read, so this is a new one.", type="warning")
        if session.is_saved and session.matches_saved():
            saved_label.set_text("Saved ✓")
            saved_label.classes(replace="text-positive")
        elif session.is_saved:
            saved_label.set_text("Changed since it was saved")
            saved_label.classes(replace="text-warning")
        else:
            saved_label.set_text("Not saved")
            saved_label.classes(replace="text-grey-7")
        vowel_mode.value = session.mode_v
        consonant_mode.value = session.mode_c
        remix_vowels_button.set_enabled(session.remix_v)
        remix_consonants_button.set_enabled(session.remix_c)
        remix_everything_button.set_enabled(session.remix_v or session.remix_c)
        rows = [{"kind": "Consonant", "sound": k, "new": v} for k, v in sorted(session.mapping_c.items())]
        rows += [{"kind": "Vowel", "sound": k, "new": v} for k, v in sorted(session.mapping_v.items())]
        mapping_table.rows = rows
        mapping_table.update()

    async def mapping_changed():
        show_mapping_state()
        await translate()

    # --- Button actions ---

    async def go_previous():
        session.previous()
        await mapping_changed()

    async def go_next():
        session.next()
        await mapping_changed()

    async def go_to_number():
        if number_box.value is None:
            return
        session.go_to(int(number_box.value))
        await mapping_changed()

    def keep():
        session.keep()
        ui.notify(f"Mapping {session.number} saved.", type="positive")
        show_mapping_state()

    async def confirm_delete():
        delete_dialog.close()
        if session.delete():
            ui.notify(f"Mapping {session.number} deleted.")
        else:
            ui.notify(f"Mapping {session.number} was never saved, so there is nothing to delete.")
        # Like the text menu: the number now gets a fresh mapping.
        session.go_to(session.number)
        await mapping_changed()

    async def remix_everything():
        if not session.remix_all():
            ui.notify("Vowels and consonants are both frozen, so there is nothing to remix.")
            return
        await mapping_changed()

    async def remix_vowels():
        session.remix_vowels()
        await mapping_changed()

    async def remix_consonants():
        session.remix_consonants()
        await mapping_changed()

    async def vowel_mode_changed(event):
        if event.value != session.mode_v:
            session.set_vowel_mode(event.value)
            await mapping_changed()

    async def consonant_mode_changed(event):
        if event.value != session.mode_c:
            session.set_consonant_mode(event.value)
            await mapping_changed()

    def quit_program():
        """Like 'q' in the text menu: stops the program."""
        page.clear()
        with page:
            ui.label("Fantasy Language Generator has stopped. You can close this tab.").classes("text-lg")
            # Give the page a moment to show the message, then stop the server.
            ui.timer(0.5, app.shutdown, once=True)

    # --- Layout ---

    with ui.dialog() as delete_dialog, ui.card():
        delete_label = ui.label()
        with ui.row():
            ui.button("Delete", color="negative", on_click=confirm_delete)
            ui.button("Cancel", on_click=delete_dialog.close).props("flat")

    def ask_delete():
        delete_label.set_text(f"Delete mapping {session.number}?")
        delete_dialog.open()

    with ui.column().classes("w-full max-w-3xl mx-auto p-4 gap-4") as page:
        with ui.row().classes("w-full items-center justify-between"):
            ui.label("Fantasy Language Generator").classes("text-2xl font-bold")
            ui.button("Quit", icon="power_settings_new", on_click=quit_program).props("flat color=grey-8")

        with ui.card().classes("w-full"):
            with ui.row().classes("w-full items-center no-wrap"):
                sentence_box = ui.input("English sentence").classes("grow").on("keydown.enter", translate)
                ui.button("Translate", icon="translate", on_click=translate)
            with ui.row().classes("items-center gap-2"):
                ui.label("Result:").classes("font-bold")
                result_label = ui.label().classes("text-xl")
                ui.button(icon="volume_up", on_click=lambda: player.play()).props("flat round") \
                    .tooltip("Play again")
                spinner = ui.spinner(size="md")
                spinner.visible = False
            show_phonemes = ui.checkbox("Show phonemes")
            with ui.row().classes("items-center gap-2").bind_visibility_from(show_phonemes, "value"):
                ui.label("Phonemes:").classes("font-bold")
                phonemes_label = ui.label()
            player = ui.audio("").classes("hidden")

        with ui.card().classes("w-full"):
            ui.label("Mapping").classes("text-lg font-bold")
            with ui.row().classes("items-center"):
                ui.button("Prev", icon="chevron_left", on_click=go_previous).props("outline")
                number_box = ui.number("Mapping #", min=0, step=1, format="%d").classes("w-28") \
                    .on("keydown.enter", go_to_number)
                ui.button("Go", on_click=go_to_number).props("outline")
                ui.button("Next", on_click=go_next).props("outline icon-right=chevron_right")
                saved_label = ui.label()
            with ui.row():
                ui.button("Keep", icon="bookmark", on_click=keep)
                ui.button("Delete…", icon="delete", color="negative", on_click=ask_delete).props("outline")
            remix_everything_button = ui.button("Remix everything", icon="shuffle", on_click=remix_everything) \
                .tooltip("Remixes vowels and consonants, skipping any that are frozen")
            with ui.grid(columns="auto auto").classes("items-center gap-x-4 gap-y-2"):
                ui.label("Vowels").classes("font-bold")
                ui.label("Consonants").classes("font-bold")
                vowel_mode = ui.toggle(MODE_LABELS, value="remix", on_change=vowel_mode_changed)
                consonant_mode = ui.toggle(MODE_LABELS, value="remix", on_change=consonant_mode_changed)
                remix_vowels_button = ui.button("Remix vowels", icon="shuffle", on_click=remix_vowels) \
                    .props("outline")
                remix_consonants_button = ui.button("Remix consonants", icon="shuffle",
                                                    on_click=remix_consonants).props("outline")
            with ui.expansion("Show full mapping").classes("w-full"):
                mapping_table = ui.table(
                    columns=[
                        {"name": "kind", "label": "Type", "field": "kind", "align": "left", "sortable": True},
                        {"name": "sound", "label": "Sound", "field": "sound", "align": "left", "sortable": True},
                        {"name": "new", "label": "New sound", "field": "new", "align": "left"},
                    ],
                    rows=[], row_key="sound", pagination=0,
                ).classes("w-full")

    show_mapping_state()


def main(args=None):
    parser = argparse.ArgumentParser(description="Open the Fantasy Language Generator window.")
    parser.add_argument("--port", type=int, default=8080, help="port for the page (default 8080)")
    options = parser.parse_args(args)
    ui.run(build_page, title="Fantasy Language Generator", host="127.0.0.1", port=options.port,
           reload=False, show_welcome_message=False)


if __name__ in {"__main__", "__mp_main__"}:
    main()
