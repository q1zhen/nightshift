# Nightshift — Instructions

Nightshift is a small Python overnight orchestrator that runs `codex` steps against local projects. Keep the codebase lean: aggressively remove unnecessary abstractions, wrapper functions, and parameters that are effectively constants or serve no purpose.

## Running

```bash
python3 -m nightshift init
python3 -m nightshift
python3 -m nightshift --projects-dir ~/active
```

There are no automated tests. Validate changes by reading the logic directly.

## Conventions

- Pure stdlib — no third-party dependencies.
- All git operations go through `gitops.run_git`; do not call `subprocess` with git directly elsewhere.
- Prompts are static files; do not generate prompt text in Python.
- The digest is overwritten at the start of each orchestrator run, then one status/action line is appended after each project finishes.
- `run_project` catches all exceptions and returns them as an error string — do not let errors propagate past that boundary.

## What agents should do in this repo

- Keep in mind that this is a small script-like project so remove any wrapper, parameter, or abstraction that exists solely to re-expose something already provided by the standard library or subprocess. Most components are only used once any way.
- Do not add new prompt-construction logic in Python — edit the `.md` files instead.
- Do not add optional flags or config knobs unless a concrete use case requires them.
- Prefer flat, readable functions over class hierarchies. Respect existing code style.
- Resist splitting unless a file becomes genuinely unwieldy.
- `README.md` should be human-friendly and introduce this project to new users and kept up to date.
- You are encouraged to keep this `AGENTS.md` file updated regularly in accordance to new changes.

## Per-project `.nightshift` layout

Active projects (those Nightshift will process) must have:

```
project/
  .nightshift/
    plans/
    runs/
    TODO.md
```
