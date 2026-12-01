# AGENTS.md — Pocket TTS Studio

## Mission and scope
Build a local-first, lightweight voice-over production studio around the existing working Pocket TTS installation. Read `PLAN.md` before modifying code. Start with Phase 0 discovery only; wait for user approval before scaffolding or migrating. More specific nested AGENTS.md instructions apply within their directories.

## Working rules
- Inspect Git status, repository structure, existing scripts and dependency configuration first. Preserve user changes and working generation scripts. Never reset, clean, overwrite or delete unrelated work.
- Treat the stack in PLAN.md as proposed, not evidence of existing implementation. Prefer minimal changes and existing tooling. Ask before changing architecture, adding major dependencies, destructive operations or expanding scope.
- Implement one approved phase at a time. Do not claim tests passed unless actually run. Record completed tasks and blockers in PLAN.md; do not mark unverified tasks complete.
- Do not commit, push, publish or deploy without explicit authorization.

## Architecture and engineering
- Use a modular monolith: React/TypeScript UI, FastAPI API, SQLite metadata and filesystem audio, subject to discovery approval.
- Keep inference behind an engine adapter. Verify installed Pocket TTS signatures and supported capabilities; never invent APIs, languages, settings or hardware acceleration support.
- Load model once per inference worker; use one worker initially, CPU-first. Keep blocking work off the API event loop. Avoid duplicate model loads and unbounded concurrency.
- Persist job state, use atomic job claims and safe output publication; recover interrupted jobs explicitly. Use real progress, actionable errors and immutable generation snapshots.
- Separate HTTP handlers, business logic, persistence and inference. Use typed schemas, explicit validation, small functions and clear names. Avoid speculative abstractions.
- Keep audio assets on disk, metadata in SQLite. Use migrations for schema changes, foreign keys and short transactions. Resolve paths within managed storage; reject traversal and unsafe filenames.
- Default to WAV; use actual generated audio duration for timeline and scene-level subtitles. Preserve previous generations and original imported scripts. Do not silently overwrite exports.

## Privacy and local security
- Bind services to 127.0.0.1 by default. Restrict browser origins to the local UI; validate Host/Origin for sensitive operations and avoid wildcard CORS. Do not expose the service to LAN or internet without a separate security design.
- Never print, commit or request unnecessary Hugging Face tokens. Use existing secure credential mechanisms or environment variables; `.env.example` contains placeholders only.
- Ignore secrets, databases, recordings, voice states, generated audio, model caches and temporary files in Git. Do not upload private assets or enable telemetry without explicit consent.
- Only use built-in voices or recordings owned by or explicitly authorized for the user. Validate uploads and provide deletion controls. Use synthetic or nonpersonal fixtures in tests.

## Frontend conventions
- Keep UI accessible, keyboard-friendly and responsive. Show loading, empty, error and readiness states.
- Use typed API clients and feature-oriented modules. Avoid duplicating server state unnecessarily. Poll jobs initially; do not invent progress percentages.
- Confirm destructive actions and export overwrites; preserve unsaved edits where practical.

## Testing and commands
Discover actual commands from package manifests and README before running them. For a new approved scaffold, prefer Pytest for backend and Vitest for frontend, plus configured lint/type checks and production build. Use mocks for routine inference tests and a separate opt-in real-model smoke test. Do not download large models or install system-wide dependencies without approval. Test failure paths, persistence, restart recovery, path validation and export timing. Document checks that cannot run on the current machine.

## Checkpoint response format
At each checkpoint report:
1. Phase and objective.
2. Findings or changes, with file paths.
3. Commands run and actual results.
4. Blockers, assumptions and deviations.
5. PLAN.md progress updates and next proposed action.

Stop at approval gates. The first response should contain discovery findings and a proposed foundation change list, not an unsolicited rewrite of the repository.
