# YC Paxel Playbook & Troubleshooting Reference

Reference guide for **Y Combinator Paxel** (`https://paxel.ycombinator.com/`), covering how it works with Google Antigravity, what it measures, privacy boundaries, and Windows/Docker troubleshooting.

---

## 1. How Paxel Works With Google Antigravity

1. **Native Antigravity Support:** Paxel's collector natively reads Antigravity conversation transcripts from:
   - POSIX: `~/.gemini/antigravity/brain/*/logs/transcript.jsonl`
   - Windows: `C:\Users\<user>\.gemini\antigravity\brain\*\logs\transcript.jsonl`
   Attribution (workspace path and Git remote) is extracted from the sibling SQLite databases `~/.gemini/antigravity/conversations/<uuid>.db`.
2. **Other Supported Harnesses (Scanned Automatically):** Claude Code, Cursor, OpenAI Codex CLI, Gemini CLI, and VS Code Copilot.
3. **Local Container Execution:** Running `curl -fsSL https://paxel.ycombinator.com/upload.sh | bash` pulls and runs YC's local Docker container (`ghcr.io/yc-software/paxel-client`).
4. **Local Privacy Boundary:**
   - Your source code, working tree, and `.env` secret files stay local on your machine.
   - The container processes interaction logs locally, redacts sensitive details/credentials using regex patterns, and uploads summary prompts and behavioral metadata to build your profile.
   - For maximum isolation on confidential/client repos, always pass `--no-repo` so Git repository history is not mounted.

---

## 2. The 5 Builder Profile Dimensions & Behavioral Signals

| Dimension | What Paxel Evaluates | How to Improve Your Score |
| :--- | :--- | :--- |
| **1. Steering** | How actively you guide, course-correct, and interrupt agents when they drift | Interrupt early when an agent edits the wrong file or over-engineers; give crisp corrective constraints. |
| **2. Planning** | How consistently you enforce plan/design mode before generating code | Use spec/shaping gates (`product-shaper`, `spec-kit`) before letting agents write multi-file code. |
| **3. Execution & Velocity** | Code shipped, PRs opened, and parallel agent orchestration | Run clean vertical slices and parallelize independent tasks across workspaces. |
| **4. Engineering Rigor** | Edge-case handling, test verification, and disciplined debugging loops | Enforce "No Done Without Proof" (tests + static analysis + diff audits) instead of blind retries. |
| **5. Product Instinct** | How you iterate on UX and challenge the agent on implementation trade-offs | Push back on generic UI/UX and validate core user flows before scaling. |

### Behavioral Traits Highlighted by Paxel
- **Builder Archetypes:** e.g., *The Architect* (plans first, sets scaffolding), *The Velocity Machine* (high-speed parallel runner), *The Quality Guardian*.
- **Parallel Agents:** Concurrent agent sessions managed across workspaces.
- **Prompt Habits:** Average prompt length and most repeated steering phrases.
- **"Crash Outs":** Moments where you used all-caps or sharp stops to halt an agent violating instructions.
- **Growth Edge:** Concrete, session-backed advice targeting your biggest workflow bottleneck.

---

## 3. Windows & Docker Troubleshooting

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `docker info` exits `1` / pipe error | Docker Desktop is installed but engine is stopped | Open **Docker Desktop** from Start Menu, wait 10–20s until bottom-left shows **"Engine running"** (green), or pass `--start-docker`. |
| `bash` not found in PowerShell | Git Bash is not on default `PATH` | `paxel_runner.py` auto-checks `D:\Program Files\Git\bin\bash.exe` and `C:\Program Files\Git\bin\bash.exe`, or pass `--bash-path`. |
| `upload.sh` fails on Windows path conversion | Running raw `curl \| bash` inside PowerShell without Git Bash | Always invoke via `paxel_runner.py --run` or `& "D:\Program Files\Git\bin\bash.exe" -c "..."`. |
| `sqlite3` missing warning | Paxel falls back to transcript-based matching | Install SQLite via `winget install sqlite.sqlite` for precise Git remote attribution. |
| **"Silent Wait" Deadlock** | Subshell `start` fails in background; browser doesn't open while CLI waits for click | `paxel_runner.py` sniffs device code in real-time and auto-pops host browser via native Python `webbrowser.open()`. Once authorized, `~/.paxel/token` makes all future runs 100% headless. |
| **Exit Code 125 / Unexpected EOF** | WSL2 / Docker RAM limit hit during Step 6/7 session summarization (OOM kill) | Run `paxel_runner.py --fix-memory` (sets 4GB RAM + 4GB swap in `~/.wslconfig`) and run `wsl --shutdown`. |
| **`/dev/tty: No such device`** | Fresh directory has 0 matching sessions; `upload.sh` tries interactive prompt | `paxel_runner.py` enforces **Fail-Closed Workspace Isolation**: it halts with exit code 1 to protect your privacy and prevent cross-project leaks. Run agent sessions in this repo first, or pass explicit `--mode all`. |
| Official YC skill path | Installed alongside this skill | `~/.gemini/config/skills/paxel-remote-setup/SKILL.md` (callable via `/paxel-remote-setup`). |
