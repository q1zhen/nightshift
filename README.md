# Nightshift

Nightshift is a small Python orchestrator for running `codex exec` across local projects overnight. It finds active projects, commits any current work as WIP, switches to a `nightshift` branch, asks Codex to prepare and work through local project tasks, then writes a morning digest to `~/.nightshift/daily-digest.md`.

## Requirements

- Python.
- The Codex CLI available as `codex`.
- Each active project must be a Git repository with this layout:

```text
project/
	.nightshift/
		plans/
		runs/
		TODO.md
```

## Usage

Initialize a project:

```bash
python3 -m nightshift init
```

Run the current directory as one project:

```bash
python3 -m nightshift
```

Run every active project under a directory:

```bash
python3 -m nightshift --projects-dir ~/active
```

## Digest

Nightshift overwrites `~/.nightshift/daily-digest.md` at the start of each orchestrator run. After each project finishes, it appends one compact line:

```text
✅ api-server/fix-flaky-auth-test — root-caused race in token refresh, patched, tests green → REVIEW PR #142
```

The summary step asks Codex for JSON that conforms to `nightshift/schemas/summary.json`, then renders those stable fields into that line format.

## Run Logs

Each project run creates a timestamped markdown log under `.nightshift/runs/`. Nightshift appends each Codex step's returned message to that file as the run progresses.
