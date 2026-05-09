"""Small git helpers used by the orchestrator."""

import subprocess
from pathlib import Path


NIGHTSHIFT_BRANCH = "nightshift"


def run_git(args: list[str], project: Path, check: bool = True) -> subprocess.CompletedProcess[str]:
	return subprocess.run(
		["git", *args],
		cwd=project,
		text=True,
		stdout=subprocess.PIPE,
		stderr=subprocess.STDOUT,
		check=check,
	)


def is_git_repo(project: Path) -> bool:
	result = run_git(["rev-parse", "--is-inside-work-tree"], project, check=False)
	return result.returncode == 0 and result.stdout.strip() == "true"

def get_current_branch(project: Path) -> str:
	result = run_git(["branch", "--show-current"], project)
	return result.stdout.strip()

def if_branch_exists(project: Path, branch: str) -> bool:
	result = run_git(["rev-parse", "--verify", branch], project, check=False)
	return result.returncode == 0

def git_commit_all(project: Path, message: str) -> None:
	# This is intentional for committing everything in case there are changes
	# So it does not matter if there are no changes
	run_git(["add", "-A"], project)
	run_git(["commit", "-m", message], project)

if __name__ == "__main__":
	print(is_git_repo(Path.cwd()))
	print(get_current_branch(Path.cwd()))
	print(if_branch_exists(Path.cwd(), "nightshift"))
