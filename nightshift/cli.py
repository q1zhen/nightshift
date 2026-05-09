"""Command-line interface and high-level orchestration."""

import argparse
from datetime import datetime
import json
from pathlib import Path

from .agent import *
from .gitops import *


DIGEST = Path.home() / ".nightshift" / "daily-digest.md"


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(
		prog="python3 -m nightshift",
		description="Run Nightshift against the current project or active projects in a containing directory."
	)
	parser.add_argument(
		"--projects-dir",
		type=Path,
		help="Directory whose direct child directories are candidate projects.",
	)
	subparsers = parser.add_subparsers(dest="command")
	subparsers.add_parser(
		"init",
		help="Create the .nightshift directory for the current project.",
	)
	return parser.parse_args()


def discover_projects(projects_dir: Path) -> list[Path]:
	if not projects_dir.exists(): raise SystemExit(f"Projects directory does not exist: {projects_dir}")
	if not projects_dir.is_dir(): raise SystemExit(f"Projects path is not a directory: {projects_dir}")

	projects = []
	for child in sorted(projects_dir.iterdir(), key=lambda item: item.name.lower()):
		if not child.is_dir(): continue
		if (child / ".nightshift").is_dir(): projects.append(child)
	return projects


def init_project(project: Path) -> None:
	nightshift_dir = project / ".nightshift"
	if nightshift_dir.exists():
		raise SystemExit(f"Cannot initialize Nightshift because the path already exists: {nightshift_dir}")
	(nightshift_dir / "plans").mkdir(parents=True, exist_ok=True)
	(nightshift_dir / "runs").mkdir(parents=True, exist_ok=True)
	(nightshift_dir / "TODO.md").touch(exist_ok=True)
	todo_content = "# To-Do List\n\n- [ ] \n"
	(nightshift_dir / "TODO.md").write_text(todo_content, encoding="utf-8")


STATUS_MARKS = {
	"done": "✅",
	"partial": "🔶",
	"failed": "❌",
	"skipped": "⏭️",
	"analysis": "🔍",
}


def reset_digest() -> None:
	DIGEST.parent.mkdir(parents=True, exist_ok=True)
	DIGEST.write_text("", encoding="utf-8")


def append_digest(line: str) -> None:
	with DIGEST.open("a", encoding="utf-8") as handle:
		handle.write(f"{line.rstrip()}\n")


def append_run_log(log_path: Path, heading: str, message: str) -> None:
	with log_path.open("a", encoding="utf-8") as handle:
		handle.write(f"## {heading}\n\n{message}\n\n")


def run_project(project: Path) -> tuple[str, str | None]:
	log_path = None
	try:
		if if_branch_exists(project, NIGHTSHIFT_BRANCH):
			return (
				"Please review or delete.",
				"existing nightshift work",
			)
		
		current_branch = get_current_branch(project)
		git_commit_all(project, "chore: saved WIP for nightshift run")
		print(f"Committed WIP on branch <{current_branch}>")

		run_git(["checkout", "-b", NIGHTSHIFT_BRANCH], project)
		print(f"Checked out from <{current_branch}> to <{NIGHTSHIFT_BRANCH}>")

		started_at = datetime.now().astimezone()
		runs_dir = project / ".nightshift" / "runs"
		runs_dir.mkdir(parents=True, exist_ok=True)
		log_path = runs_dir / f"{started_at.strftime('%Y%m%d-%H%M%S-%f')}.md"
		log_path.write_text(
			f"# Nightshift run {started_at.isoformat(timespec='seconds')}\n\n",
			encoding="utf-8",
		)
		print(f"Created run log at {log_path}")

		print("Running bug fixer ... ", end="", flush=True)
		fixer_output = run_agent(project, "FIXER")
		append_run_log(log_path, "Bug Fixes", fixer_output)
		git_commit_all(project, "docs: finished all bugfixes")
		print("Done")

		print("Running to-do manager ... ", end="", flush=True)
		todo_output = run_agent(project, "TODO_MANAGER")
		append_run_log(log_path, "To-Do Manager", todo_output)
		git_commit_all(project, "docs: updated TODO.md and all plans")
		print("Done")

		print("Running implementer ... ", end="", flush=True)
		implementer_output = run_agent(project, "IMPLEMENTER")
		append_run_log(log_path, "Implementation", implementer_output)
		git_commit_all(project, "docs: implemented all plans")
		print("Done")

		print("Generating summary ... ", end="", flush=True)
		summary_prompt = (PROMPT_DIR / "SUMMARY.md").read_text(encoding="utf-8").strip() \
			.replace("[log]", f".nightshift/runs/{log_path.name}") \
			.replace("[nightshift]", NIGHTSHIFT_BRANCH) \
			.replace("[original]", current_branch)
		summary_output = run_agent_by_prompt(project, summary_prompt, SUMMARY_SCHEMA)
		print("Done")
		return summary_output, None

	except Exception as exc:
		if log_path:
			try:
				append_run_log(log_path, "Error", str(exc))
			except Exception:
				pass
		return (
			"Nightshift did not complete for this project.",
			str(exc),
		)


def main() -> int:
	args = parse_args()

	if args.command == "init":
		init_project(Path.cwd())
		print(f"Initialized {Path.cwd() / '.nightshift'}")
		return 0

	if args.projects_dir:
		projects_dir = args.projects_dir.expanduser().resolve()
		projects = discover_projects(projects_dir)
		if not projects:
			print(f"No active projects found under {projects_dir}")
			return 0
	else:
		projects = [Path.cwd().resolve()]

	print("Projects:")
	print(", ".join(project.name for project in projects))

	reset_digest()
	had_errors = False
	for project in projects:
		print(f"\nWorking on project {project.name}")
		if not is_git_repo(project): 
			print(f"Skipped because {project} is not a git repository")
			continue
		message, error = run_project(project)
		line = ""
		if error:
			print(f"Error [{error}] occurred: {message}")
			line = f"❌ **{project.name}**\n{message}\n{error}\n"
		else:
			summary = json.loads(message)
			status = summary["status"]
			line = f"{STATUS_MARKS.get(status, '❌')} **{project.name}** → {summary['action']}\n{summary['summary']}\n"

		append_digest(line)
		had_errors = had_errors or bool(error)
		print(f"{project.name}: {'failed' if error else 'ok'}")
		print()

	print(f"\nDigest written to {DIGEST}")

	return 1 if had_errors else 0
