"""Settings and folder locations.

AWS keys are never stored in the code. boto3 finds them on its own, in this order:
  1. AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY, which can come from a .env file
     at the top of the repository (copy .env.example to .env)
  2. your AWS profile in ~/.aws/credentials (set up with `aws configure`)
"""
import os

from dotenv import load_dotenv

# The repository root (two folders up from this file: src/fantasy_lang/).
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Folders under data/
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
CACHE_DIR = os.path.join(DATA_DIR, "cache")        # phonemes of the sample texts
MAPPINGS_DIR = os.path.join(DATA_DIR, "mappings")  # saved mappings, one folder per language
AUDIO_DIR = os.path.join(DATA_DIR, "audio")        # Polly's last audio clip (gitignored)

# Values already set in your shell win over the .env file.
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

# Amazon Polly
AWS_REGION = os.environ.get("AWS_REGION", "us-west-2")
