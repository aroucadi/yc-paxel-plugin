<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg">
  <img alt="YC Paxel Plugin Logo" src="assets/logo-dark.svg" width="480">
</picture>

# YC Paxel IDE Plugin

**In-IDE builder telemetry and autonomous 'YC Patch' auto-remediation for Google Antigravity, Claude Code, and OpenAI Codex / Cursor.**

[![CI](https://github.com/aroucadi/yc-paxel-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/aroucadi/yc-paxel-plugin/actions)
[![Release](https://img.shields.io/badge/release-v1.0.0-FF6600.svg)](https://github.com/aroucadi/yc-paxel-plugin/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![MCP Spec](https://img.shields.io/badge/MCP-2024--11--05-brightgreen.svg)](https://modelcontextprotocol.io)

[Quickstart](#-quickstart) · [Features](#-features) · [Architecture](#-architecture) · [MCP Tools](#-mcp-tools-reference) · [Contributing](CONTRIBUTING.md)

</div>

> [!NOTE]
> **Core Engine & Skill:** Powered by the companion open-source [**`yc-paxel`**](https://github.com/aroucadi/yc-paxel) Open Agent Skill.

---

<div align="center">
  <img src="assets/demo.gif" alt="YC Paxel IDE Plugin Terminal Demo" width="860">
</div>

---

## ⚡ 60-Second Installation

Clone and install the plugin across all developer harnesses on your workstation:

```bash
# Clone and register across Antigravity, Claude Code, and Codex
git clone https://github.com/aroucadi/yc-paxel-plugin.git
cd yc-paxel-plugin
py scripts/install.py        # Windows
python3 scripts/install.py   # macOS / Linux
```

### 30-Second Verification Example

Verify that the local MCP server is operating and responding to JSON-RPC 2.0 requests:

```bash
node tests/test_mcp_server.cjs
```

Immediate verified output:

```text
Testing YC Paxel MCP Server at: mcp/server.cjs
YC Paxel MCP Server initialized and listening on stdio.
Received 4 responses from MCP server.
✓ initialize OK
✓ tools/list OK: [ 'paxel_studio', 'paxel_preflight', 'paxel_run', 'paxel_get_dossier', 'paxel_apply_patch' ]
✓ resources/list OK: ui://paxel/app.html
✓ tools/call (paxel_preflight) OK: Docker running = true

ALL MCP SERVER TESTS PASSED DETERMINISTICALLY! (100% SUCCESS)
```

---

## 🎯 Trigger-to-Output Matrix

| User Intent / Trigger | Activated Tool | Generated Artifact / Result |
| :--- | :--- | :--- |
| `"Open YC Paxel Studio"` | `paxel_studio` | Renders the interactive Telemetry Studio & Diff Cockpit in the **IDE Side Pane** (`aux_pane`). |
| `"Check Paxel environment"` | `paxel_preflight` | Returns Docker status, token custody (`~/.paxel/token`), and transcripts tally. |
| `"Run Paxel on this workspace"` | `paxel_run` | Runs ephemeral Docker container and synthesizes 5-axis profile + YC Patch diff. |
| `"What is my builder profile?"` | `paxel_get_dossier` | Returns active Archetype (*The Velocity Machine*), scores, and top Growth Edges. |
| `"Apply YC Patch"` | `paxel_apply_patch` | Injects the synthesized guardrail diff atomically into `AGENTS.md`. |

---

## 🏛️ Architecture

```mermaid
flowchart TD
    A["Agent Transcripts & Git History\n(Antigravity / Claude / Codex)"] --> B["Docker Container Crucible\n(ghcr.io/yc-software/paxel-client)"]
    B --> C["Local Entropy Secret Redaction\n(Zero-Leak AST Filter)"]
    C --> D["Paxel 5-Axis Engine\n(Steering, Planning, Velocity, Rigor, Instinct)"]
    D --> E["YC Paxel IDE Side Pane\n(MCP App Studio: ui://paxel/app.html)"]
    E --> F["The 'YC Patch' Diff Studio\n(Unified & Split Diff View)"]
    F -->|One-Click Apply| G["AGENTS.md / CLAUDE.md\n(Deterministic Steering Rules)"]
```

---

## 🛠️ MCP Tools Reference

| Tool Name | Parameters | Description |
| :--- | :--- | :--- |
| `paxel_studio` | `{}` | Launches the interactive MCP App (`ui://paxel/app.html`) in the IDE aux_pane side pane. |
| `paxel_preflight` | `{}` | Validates Docker daemon, token custody (`~/.paxel/token`), and transcript paths. |
| `paxel_run` | `mode` (`workspace` \| `all` \| `no-repo`), `dry_run` (`bool`) | Executes container analysis and synthesizes 5-axis profile and YC Patch hunk. |
| `paxel_get_dossier` | `{}` | Returns 5-axis profile (*Steering*, *Planning*, *Velocity*, *Rigor*, *Instinct*). |
| `paxel_apply_patch` | `rule` (`string`), `target_file` (`AGENTS.md` \| `CLAUDE.md`) | Injects guardrail rule atomically into target file. |

<details>
<summary><b>View Manual Configuration per Harness</b></summary>

### Google Antigravity
Linked automatically via directory junction to `~/.gemini/config/plugins/yc-paxel`:
- Uses manifest `plugin.json` and server `mcp/server.cjs`.

### Claude Code
Add to `~/.claude/claude_desktop_config.json`:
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

### Cursor & Codex CLI
Add to `~/.cursor/mcp.json`:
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
</details>

---

## 🎨 Design System

The user interface (`ui/app.html`) was designed with **Google Stitch MCP** under the **`/anti-generic-ux`** design specification:

| Token | Hex Value | Purpose |
| :--- | :--- | :--- |
| **Void Canvas** | `#0B0D13` / `#111319` | High-contrast deep cockpit background |
| **Structural Borders** | `#1E2433` | 1px clean architectural boundaries |
| **Accent Orange** | `#FF6600` | Y Combinator brand highlight & primary action |
| **Terminal Green** | `#4EDEA3` | Verified passing tests, running daemon status |
| **Telemetry Amber** | `#FFB95F` | Growth Edge alert indicator |
| **Code Typography** | `JetBrains Mono` | Telemetry figures, session hashes, diff lines |

---

## 🤝 Contributing

We welcome community contributions. Please review [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request:
1. Fork the repository and create your branch (`git checkout -b feature/my-feature`).
2. Run the deterministic test suite (`node tests/test_mcp_server.cjs`).
3. Commit changes with Conventional Commits and submit a pull request.

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
