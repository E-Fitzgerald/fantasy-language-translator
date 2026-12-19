"""Speaking the new language with Amazon Polly."""
from contextlib import closing

import boto3

from . import config


def _polly():
    # boto3 finds the AWS keys itself (see config.py)
    return boto3.client("polly", region_name=config.AWS_REGION)


# Asks Polly to say one word written in IPA.
# returns: mp3 bytes
def synthesize_word(word, voice="Emma", polly=None):
    polly = polly or _polly()
    # generate phoneme tag for polly to read
    phoneme = f"<phoneme alphabet='ipa' ph='{word}'></phoneme>"

    # send to polly, requesting mp3 back
    response = polly.synthesize_speech(
        OutputFormat="mp3",
        TextType="ssml",
        Text=phoneme,
        VoiceId=voice
    )

    if "AudioStream" not in response:
        return b""
    with closing(response["AudioStream"]) as stream:
        return stream.read()


# Says a whole transcription, word by word, as one mp3 clip
# (mp3 clips can be joined end to end). Used by the window, which plays it in the page.
# returns: mp3 bytes
def synthesize(transcription, voice="Emma"):
    polly = _polly()
    return b"".join(synthesize_word(word, voice, polly) for word in transcription.split())
