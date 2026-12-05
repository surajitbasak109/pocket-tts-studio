
from pathlib import Path

from pocket_tts import TTSModel, export_model_state

Path("voices").mkdir(exist_ok=True)

print("Loading Pocket TTS...")
model = TTSModel.load_model()

print("Processing reference voice...")

voice = model.get_state_for_audio_prompt(
    "recordings/my_voice.wav",
    truncate=True
)

print("Exporting voice profile...")

export_model_state(
    voice,
    "voices/my_voice.safetensors"
)

print("Voice profile created successfully!")
