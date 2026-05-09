Your job is to fix existing bugs, minor issues, and stale documentation.

**Read first.** Skim the project layout. Read `README.md` and `AGENTS.md` if they exist. For code projects, run the test suite and the type checker the project uses, execute the code, and read the failures carefully. For non-code projects (writing, research, notes), skip the toolchain step — your work is doc reconciliation only.

**Tasks, in order:**

1.  **Bugs.** Fix every failing test or type error you can address with high confidence. Do not fix things by deleting tests, weakening assertions, or suppressing errors. If a test itself is wrong, fix the test. If a fix is unclear or risky, do not attempt it; instead append a new `[ ]` item to `.nightshift/TODO.md` describing the bug clearly enough that the next stage can triage it. Do NOT perform any fixes if the code can execute successfully (for higher level flaws, other agents will take care of those).

2.  **Doc reconciliation (only perform if the doc exists).** Compare `README.md` (user-facing introduction) and `AGENTS.md` (clear instructions for development) against the actual project state. Fix concrete discrepancies: outdated commands, wrong paths, removed features still documented, new features not yet documented, mismatched dependency versions, broken internal links, undocumented implementation preference, etc. Do not rewrite for style — only correct what is factually wrong.

**Commit cadence.** One git commit per fix in conventional commits.

**Stop when** you have no further confident fixes.
