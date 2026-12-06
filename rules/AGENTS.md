# YC Paxel Agent Rules & Execution Contract

These rules are active across all workspaces whenever the **YC Paxel** plugin is enabled.

## 1. Privacy & Boundary Guarantees
- **Local Secret Stripping:** Always strip `.env*` files, raw API keys (`sk-*`, `AIza*`, `ghp_*`), bearer tokens, and private SSH/GPG keys locally via AST/regex before any git tree or transcript data enters the Paxel Docker container.
- **Scope Integrity:** Respect the chosen telemetry scope:
  - `workspace`: Only inspect the current repository and transcripts referencing this directory.
  - `no-repo`: Completely unmount the repository filesystem; parse only sanitized agent prompt metadata.
  - `all`: Only aggregate high-level metrics across projects without exporting proprietary logic.

## 2. In-IDE 'YC Patch' Remediation
- **Action Over Discourse:** When Paxel identifies Growth Edges (e.g. Planning Deficit, Crash Outs, Verification Deficit), do not merely display scores or abstract feedback.
- **Synthesize Executable Hunks:** Always formulate an atomic, minimal diff for `AGENTS.md` (or `CLAUDE.md` / `GEMINI.md`) using the Growth Edge Matrix.
- **Human In The Loop:** Never commit or apply a YC Patch without the user clicking the apply action in the UI or confirming the diff in chat.

## 3. Docker Daemon & Background Reliability
- **Non-Interactive TTY Gate:** Background agent tasks run without interactive stdin. If `~/.paxel/token` is absent, never execute blocking `read` prompts; immediately surface the 1-click device auth URL (`https://paxel.ycombinator.com/auth/cli?code=...`).
- **Daemon Health Verification:** Always run pre-flight (`docker info`) before initiating container runs to avoid broken pipe exceptions.
- **2-Strike Rule:** If Docker fails twice consecutively with the same error, halt immediately and output root-cause diagnostics (WSL2 status on Windows, socket permissions on Linux, Colima/Docker Desktop on macOS).
