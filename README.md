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

## Create a voice profile

1. Save a WAV recording of your own voice, or a voice you have permission to use, as `recordings/my_voice.wav`. Create the `recordings` folder if needed.
2. If Pocket TTS asks for access to the voice-cloning model, accept the terms on the [Pocket TTS model page](https://huggingface.co/kyutai/pocket-tts), then run `.\.venv\Scripts\hf.exe auth login`.
3. Create the reusable voice profile. Rerun this command whenever you replace the reference recording.

   ```powershell
   .\.venv\Scripts\python.exe create_voice.py
   ```

   This writes `voices/my_voice.safetensors`.

## Usage

Run these commands from the project root after creating `voices/my_voice.safetensors`.

### Generate from a text file

Pass a UTF-8 text file as the argument to generate a WAV without interactive prompts.

```powershell
.\.venv\Scripts\python.exe generate.py script1.txt
```

This reads the whole file and saves it as `output/script1.wav`. The WAV takes its name from the input file, so a file named `lesson 01.txt` produces `output/lesson 01.wav`. Put quotes around paths that contain spaces.

```powershell
.\.venv\Scripts\python.exe generate.py "C:\Scripts\lesson 01.txt"
```

### Process a directory

On Windows 11, open PowerShell in the project root and run:

```powershell
.\generate-batch.ps1 .\scripts
```

If PowerShell's execution policy blocks the script, run it in a separate process with a policy override for that process:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\generate-batch.ps1 .\scripts
```

From Git Bash on Windows or Bash on Linux, run:

```bash
bash generate-batch.sh scripts
```

Both runners process regular `.txt` files directly inside the directory, including uppercase extensions. Quote a directory path if it contains spaces. After each file, the runner reports its result and elapsed time in seconds before starting the next file. It continues after individual failures and exits with a nonzero status if any file failed.

### Insert timed pauses

Put a pause marker on its own line in a text file. Use whole or fractional seconds, such as `[pause=5s]`, `[pause=0.5s]`, or `[pause=0.1s]`.

```text
Take a moment to answer the question.
[pause=0.5s]
Now let's look at the answer.
```

The generator inserts half a second of silence between the spoken sections in the same WAV file.

### Enter text interactively

```powershell
.\.venv\Scripts\python.exe generate.py
```

Enter one line of text at a time and choose a filename. Press Enter at the filename prompt to use `voice-over.wav`. Enter `exit` at the text prompt to quit.

Both modes save WAV files in `output/`. Reusing an output filename overwrites the previous file.

The `recordings/`, `voices/`, and `output/` folders are ignored by Git.
