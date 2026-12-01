
from pathlib import Path

from pocket_tts import TTSModel
from scipy.io.wavfile import write

Path("output").mkdir(exist_ok=True)

print("Loading Pocket TTS...")
model = TTSModel.load_model()

print("Loading voice...")
voice = model.get_state_for_audio_prompt("alba")

text = """
Welcome to this tutorial.
Today we are going to build a flashcard application
using HTML, JavaScript and Tailwind CSS.
"""

print("Generating audio...")
audio = model.generate_audio(voice, text)

write(
    "output/test.wav",
    model.sample_rate,
    audio.numpy()
)

print("Audio saved: output/test.wav")
