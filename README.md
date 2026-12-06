# YC Paxel IDE Plugin (`yc-paxel`)

> **The Sovereign Agent Studio & Autonomous 'YC Patch' Auto-Remediation System**  
> Officially engineered for **Google Antigravity**, **Claude Code**, and **OpenAI Codex / Cursor**.

---

## ⚡ Overview

The **YC Paxel Plugin** brings Y Combinator's builder telemetry (`paxel.ycombinator.com`) directly into your coding IDE. 

Instead of dumping external web links, the plugin runs containerized analytics across your git history and AI agent transcripts, extracts friction events (*Crash Outs*, *Planning Deficit*, *Scope Creep*), and automatically drafts an executable **"YC Patch"** for `AGENTS.md` (or `CLAUDE.md` / `GEMINI.md`).

```
┌──────────────────────────────────────────────────────────────────────────────────────────────┐
│  █ YC PAXEL // IDE SIDE PANE STUDIO        [Antigravity] [Claude Code] [Codex]    ● DOCKER: OK │
├──────────────────────────────────────────────────────────────────────────────────────────────┤
│  SCOPE & PRIVACY: [● Active Workspace]  [○ Founder Pulse: All]  [○ Zero-Repo: Transcripts]   │
├───────────────────────────────────────────────┬──────────────────────────────────────────────┤
│  YC BUILDER DOSSIER                           │  THE 'YC PATCH' AUTO-REMEDIATION DIFF STUDIO │
│                                               │                                              │
│         STEERING (88)                         │  GROWTH EDGE: 4 Crash Outs over schema edits │
│             / \                               │  EVIDENCE: #S-118 (Rollback), #S-104 (Abort) │
│    INSTINCT     PLANNING (42)                 ├──────────────────────────────────────────────┤
│       (81)       /                            │  AGENTS.md (Diff)             [Unified][Split]│
│         \       /                             │  12   ## Agent Execution Boundaries          │
│      RIGOR ── VELOCITY (94)                   │  13   - Never run destructive db reset       │
│       (78)                                    │ +14 + ### Hard File Boundary: src/components/│
│                                               │  15   - Always verify types before exit      │
├───────────────────────────────────────────────┴──────────────────────────────────────────────┤
│  STATUS: READY TO APPLY // 1 HUNK (+1/-0)           [ ⚡ Apply YC Patch to AGENTS.md ]        │
└──────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Install (All Harnesses)

Run the cross-harness installer to register the plugin into Google Antigravity, Claude Code, and Cursor/Codex in one command:

```bash
# Windows
py scripts/install.py

# macOS / Linux
python3 scripts/install.py
```

### Manual Installation per Harness

#### 1. Google Antigravity
The plugin automatically mounts via directory junction at `~/.gemini/config/plugins/yc-paxel`:
- The MCP server launches via `node mcp/server.cjs`.
- The UI opens natively in the **IDE Side Pane** via the `paxel_studio` tool (`aux_pane` entrypoint).

#### 2. Claude Code
Add the MCP server to your Claude configuration (`~/.claude/claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "yc-paxel": {
      "command": "node",
      "args": ["<path-to-yc-paxel-plugin>/mcp/server.cjs"]
    }
  }
}
```

#### 3. Cursor & OpenAI Codex
Add to `~/.cursor/mcp.json` or your project `.cursor/mcp.json`:
```json
{
  "mcpServers": {
    "yc-paxel": {
      "command": "node",
      "args": ["<path-to-yc-paxel-plugin>/mcp/server.cjs"]
    }
  }
}
```

---

## 🛠️ MCP Tools Reference

| Tool Name | Title | Description |
| :--- | :--- | :--- |
| **`paxel_studio`** | Open YC Paxel Studio | Launches the interactive telemetry studio and YC Patch auto-remediation diff viewer in the IDE side pane. |
| **`paxel_preflight`** | Run Paxel Pre-flight Check | Deterministic hardware check: Docker daemon health, authentication token custody (`~/.paxel/token`), and transcripts counter. |
| **`paxel_run`** | Execute Paxel Analysis | Runs containerized analysis on the active workspace or across all repositories (`workspace`, `all`, `no-repo`). |
| **`paxel_get_dossier`** | Get YC Builder Dossier | Retrieves the 5-axis profile (*Steering, Planning, Velocity, Rigor, Instinct*) and active Growth Edges. |
| **`paxel_apply_patch`** | Apply YC Patch | Atomically injects the auto-remediated guardrail diff into `AGENTS.md`. |

---

## 🎨 Anti-Generic Design Standard

The UI (`ui/app.html`) was designed with **Google Stitch MCP** and adheres to the **`/anti-generic-ux`** manifesto:
- **Void Canvas:** Deep carbon black `#0B0D13` / `#111319`.
- **Structural Borders:** Slate `#1E2433`.
- **Accent:** YC International Orange `#FF6600`.
- **Signals:** Terminal Electric Green `#4EDEA3` for passing states; Telemetry Amber `#FFB95F` for growth warnings.
- **Monospace Typography:** `JetBrains Mono` for all git commits, session IDs, diff line numbers, and telemetry metrics.

---

## 🧪 Testing

Deterministic test suite verified with zero external dependencies:

```bash
node tests/test_mcp_server.cjs
```

Output:
```text
✓ initialize OK
✓ tools/list OK: [ 'paxel_studio', 'paxel_preflight', 'paxel_run', 'paxel_get_dossier', 'paxel_apply_patch' ]
✓ resources/list OK: ui://paxel/app.html
✓ tools/call (paxel_preflight) OK: Docker running = true
ALL MCP SERVER TESTS PASSED DETERMINISTICALLY! (100% SUCCESS)
```

---

## 📄 License

MIT © [Abdelghani Roukadi](https://github.com/aroucadi)
