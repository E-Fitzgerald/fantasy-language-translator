# Fantasy Language Translator

Turns English text into a made-up spoken language: text is converted to phonemes, the phonemes are remapped, and the result is spoken with Amazon Polly.

## Layout

```
pyproject.toml            project settings and dependencies
.env.example              template for your AWS keys
src/fantasy_lang/
  ui.py                   the window (fantasy-lang)
  session.py              mapping test state used by the window
  config.py               settings and folder locations
  phonemes.py             Stage A: text to phonemes (eSpeak NG)
  inventory.py            each language's consonants and vowels
  mapping.py              Stage B: build, remix and apply mappings
  storage.py              save and load mappings and caches (JSON)
  speech.py               speak with Amazon Polly
  convert_old_data.py     one-time converter from the old .p files
data/
  mappings/<lang>/N.json  saved mappings, one file each
  cache/<lang>/           phonemes of the sample texts
tests/                    run with: pytest
notes/roadmap.md          plans
```

## Setup

Run these from the repository's top folder.

1. Create a virtual environment and install the project:

   ```
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -e ".[dev]"
   ```

   eSpeak NG must be installed separately (see the notes at the top of `requirements.txt`).

2. Add your AWS keys. Copy the example file and fill in your own keys:

   ```
   cp .env.example .env
   ```

   `.env` is in `.gitignore`, so it stays on your machine and is never committed. If you've already set up an AWS profile with `aws configure`, you can skip this step.

3. Run it from any folder:

   ```
   fantasy-lang
   ```

   or `python -m fantasy_lang`. (`fantasy-lang-ui` still works too.)

## The window

`fantasy-lang` opens the window as a page in your browser (at http://127.0.0.1:8080). To stop it, press **Quit** in the page (or Ctrl+C in the terminal), then close the tab. Use `--port 8081` if 8080 is taken.

| Control | What it does |
|---|---|
| Sentence box, then Translate (or Enter) | speaks the sentence through the current mapping |
| the speaker button next to the result | plays it again |
| Keep | saves the current mapping |
| Prev / Next | moves to the previous or next mapping number |
| Mapping # box, then Go | jumps to a mapping number |
| Delete…, then confirm | deletes the saved mapping |
| Remix vowels / Remix consonants | shuffles that half |
| Remix everything | remixes vowels and consonants, skipping any that are frozen |
| Vowels / Consonants | Remix, Freeze as original or Freeze as current (below) |
| Show full mapping | lists every sound and what it maps to |
| Quit | stops the program |

The window is English only. The voice plays in the browser.

Vowels and consonants each have three choices:
- **Remix**: the remix buttons can shuffle them.
- **Freeze as original**: every sound maps to itself (plain English sounds), and remixes skip them.
- **Freeze as current**: they keep the sounds they have now, and remixes skip them.

Freezing affects the remix buttons. Moving to a mapping number that was never saved still makes a fully random mapping (a known bug).

## Saved mappings

Mappings are plain JSON files you can open and edit by hand:

```json
{
  "consonants": {"b": "n", "d": "d", ...},
  "vowels": {"aɪ": "ɛ", ...}
}
```

If you have mappings saved in the old `.p` format, convert them once with:

```
python -m fantasy_lang.convert_old_data path/to/old/data
```

## Tests

```
pytest
```

The tests don't need AWS keys or eSpeak.
