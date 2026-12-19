"""Speaking the new language with Amazon Polly."""
import os
import time
from contextlib import closing

import boto3
from playsound import playsound

from . import config


def speak(transcription, voice="Emma"):
    # boto3 finds the AWS keys itself (see config.py)
    polly = boto3.client("polly", region_name=config.AWS_REGION)
    os.makedirs(config.AUDIO_DIR, exist_ok=True)
    tmpfile = os.path.join(config.AUDIO_DIR, "output.mp3")

    for word in transcription.split():
        # generate phoneme tag for polly to read
        phoneme = f"<phoneme alphabet='ipa' ph='{word}'></phoneme>"

        # send to polly, requesting mp3 back
        response = polly.synthesize_speech(
            OutputFormat="mp3",
            TextType="ssml",
            Text=phoneme,
            VoiceId=voice
        )

        if "AudioStream" in response:
            with closing(response["AudioStream"]) as stream:
                with open(tmpfile, "wb") as file:
                    file.write(stream.read())

        playsound(tmpfile)

    time.sleep(0.5)  # wait for the audio to finish playing before continuing
