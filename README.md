# Fantasy Language Translator

Turns English text into a made-up spoken language: text is converted to phonemes, the phonemes are remapped, and the result is spoken with Amazon Polly.

## Layout

```
pyproject.toml          project settings and dependencies
src/fantasy_lang/       the code
  main.py               menus, mapping test loop, Polly speech
  text_to_phonemes.py   text to phonemes, mapping helpers
  paths.py              where the data folder is
data/                   phoneme caches, saved mappings, audio output
notes/roadmap.md        plans
```

## Setup

Run these from the repository's top folder.

1. Create a virtual environment and install the project:

   ```
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -e .
   ```

   eSpeak NG and FFmpeg must be installed separately (see the notes at the top of `requirements.txt`).

2. Add your AWS credentials. Copy the example file and fill in your own keys:

   ```
   cp src/fantasy_lang/private_vars.example.py src/fantasy_lang/private_vars.py
   ```

   `private_vars.py` is in `.gitignore`, so it stays on your machine and is never committed. Don't put real keys in `private_vars.example.py`.

3. Run it from any folder:

   ```
   fantasy-lang
   ```

   or `python -m fantasy_lang`.
