import os

# The repository root (two folders up from this file: src/fantasy_lang/).
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Phoneme caches, saved mappings and audio output.
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
