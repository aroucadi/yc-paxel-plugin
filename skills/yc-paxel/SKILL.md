---
name: yc-paxel
description: Runs and manages Y Combinator's Paxel builder analytics (paxel.ycombinator.com) from any repository folder across Google Antigravity, Claude Code, Gemini CLI, Codex, and Cursor. Performs deterministic pre-flight checks for Docker Desktop, Git Bash, SQLite3, and multi-harness session transcripts, selects the right privacy/scope flags (workspace, --all, --no-repo), launches the local Paxel container safely, and tracks longitudinal Builder Profile scores. Activates when the user asks to run Paxel, benchmark AI coding sessions, check their YC Builder Profile, or analyze agent steering and velocity.
---

# YC Paxel — On-Demand Builder Analytics Skill

This skill lets you invoke **Y Combinator Paxel** cleanly from **any repository folder** without manually wrestling with Windows PowerShell vs. Git Bash syntax, dead Docker engines, or missing transcript paths.

**Core Operating Axiom:** **Pre-flight before launch, confirm scope before upload.** Never pipe remote scripts into a broken Docker environment or mount a sensitive repository without confirming the exact scope (`workspace`, `--all`, or `--no-repo`).

---

## 0. Mandatory Pre-Flight Inspection

Before running Paxel from the current repository folder:

1. **Run the Deterministic Pre-Flight Check:**
   ```bash
   py scripts/paxel_runner.py --preflight --format table
   ```
   *(or `python3 scripts/paxel_runner.py --preflight` on POSIX systems)*

   This zero-dependency Python 3 standard library script verifies:
   - **Docker Desktop Engine & Memory:** Runs `docker info` to confirm the daemon is actively running and verifies container memory headroom (>= 2.5GB recommended; auto-fixes low memory via `--fix-memory`).
   - **Bash Runtime:** Resolves POSIX `bash` or Windows Git Bash (including `D:\Program Files\Git\bin\bash.exe` and `C:\Program Files\Git\bin\bash.exe`).
   - **SQLite3 Status:** Verifies whether `sqlite3` is available for capturing Git remotes attribution (graceful fallback if absent).
   - **Auth Token Status:** Checks whether a saved token exists at `~/.paxel/token` (enabling headless runs) or supports `--token <yk_token>`.
   - **Multi-Harness Transcripts:** Scans session logs across Google Antigravity (`~/.gemini/antigravity/brain`), Claude Code (`~/.claude/projects`), Gemini CLI, Codex, and Cursor.
   - **Current Workspace Context & Session Matches:** Detects whether the current directory is a Git repository, checks for `.env*` files, and probes whether current workspace has matching sessions (strictly failing closed if zero sessions match to prevent cross-project data leaks; Paxel will NEVER silently expand scope to `--mode all`).

2. **Load Reference Guides On Demand:**
   - For the 5 Builder Profile dimensions, Archetypes, flag trade-offs, privacy boundary, and Docker/Windows troubleshooting -> read `references/paxel-playbook.md`.
   - For mapping Paxel feedback ("Crash Outs", "Long agent runs") into actionable agent rules -> read `references/growth-edge-matrix.md`.

3. **Check Longitudinal History (Optional):**
   - Inspect `.agents/paxel-history.md` in the workspace root if present to compare against previous Builder Profile scores.

---

## 1. Four-Phase Execution Workflow

Execute phases strictly in order.

### Phase 1: Environment Gate & Token Clarity (Fail-Fast)

Inspect the `--preflight` output:
- **If Docker Desktop is NOT running (exit code `1`):** Stop immediately. Instruct the user to open **Docker Desktop**, wait 10–20 seconds until the bottom-left engine indicator turns green (**"Engine running"**), or pass `--start-docker` on Windows.
- **If Git Bash is missing on Windows:** Report the missing binary and ask for the custom `bash.exe` path (`--bash-path`).
- **If zero session transcripts are found across any harness:** Inform the user before running so they do not waste a 10–20 minute container run on empty logs.
- **Token & Auth Clarity:** Always explain the authentication model upfront:
  - **Local Guest Mode (Default):** No token required. Analysis runs locally with zero cloud upload; generates local AST metrics and YC Patches.
  - **YC Founder Account (Optional):** Requires 1-click browser device authorization (`https://paxel.ycombinator.com/auth/cli`) or saved token in `~/.paxel/token` to publish to the online founder profile.
- **Day 0 Zero-Hallucination Guardrail:** If no previous container benchmark has run (`~/.paxel/history.json` or `.agents/paxel-history.md` has no scores), strictly report **"Status: UNCALIBRATED (Day 0)"**. NEVER fabricate mock scores (e.g. "The Velocity Machine", "Steering: 88").

### Phase 2: Scope & Privacy Selection

Confirm which of the 3 Paxel modes the user wants for this run:

| Mode | CLI Flag Passed to `upload.sh` | What Paxel Inspects | Best Used When |
| :--- | :--- | :--- | :--- |
| **`workspace`** *(Default)* | *(none)* | Current repo Git history + local agent transcripts | Benchmarking your build velocity on the active project |
| **`all`** | `--all` | All local repos across your machine + all agent transcripts | Generating a comprehensive founder/builder profile across projects |
| **`no-repo`** | `--no-repo` | Agent transcripts ONLY (does **not** mount or inspect Git repo history) | Working in confidential/regulated/client repos where repo history must stay isolated |

**Optional pass-through flags supported by `paxel_runner.py`:**
- `--since <duration>`: Filter sessions (e.g. `7d`, `30d`, `all`).
- `--commits <N>`: Limit Git commits analyzed (default: 1000).
- `--project <name>`: Restrict analysis to a specific project name.

### Phase 3: Dry-Run Verification & Execution

1. **Always preview the exact command first (`--dry-run`):**
   ```bash
   py scripts/paxel_runner.py --mode workspace --dry-run
   # (Or in PowerShell: .\paxel.ps1 -DryRun -Mode workspace)
   ```

2. **Launch Paxel (Interactive Device Auth):**
   Once the user confirms the mode and Docker is green, execute:
   ```bash
   py scripts/paxel_runner.py --mode <workspace|all|no-repo> --run
   ```

3. **Guide Device Sign-In:**
   - Watch stdout for the **YC / Startup School device sign-in URL and device code** and surface them immediately to the user.
   - Remind the user that local container analysis typically takes **10–20 minutes** and opens the full **YC Builder Profile** in their browser upon completion.

### Phase 4: Growth Edge Synthesis & History Logging

When the user shares their resulting **YC Builder Profile** (scores across Steering, Planning, Execution & Velocity, Engineering Rigor, Product Instinct, Archetype, and Growth Edge):
1. Record the snapshot in `.agents/paxel-history.md` (scaffolding from this skill's template if absent).
2. Translate the profile's **Growth Edge** and **"Crash Outs"** into 1–2 concrete tweaks to the user's `AGENTS.md` or workflow rules using `references/growth-edge-matrix.md`.

---

## 2. Strict Anti-Pattern Guardrails (Non-Negotiable)

1. **Never Launch Paxel While Docker Is Stopped:** Always run `--preflight` first; never blindly pipe `curl ... | bash` into a failing daemon.
2. **Never Auto-Expand Scope Beyond Active Workspace:** If `--mode workspace` finds 0 matching transcripts, halt immediately. Never silently switch to `--all` or upload transcripts from other client projects.
3. **Never Mount Regulated/Client Repos Without Asking:** If the current folder appears to be a confidential banking/enterprise workspace, default to recommending `--mode no-repo` and ask for confirmation.
4. **Never Claim Completion Before Device Auth & Container Exit:** Paxel requires interactive browser sign-in and takes 10–20 minutes; never report a finished Builder Profile without real terminal confirmation.
5. **Never Fabricate Uncalibrated Scores:** Do not hallucinate or simulate archetypes or 5-axis scores when no benchmark has actually finished.
6. **Never Hardcode Credentials or Tokens:** Paxel uses interactive device-code authentication; never store YC credentials in repo files.

---

## 3. Standard Agent Output Protocol

When invoked from any repo folder, respond cleanly with:
1. **Pre-Flight Status:** Docker engine state, Bash path, Antigravity transcript count, and workspace Git state.
2. **Recommended Mode & Dry-Run Command:** Exact mode (`workspace`, `all`, or `no-repo`) and previewed command.
3. **Launch & Device Auth Handoff:** Exact URL/device code once started, or exact action needed if Docker is stopped.
