
from pathlib import Path

from pocket_tts import TTSModel
from scipy.io.wavfile import write

OUTPUT_DIR = Path("output")
VOICE_PATH = "voices/my_voice.safetensors"

OUTPUT_DIR.mkdir(exist_ok=True)

print("Loading Pocket TTS...")
model = TTSModel.load_model()

print("Loading your voice...")
voice = model.get_state_for_audio_prompt(VOICE_PATH)

print("\nVoice-over generator is ready!")

while True:
    text = input("\nEnter text (or 'exit'): ").strip()

    if text.lower() == "exit":
        break

    if not text:
        continue

    filename = input("Enter output filename: ").strip()
    filename = Path(filename or "voice-over").stem

    output_path = OUTPUT_DIR / f"{filename}.wav"

    print("Generating audio...")

    audio = model.generate_audio(voice, text)

    write(
        str(output_path),
        model.sample_rate,
        audio.numpy()
    )

    print(f"Audio saved: {output_path}")

print("Goodbye!")
