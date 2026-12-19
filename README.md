# Fantasy Language Translator

Turns English text into a made-up spoken language: text is converted to phonemes, the phonemes are remapped, and the result is spoken with Amazon Polly.

## Layout

```
pyproject.toml            project settings and dependencies
.env.example              template for your AWS keys
src/fantasy_lang/
  cli.py                  the menus and the mapping test loop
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
  audio/                  Polly's last clip (not committed)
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

   eSpeak NG and FFmpeg must be installed separately (see the notes at the top of `requirements.txt`).

2. Add your AWS keys. Copy the example file and fill in your own keys:

   ```
   cp .env.example .env
   ```

   `.env` is in `.gitignore`, so it stays on your machine and is never committed. If you've already set up an AWS profile with `aws configure`, you can skip this step.

3. Run it from any folder:

   ```
   fantasy-lang
   ```

   or `python -m fantasy_lang`.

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
