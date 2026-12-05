import argparse
import re
from pathlib import Path

OUTPUT_DIR = Path("output")
VOICE_PATH = "voices/my_voice.safetensors"
PAUSE_MARKER = re.compile(r"^[ \t]*\[pause=([0-9]+(?:\.[0-9]+)?)s\][ \t]*$", re.MULTILINE)


def render_audio(model, voice, text):
    import numpy as np

    sections = PAUSE_MARKER.split(text)
    if len(sections) == 1:
        return model.generate_audio(voice, text).numpy()

    clips = []
    narration = sections[::2]
    for index, seconds in enumerate(sections[1::2]):
        paragraph = narration[index].strip()
        if paragraph:
            clips.append(model.generate_audio(voice, paragraph).numpy())
        pause_samples = round(float(seconds) * model.sample_rate)
        clips.append(np.zeros(pause_samples, dtype=np.float32))

    paragraph = narration[-1].strip()
    if paragraph:
        clips.append(model.generate_audio(voice, paragraph).numpy())
    return np.concatenate(clips)


def save_audio(model, voice, text, filename):
    from scipy.io.wavfile import write

    output_path = OUTPUT_DIR / f"{filename}.wav"

    print("Generating audio...")

    audio = render_audio(model, voice, text)

    write(
        str(output_path),
        model.sample_rate,
        audio
    )

    print(f"Audio saved: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Generate a WAV voice-over.")
    parser.add_argument("text_file", nargs="?", type=Path, help="UTF-8 text file to narrate")
    args = parser.parse_args()

    if args.text_file is not None:
        try:
            text = args.text_file.read_text(encoding="utf-8-sig").strip()
        except (OSError, UnicodeError) as error:
            parser.error(f"could not read {args.text_file}: {error}")

        if not text:
            parser.error(f"text file is empty: {args.text_file}")

    from pocket_tts import TTSModel

    OUTPUT_DIR.mkdir(exist_ok=True)

    print("Loading Pocket TTS...")
    model = TTSModel.load_model()

    print("Loading your voice...")
    voice = model.get_state_for_audio_prompt(VOICE_PATH)

    if args.text_file is not None:
        save_audio(model, voice, text, args.text_file.stem)
        return

    print("\nVoice-over generator is ready!")

    while True:
        text = input("\nEnter text (or 'exit'): ").strip()

        if text.lower() == "exit":
            break

        if not text:
            continue

        filename = input("Enter output filename: ").strip()
        filename = Path(filename or "voice-over").stem
        save_audio(model, voice, text, filename)

    print("Goodbye!")


if __name__ == "__main__":
    main()
