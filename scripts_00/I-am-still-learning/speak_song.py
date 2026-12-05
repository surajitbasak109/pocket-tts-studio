"""Read a script with [pause=Ns] tags aloud using Pocket TTS.

Install:  pip install pocket-tts scipy numpy
Run:      python speak_song.py
Own voice: python speak_song.py --voice my_voice.wav
"""
import argparse
import re

import numpy as np
import scipy.io.wavfile
from pocket_tts import TTSModel

PAUSE = re.compile(r"\[pause=(\d+(?:\.\d+)?)s\]")

ap = argparse.ArgumentParser()
ap.add_argument("--script", default="Im Still Learning TTS Script.txt")
ap.add_argument("--voice", default="alba")
ap.add_argument("--out", default="im_still_learning_voice.wav")
args = ap.parse_args()

model = TTSModel.load_model()
voice = model.get_state_for_audio_prompt(args.voice)
rate = model.sample_rate

with open(args.script, encoding="utf-8") as f:
    pieces = PAUSE.split(f.read())  # text, seconds, text, seconds, ...

chunks = []
for i, piece in enumerate(pieces):
    if i % 2:
        chunks.append(np.zeros(int(float(piece) * rate), dtype=np.float32))
    elif piece.strip():
        text = " ".join(piece.split())
        print(text)
        chunks.append(model.generate_audio(voice, text).numpy().astype(np.float32))

scipy.io.wavfile.write(args.out, rate, np.concatenate(chunks))
print("Saved", args.out)
