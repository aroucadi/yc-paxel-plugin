#!/usr/bin/env python3
"""
YC Paxel Plugin Multi-Harness Installer
Links the plugin into Google Antigravity, Claude Code, and OpenAI Codex / Cursor.
"""

import os
import sys
import json
import shutil
import subprocess
from pathlib import Path

# Fix Windows console UTF-8 encoding
if sys.platform == "win32":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

PLUGIN_DIR = Path(__file__).resolve().parent.parent
SERVER_CJS = PLUGIN_DIR / "mcp" / "server.cjs"
HOME = Path.home()

def link_directory(src: Path, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() or dest.is_symlink():
        if dest.is_symlink():
            dest.unlink()
        elif dest.is_dir():
            try:
                dest.rmdir()
            except OSError:
                shutil.rmtree(dest)
        else:
            dest.unlink()

    if os.name == 'nt':
        # On Windows, copy as real directory because Go's language server skips reparse points/junctions
        try:
            shutil.copytree(src, dest, ignore=shutil.ignore_patterns('.git', 'node_modules', '__pycache__', '*.pyc'))
            return True
        except Exception as e:
            print(f"Error copying to {dest}: {e}")
            return False
    else:
        try:
            dest.symlink_to(src, target_is_directory=True)
            return True
        except Exception as e:
            print(f"Error linking {dest}: {e}")
            return False

def install_antigravity():
    dest = HOME / ".gemini" / "config" / "plugins" / "yc-paxel"
    print(f"[*] Installing for Google Antigravity -> {dest}")
    ok = link_directory(PLUGIN_DIR, dest)
    if ok:
        print("  [+] Google Antigravity plugin registered successfully!")
    else:
        print("  [-] Failed to link Antigravity plugin.")
    return ok

def install_claude():
    dest = HOME / ".claude" / "plugins" / "yc-paxel"
    print(f"[*] Installing for Claude Code -> {dest}")
    ok = link_directory(PLUGIN_DIR, dest)
    
    # Also register in Claude Desktop config if it exists
    cfg_path = HOME / ".claude" / "claude_desktop_config.json"
    if cfg_path.parent.exists():
        cfg = {}
        if cfg_path.exists():
            try:
                cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            except Exception:
                cfg = {}
        servers = cfg.setdefault("mcpServers", {})
        servers["yc-paxel"] = {
            "command": "node",
            "args": [str(SERVER_CJS).replace("\\", "/")]
        }
        cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        print(f"  [+] Added yc-paxel to {cfg_path}")
    if ok:
        print("  [+] Claude Code plugin registered successfully!")
    return ok

def install_cursor_codex():
    cursor_mcp = HOME / ".cursor" / "mcp.json"
    if cursor_mcp.parent.exists():
        print(f"[*] Registering for Cursor / Codex -> {cursor_mcp}")
        cfg = {}
        if cursor_mcp.exists():
            try:
                cfg = json.loads(cursor_mcp.read_text(encoding="utf-8"))
            except Exception:
                cfg = {}
        servers = cfg.setdefault("mcpServers", {})
        servers["yc-paxel"] = {
            "command": "node",
            "args": [str(SERVER_CJS).replace("\\", "/")]
        }
        cursor_mcp.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        print("  [+] Registered in Cursor/Codex MCP config!")
    else:
        print("  [-] Cursor directory not found, skipping Cursor config.")

def main():
    print("=" * 60)
    print("YC PAXEL PLUGIN MULTI-HARNESS INSTALLER")
    print("=" * 60)
    print(f"Plugin Source: {PLUGIN_DIR}")
    print()

    install_antigravity()
    install_claude()
    install_cursor_codex()

    print()
    print("=" * 60)
    print("INSTALLATION COMPLETE")
    print("=" * 60)
    print("Next steps:")
    print("1. In Antigravity: Reload or check the Customizations page.")
    print("2. In Claude Code: Run `claude mcp list`.")
    print("3. In Cursor/Codex: Open the MCP Server panel.")

if __name__ == "__main__":
    main()
