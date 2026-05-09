"""Prompt loading and coding-agent invocation."""

import subprocess
from pathlib import Path


PROMPT_DIR = Path(__file__).resolve().parent / "prompts"
SUMMARY_SCHEMA = Path(__file__).resolve().parent / "schemas" / "summary.json"


def run_agent(project: Path, prompt_name: str, schema: Path | None = None) -> str:
	prompt = (PROMPT_DIR / f"{prompt_name}.md").read_text(encoding="utf-8").strip()
	return run_agent_by_prompt(project, prompt, schema)

def run_agent_by_prompt(project: Path, prompt: str, schema: Path | None = None) -> str:
	command = ["codex", "exec"]
	if schema: command.extend(["--output-schema", str(schema)])
	command.extend(["--sandbox", "workspace-write", prompt])

	result = subprocess.run(
		command,
		cwd=project,
		text=True,
		stdout=subprocess.PIPE,
		stderr=subprocess.PIPE,
		check=False,
	)
	if result.returncode != 0:
		output = "\n".join(
			part for part in (result.stdout.strip(), result.stderr.strip()) if part
		)
		raise RuntimeError(
			f"agent failed with exit code {result.returncode}\n{output}"
		)
	return result.stdout.strip()
