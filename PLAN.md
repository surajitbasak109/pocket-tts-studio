# Pocket TTS Studio — Implementation Plan

## Objective
Build a lightweight, local-first narration workstation for educational videos. Preserve the existing working Pocket TTS setup and enable scene-based generation, preview, revision and export for Kdenlive.

## Proposed decisions (confirm during discovery)
- Local web application, modular monolith, personal use initially.
- Windows first (existing setup), Linux compatibility where practical.
- React, TypeScript, Vite, Tailwind CSS; Python FastAPI backend.
- SQLite metadata and persistent jobs; local filesystem for audio; SQLAlchemy and Alembic.
- Pocket TTS as the first engine behind a small adapter; English initially.
- CPU-first, one inference worker, one loaded model; no cloud, Redis, Docker or CUDA requirement.
- WAV default; FFmpeg optional for MP3 and advanced exports.
- Loopback-only binding, no authentication initially; no public deployment.

## Phase 0 — Discovery and baseline
- [x] Inspect repository, Git status, existing scripts, Python environment, dependency versions and configuration. Do not overwrite working files.
- [ ] Verify installed Pocket TTS API, model loading, supported languages, voice-state serialization and sample rate against installed package and official documentation.
- [ ] Run existing generation smoke test with a built-in voice; record elapsed time, audio duration and memory if measurable. Never print tokens.
- [x] Identify existing frontend/backend files and propose minimal migration; document blockers and deviations.
- [x] Present findings and request approval before scaffolding. Phase 1 approval is pending.

Acceptance: reproducible baseline or explicit blocker; proposed changes approved.

## Phase 1 — Foundation
- [ ] Add FastAPI app and React/Vite shell, using existing package tooling where possible (uv and pnpm preferred for new setup).
- [ ] Add typed configuration, health/readiness endpoints, local storage initialization, SQLite migrations and tests.
- [ ] Implement engine adapter and model lifecycle; load once in a dedicated inference worker, never on every request. Keep blocking inference off the API event loop. Use one server process initially.
- [ ] Add local development launch instructions and environment example without secrets.

Acceptance: UI and API start locally; health reports readiness accurately; built-in voice smoke test generates a playable WAV; existing setup remains usable.

## Phase 2 — Voice profiles
- [ ] List built-in voices; add preview and profile metadata.
- [ ] Import recordings owned by or explicitly authorized for the user; validate format, size and duration against verified engine limits.
- [ ] Cache voice states if supported by installed version; provide deletion and clear errors. Keep samples and states private.

Acceptance: select and preview a voice; authorized custom profile survives restart; deletion removes unreferenced private assets.

## Phase 3 — Projects and scenes
- [ ] Implement project and scene CRUD, ordering and script editor.
- [ ] Import TXT, Markdown and JSON; preview parsed scenes before committing. Preserve source text and separate spoken text; do not silently discard content.
- [ ] Support existing JSON shape: scenes with scene, duration, image, text_to_speak; treat supplied duration as an estimate, retain unknown metadata where practical.
- [ ] Validate malformed imports and avoid overwriting existing projects without confirmation.

Acceptance: import a multi-scene script, edit/reorder scenes, restart and recover saved data.

## Phase 4 — Generation and audio library
- [ ] Persist jobs with queued/running/succeeded/failed/cancelled/interrupted states; use atomic claims and one inference worker.
- [ ] Generate one scene or batch; expose polling, errors, retry and queued-job cancellation. Running cancellation only if engine safely supports it; otherwise mark cancellation requested and discard output safely.
- [ ] Snapshot text, voice and settings per job; mark assets stale after scene edits. Retain versions and allow selecting an active asset.
- [ ] Write audio to temporary files then atomically publish; reconcile interrupted jobs and orphan files on restart. Measure duration from actual audio metadata.
- [ ] Add audio playback and optional waveform visualization. Report real progress (completed scenes), not fabricated inference percentages.

Acceptance: batch survives API responsiveness; failure and restart recovery tested; regeneration preserves prior versions; WAV plays and duration is correct.

## Phase 5 — Production export
- [ ] Export selected scene WAV files in scene order and optional merged narration.
- [ ] Generate timeline.json, manifest.json and scene-level subtitles.srt from actual audio durations, including any explicitly configured gaps.
- [ ] Validate missing/stale assets, sample rate/channel compatibility, filenames and destination collisions. Never overwrite silently.
- [ ] Offer MP3 only when FFmpeg is available; provide clear fallback to WAV.

Acceptance: exported audio and cumulative timestamps agree within rounding tolerance; SRT is valid; manual Kdenlive import verified by user. No promise of word-level alignment or native Kdenlive project generation.

## Phase 6 — Hardening and distribution
- [ ] Add Windows launch script and Linux equivalent if tested; document setup, backup/restore and troubleshooting.
- [ ] Test clean install, restart, malformed inputs, failed jobs, export collisions and path traversal rejection.
- [ ] Benchmark on target laptop and document limitations; consider packaging only after MVP is stable.

Acceptance: documented repeatable setup and passing automated tests; manual platform checks explicitly recorded.

## Suggested repository layout (adapt to existing code)
```text
frontend/src/{components,features,services,types}/
backend/app/{api,core,engines,models,schemas,repositories,services,workers}/
backend/tests/
backend/migrations/
storage/{voices,projects,exports,temp}/
scripts/
docs/
AGENTS.md
PLAN.md
README.md
.env.example
```
Storage, database, model cache, recordings and secrets must be ignored by Git.

## Data and API outline
Entities: projects, scenes, voices, generation_jobs, audio_assets. Use foreign keys, timestamps, stable IDs and explicit deletion rules. Store relative asset paths; keep selected audio version separate from job history. Enable SQLite foreign keys and use short transactions.

Proposed routes under `/api/v1`: health, readiness, projects, projects/{id}/scenes, voices, jobs, jobs/{id}/cancel, jobs/{id}/retry, audio/{id}, projects/{id}/exports. Define exact contracts during the relevant phase; validate input and return consistent errors. Serve assets by ID, not arbitrary filesystem paths.

## MVP definition and exclusions
MVP: import a JSON script, choose a voice, generate scenes, preview/regenerate, export WAV files and timeline locally. Defer additional engines, multilingual claims, desktop packaging, cloud sync, accounts, advanced audio editing and word-level alignment.

## Execution protocol
Start with Phase 0 only. After approval, work one phase at a time, run relevant checks, update checkboxes only for verified work, and append a short progress entry below. Ask before destructive changes or new architectural dependencies. Report commands, changed files, results, blockers and next action at each checkpoint.

## Progress log
- Initial plan created; repository not inspected, implementation not started, all decisions provisional.
- Phase 0 discovery (2026-12-05). The checkout started clean on `master`. It contains Python CLI scripts and Bash/PowerShell batch runners. There is no frontend, web backend, or database to migrate. The existing Bash runner looks for `.venv` and then system Python, so it skips this checkout's `venv`.
- Environment. The Linux `venv` uses Python 3.14.4 and contains only pip. The Windows baseline described in README uses Python 3.13.2. The UTF-16 requirements file pins Pocket TTS 4.0.1, PyTorch 2.15.0+cpu and SciPy 1.18.1. Node 26.13.1, pnpm 12.23.0 and FFmpeg 8.0.1 are available. Bash syntax and both CLI help checks passed.
- Upstream API review. The [tagged Pocket TTS implementation](https://github.com/kyutai-labs/pocket-tts/blob/v4.0.1/pocket_tts/models/tts_model.py) defaults to English and documents French, German, Portuguese, Italian, Spanish and Dutch models. It exposes voice conditioning from built-in names and saved states, generation from text and a voice state, and a model sample rate. The [state serializer](https://github.com/kyutai-labs/pocket-tts/blob/v4.0.1/pocket_tts/models/model_state.py) uses safetensors. The [default English configuration](https://github.com/kyutai-labs/pocket-tts/blob/v4.0.1/pocket_tts/config/english_2026-10.yaml) specifies 24 kHz mono. Local runtime verification is pending.
- Smoke test blocked. `HF_HUB_OFFLINE=1 venv/bin/python test.py` exited with `ModuleNotFoundError: No module named 'pocket_tts'`. No Pocket TTS model was found in the configured Hugging Face Hub cache. The timed attempt stopped at import after 0.03 s with 13,908 KiB peak RSS, so generation timing, WAV duration and inference memory are unavailable.
- Proposed foundation. First reproduce the Alba baseline in a dedicated project Python environment with CPU dependencies and model weights. After foundation approval, add a React/Vite shell with TypeScript, Tailwind and pnpm alongside a loopback FastAPI service, then add typed configuration, health/readiness, SQLite migrations and a single inference worker. Keep the CLI scripts usable alongside the app. Phase 1 is pending approval.
- Dependency diagnosis. On Linux x86-64 with Python 3.14.4, a PyPI-only pip dry run failed at `torch==2.15.0+cpu`. Adding `https://download.pytorch.org/whl/cpu` as an extra index resolved all 50 pinned requirements and selected the matching CPU wheel. Installation and inference are pending.
- Phase 0 checkpoint. Rechecked the Linux `venv` with `venv/bin/python -m pip list` and confirmed it contains only pip. Bash syntax and both CLI help checks passed again. The offline Alba smoke test still exits at the Pocket TTS import. Git already tracks two recording paths despite the `recordings/` ignore rule. The working tree contains changes to those paths and `create_voice.py`, which were preserved. Next, approve the local baseline setup and any required model download, then review Phase 1 scaffolding at the approval gate.
- Phase 0 dependency setup. Installed all 50 pinned requirements in the existing Linux `venv` using PyPI and the PyTorch CPU index. `venv/bin/python -m pip check` found no broken requirements. Pocket TTS 4.0.1, PyTorch 2.15.0+cpu and SciPy 1.18.1 imported successfully, and a CPU tensor check passed. Model download and Alba inference remain pending.
- CLI maintenance. `generate.py` now accepts fractional and whole-second pause markers. A mocked CLI run verified silence lengths in the WAV for `0.5s`, `0.1s`, and `1s`. Updated the README example.
