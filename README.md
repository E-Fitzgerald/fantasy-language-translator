# Fantasy Language Translator

Turns English text into a made-up spoken language: text is converted to phonemes, the phonemes are remapped, and the result is spoken with Amazon Polly.

## Setup

1. Install the Python dependencies:

   ```
   pip install -r requirements.txt
   ```

   eSpeak NG and FFmpeg must be installed separately (see the notes at the top of `requirements.txt`).

2. Add your AWS credentials. Copy the example file and fill in your own keys:

   ```
   cp main/private_vars.example.py main/private_vars.py
   ```

   `main/private_vars.py` is in `.gitignore`, so it stays on your machine and is never committed. Don't put real keys in `private_vars.example.py`.

3. Run it from the `main` folder:

   ```
   cd main
   python main.py
   ```
