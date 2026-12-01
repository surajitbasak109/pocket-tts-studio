# Pocket TTS Studio

Pocket TTS Studio is a Python command-line project for turning text into WAV voice-overs with [Pocket TTS](https://huggingface.co/kyutai/pocket-tts). It includes a demo with the built-in Alba voice and an interactive generator that reuses a voice profile created from a reference recording.

## Setup on Windows

The existing project environment uses Python 3.13.2. Run these commands in PowerShell from the project root. If you already have a working `.venv`, you can skip this setup.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu "torch==2.15.0+cpu"
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Pocket TTS may need internet access to download model files on first use.

## Generate a sample

```powershell
.\.venv\Scripts\python.exe test.py
```

This reads the tutorial text embedded in `test.py` with the built-in Alba voice and writes `output/test.wav`.

## Generate a voice-over with a reference recording

1. Save a WAV recording of your own voice, or a voice you have permission to use, as `recordings/my_voice.wav`. Create the `recordings` folder if needed.
2. If Pocket TTS asks for access to the voice-cloning model, accept the terms on the [Pocket TTS model page](https://huggingface.co/kyutai/pocket-tts), then run `.\.venv\Scripts\hf.exe auth login`.
3. Create the reusable voice profile. Rerun this command whenever you replace the reference recording.

   ```powershell
   .\.venv\Scripts\python.exe create_voice.py
   ```

   This writes `voices/my_voice.safetensors`.

4. Start the interactive generator.

   ```powershell
   .\.venv\Scripts\python.exe generate.py
   ```

   Enter one line of text at a time and choose a filename. Files are saved to `output/` with a `.wav` extension. Press Enter at the filename prompt to use `voice-over.wav`. Reusing a filename overwrites the previous file. Enter `exit` at the text prompt to quit.

`script1.txt` contains sample narration you can paste into the generator. The `recordings/`, `voices/`, and `output/` folders are ignored by Git.
