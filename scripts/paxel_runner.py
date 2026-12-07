#!/usr/bin/env python3
"""
paxel_runner.py — Zero-Dependency Pre-Flight Checker & Safe Launcher for YC Paxel.

Part of the `yc-paxel` Open Agent Skills bundle for Google Antigravity.
Uses ONLY Python 3 standard library (argparse, json, os, pathlib, platform,
shutil, subprocess, sys).

Capabilities:
  1. --preflight : Checks Docker Desktop engine status, locates Git Bash / POSIX bash,
                   checks SQLite3, counts Antigravity transcripts, and inspects workspace Git state.
  2. --dry-run   : Prints the exact shell command that will be executed for the chosen mode.
  3. --run       : Executes pre-flight checks first; if Docker & Bash are ready, launches
                   YC Paxel (https://paxel.ycombinator.com/upload.sh) interactively.
  4. --start-docker : On Windows, attempts to launch Docker Desktop if currently stopped.

Exit Codes:
  0 — Pre-flight passed, dry-run succeeded, or Paxel run exited 0
  1 — Pre-flight failed (Docker stopped, Bash missing, or Paxel exited non-zero)
  2 — Invalid CLI arguments or target path error
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

PAXEL_UPLOAD_URL = "https://paxel.ycombinator.com/upload.sh"

WINDOWS_BASH_CANDIDATES = [
    r"D:\Program Files\Git\bin\bash.exe",
    r"C:\Program Files\Git\bin\bash.exe",
    r"C:\Program Files (x86)\Git\bin\bash.exe",
    r"D:\Program Files\Git\usr\bin\bash.exe",
    r"C:\Program Files\Git\usr\bin\bash.exe",
]

WINDOWS_DOCKER_DESKTOP_PATHS = [
    r"C:\Program Files\Docker\Docker\Docker Desktop.exe",
    r"D:\Program Files\Docker\Docker\Docker Desktop.exe",
]


def find_bash(override_path: str = "") -> Optional[str]:
    """Locate a usable Bash binary on Windows (Git Bash) or POSIX."""
    if override_path:
        p = Path(override_path)
        return str(p) if p.is_file() else None

    if platform.system().lower() == "windows":
        for cand in WINDOWS_BASH_CANDIDATES:
            if Path(cand).is_file():
                return cand
        which_bash = shutil.which("bash")
        if which_bash and "system32" not in which_bash.lower():
            return which_bash
        return which_bash

    return shutil.which("bash")


def check_docker() -> Dict[str, Any]:
    """Verify docker CLI exists, Docker Engine daemon is actively running, and container memory is healthy."""
    docker_bin = shutil.which("docker")
    if not docker_bin:
        return {
            "installed": False,
            "running": False,
            "path": "",
            "version": "",
            "memory_bytes": 0,
            "memory_gb": 0.0,
            "memory_healthy": False,
            "detail": "docker CLI not found on PATH.",
        }
    try:
        proc = subprocess.run(
            [docker_bin, "info", "--format", "{{.ServerVersion}}|{{.MemTotal}}"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout:
            raw = proc.stdout.strip().splitlines()
            line = raw[0] if raw else ""
            parts = line.split("|")
            ver = parts[0].strip() if parts else ""
            mem_bytes = int(parts[1].strip()) if len(parts) > 1 and parts[1].strip().isdigit() else 0
            mem_gb = round(mem_bytes / (1024**3), 1)
            mem_healthy = mem_bytes >= 2.5 * 1024 * 1024 * 1024
            return {
                "installed": True,
                "running": True,
                "path": docker_bin,
                "version": ver,
                "memory_bytes": mem_bytes,
                "memory_gb": mem_gb,
                "memory_healthy": mem_healthy,
                "detail": f"Docker Engine {ver} running ({mem_gb}GB memory).",
            }
        err = (proc.stderr or proc.stdout or "").strip().splitlines()
        first_err = err[0][:140] if err else f"docker info exited {proc.returncode}"
        return {
            "installed": True,
            "running": False,
            "path": docker_bin,
            "version": "",
            "memory_bytes": 0,
            "memory_gb": 0.0,
            "memory_healthy": False,
            "detail": f"Docker installed but engine not running ({first_err}).",
        }
    except (subprocess.TimeoutExpired, OSError) as exc:
        return {
            "installed": True,
            "running": False,
            "path": docker_bin,
            "version": "",
            "memory_bytes": 0,
            "memory_gb": 0.0,
            "memory_healthy": False,
            "detail": str(exc),
        }


def get_sqlite3_install_hint() -> str:
    """Provide OS-tailored package installation advice for sqlite3."""
    sys_name = platform.system().lower()
    if sys_name == "darwin":
        return "Install via 'brew install sqlite' or verify macOS /usr/bin/sqlite3."
    elif sys_name == "linux":
        return "Install via 'sudo apt-get install sqlite3' (Debian/Ubuntu) or 'sudo dnf install sqlite' (Fedora/RHEL)."
    return "Install via 'winget install sqlite.sqlite' or 'choco install sqlite' for captured Git remotes."


def check_sqlite3() -> Dict[str, Any]:
    """Check if sqlite3 is installed (used by Paxel for captured git remote attribution)."""
    sqlite_bin = shutil.which("sqlite3")
    if sqlite_bin:
        try:
            proc = subprocess.run([sqlite_bin, "--version"], capture_output=True, text=True, timeout=5, check=False)
            ver = proc.stdout.strip().splitlines()[0] if proc.stdout else "unknown"
            return {"installed": True, "path": sqlite_bin, "version": ver}
        except Exception:
            return {"installed": True, "path": sqlite_bin, "version": "unknown"}
    return {
        "installed": False,
        "path": "",
        "version": "",
        "note": f"Optional: Paxel falls back to transcript-based repo matching. {get_sqlite3_install_hint()}",
    }


def check_paxel_token() -> Dict[str, Any]:
    """Check if ~/.paxel/token exists and holds a valid token string."""
    token_file = Path.home() / ".paxel" / "token"
    if token_file.is_file():
        try:
            val = token_file.read_text(encoding="utf-8").strip()
            if val:
                masked = val[:6] + "..." + val[-4:] if len(val) > 10 else "***"
                return {"exists": True, "path": str(token_file), "masked": masked}
        except Exception:
            pass
    return {"exists": False, "path": str(token_file), "masked": ""}


def save_paxel_token(token: str) -> bool:
    """Save upload token to ~/.paxel/token with safe permissions."""
    try:
        token_file = Path.home() / ".paxel" / "token"
        token_file.parent.mkdir(parents=True, exist_ok=True)
        token_file.write_text(token.strip(), encoding="utf-8")
        if platform.system().lower() != "windows":
            try:
                os.chmod(token_file, 0o600)
            except Exception:
                pass
        return True
    except Exception:
        return False


def try_start_docker() -> bool:
    """Attempt to start Docker Engine across Windows, macOS, or Linux."""
    sys_name = platform.system().lower()
    if sys_name == "windows":
        for exe in WINDOWS_DOCKER_DESKTOP_PATHS:
            if Path(exe).is_file():
                try:
                    subprocess.Popen([exe], close_fds=True)
                    return True
                except Exception:
                    pass
    elif sys_name == "darwin":
        if Path("/Applications/Docker.app").is_dir():
            try:
                subprocess.Popen(["open", "-a", "Docker"], close_fds=True)
                return True
            except Exception:
                pass
    elif sys_name == "linux":
        for cmd in [
            ["systemctl", "--user", "start", "docker"],
            ["sudo", "systemctl", "start", "docker"],
            ["service", "docker", "start"],
        ]:
            try:
                subprocess.Popen(cmd, close_fds=True)
                return True
            except Exception:
                pass
    return False


try_start_docker_desktop = try_start_docker


def scan_antigravity_transcripts() -> Dict[str, Any]:
    """Count Antigravity transcript.jsonl files under ~/.gemini/antigravity/brain/."""
    brain_dir = Path.home() / ".gemini" / "antigravity" / "brain"
    if not brain_dir.is_dir():
        return {"brain_dir": str(brain_dir), "exists": False, "transcript_count": 0}
    transcripts = list(brain_dir.glob("*/.system_generated/logs/transcript.jsonl"))
    if not transcripts:
        # Fallback to direct logs or transcript pattern
        transcripts = list(brain_dir.glob("*/logs/transcript.jsonl"))
    return {
        "brain_dir": str(brain_dir),
        "exists": True,
        "transcript_count": len(transcripts),
    }


def scan_agent_transcripts() -> Dict[str, Any]:
    """Scan transcripts across Antigravity, Claude Code, Gemini CLI, Codex, and Cursor."""
    home = Path.home()
    results: Dict[str, Any] = {
        "antigravity": 0,
        "claude_code": 0,
        "gemini_cli": 0,
        "codex": 0,
        "cursor": 0,
        "total": 0,
        "details": [],
    }

    # 1. Antigravity
    ag_data = scan_antigravity_transcripts()
    ag_count = ag_data["transcript_count"]
    results["antigravity"] = ag_count
    if ag_count > 0:
        results["details"].append(f"Antigravity ({ag_count})")

    # 2. Claude Code
    claude_dir = home / ".claude"
    claude_count = 0
    if claude_dir.is_dir():
        proj_dir = claude_dir / "projects"
        if proj_dir.is_dir():
            claude_count += len(list(proj_dir.glob("*/*.jsonl"))) + len(list(proj_dir.glob("*.jsonl")))
        hist_file = claude_dir / "history.jsonl"
        if hist_file.is_file():
            claude_count += 1
    results["claude_code"] = claude_count
    if claude_count > 0:
        results["details"].append(f"Claude Code ({claude_count})")

    # 3. Gemini CLI
    gemini_history = home / ".gemini"
    gemini_count = 0
    if gemini_history.is_dir():
        hist_files = list(gemini_history.glob("history*")) + list(gemini_history.glob("sessions/*"))
        gemini_count = len(hist_files)
    results["gemini_cli"] = gemini_count
    if gemini_count > 0:
        results["details"].append(f"Gemini CLI ({gemini_count})")

    # 4. Codex
    codex_dir = home / ".codex"
    codex_count = 0
    if codex_dir.is_dir():
        codex_count = len(list(codex_dir.glob("sessions/*"))) + len(list(codex_dir.glob("history*")))
    results["codex"] = codex_count
    if codex_count > 0:
        results["details"].append(f"Codex ({codex_count})")

    # 5. Cursor (cross-platform: Windows APPDATA, macOS Application Support, Linux .config)
    cursor_count = 0
    cursor_candidates = [
        home / ".cursor" / "projects",
        home / ".config" / "Cursor" / "User" / "workspaceStorage",
        home / "Library" / "Application Support" / "Cursor" / "User" / "workspaceStorage",
    ]
    appdata = os.environ.get("APPDATA")
    if appdata:
        cursor_candidates.append(Path(appdata) / "Cursor" / "User" / "workspaceStorage")

    for c_dir in cursor_candidates:
        if c_dir.is_dir():
            try:
                cursor_count += len(list(c_dir.iterdir()))
            except Exception:
                pass
    results["cursor"] = cursor_count
    if cursor_count > 0:
        results["details"].append(f"Cursor ({cursor_count})")

    results["total"] = sum([ag_count, claude_count, gemini_count, codex_count, cursor_count])
    return results


def check_workspace_session_matches(workspace: Path) -> int:
    """Check how many discovered transcripts reference the current workspace."""
    ws_norm = str(workspace).replace("\\", "/").lower()
    matches = 0
    home = Path.home()
    roots = [
        home / ".gemini" / "antigravity" / "brain",
        home / ".claude" / "projects",
        home / ".codex" / "sessions",
    ]
    for root in roots:
        if not root.is_dir():
            continue
        for p in root.glob("**/*.jsonl"):
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    for _ in range(25):
                        line = f.readline()
                        if not line:
                            break
                        if ws_norm in line.replace("\\", "/").lower():
                            matches += 1
                            break
            except Exception:
                continue
    return matches


def try_fix_wsl_memory(target_gb: int = 4) -> bool:
    """Update ~/.wslconfig on Windows to allocate target_gb RAM and swap to prevent container OOM."""
    if platform.system().lower() != "windows":
        return False
    wsl_conf = Path.home() / ".wslconfig"
    content = f"[wsl2]\nmemory={target_gb}GB\nswap={target_gb}GB\n"
    try:
        wsl_conf.write_text(content, encoding="utf-8")
        return True
    except Exception:
        return False


def inspect_workspace(workspace: Path) -> Dict[str, Any]:
    """Inspect current workspace Git status, matching transcripts, and presence of .env files."""
    is_git = (workspace / ".git").exists()
    env_files = sorted(
        p.name for p in workspace.iterdir()
        if p.is_file() and (p.name == ".env" or p.name.startswith(".env."))
    )
    matching_sessions = check_workspace_session_matches(workspace)
    return {
        "path": str(workspace),
        "is_git_repo": is_git,
        "env_files_detected": env_files[:10],
        "matching_sessions": matching_sessions,
    }


def build_paxel_bash_command(
    mode: str,
    since: str = "",
    commits: int = 0,
    project: str = "",
    no_skill: bool = False,
    clean: bool = False,
    verbose: bool = False,
) -> str:
    """Build the exact Paxel upload.sh bash pipeline with flags."""
    if mode not in ("workspace", "all", "no-repo"):
        raise ValueError(f"Invalid mode '{mode}'. Must be 'workspace', 'all', or 'no-repo'.")

    flags: List[str] = []
    if mode == "all":
        flags.append("--all")
    elif mode == "no-repo":
        flags.append("--no-repo")
    elif mode == "workspace":
        # Strict isolation invariant: NEVER append --all or --no-repo in workspace mode
        pass

    if since:
        flags.append(f"--since {since}")
    if commits > 0:
        flags.append(f"--commits {commits}")
    if project:
        flags.append(f"--project {project}")
    if no_skill:
        flags.append("--no-skill")
    if clean:
        flags.append("--clean")
    if verbose:
        flags.append("--verbose")

    # Hard security invariant check
    if mode == "workspace":
        if "--all" in flags or "--no-repo" in flags:
            raise RuntimeError("CRITICAL PRIVACY VIOLATION: --all or --no-repo generated in workspace mode")

    if flags:
        flag_str = " " + " ".join(flags)
        return f"curl -fsSL {PAXEL_UPLOAD_URL} | bash -s --{flag_str}"
    return f"curl -fsSL {PAXEL_UPLOAD_URL} | bash"


def run_preflight(workspace: Path, bash_override: str = "", mode: str = "workspace") -> Dict[str, Any]:
    docker_status = check_docker()
    bash_path = find_bash(bash_override)
    sqlite_status = check_sqlite3()
    transcripts = scan_antigravity_transcripts()
    all_transcripts = scan_agent_transcripts()
    token_status = check_paxel_token()
    ws_info = inspect_workspace(workspace)

    blockers: List[str] = []
    warnings: List[str] = []

    if not docker_status["running"]:
        blockers.append(
            "Docker Desktop is not running. Start Docker Desktop, wait for 'Engine running' (green), then retry."
        )
    if not bash_path:
        blockers.append(
            "Bash runtime not found. Install Git Bash or pass --bash-path 'D:\\Program Files\\Git\\bin\\bash.exe'."
        )
    if all_transcripts["total"] == 0:
        warnings.append(
            f"Zero agent session transcripts found across Antigravity, Claude Code, Gemini, or Codex."
        )
    if docker_status["running"] and not docker_status.get("memory_healthy", True):
        mem_gb = docker_status.get("memory_gb", 0.0)
        warnings.append(
            f"Container memory headroom is low ({mem_gb}GB; recommended >= 2.5GB). "
            "To prevent container OOM aborts (exit code 125), run with --fix-memory on Windows to set 4GB RAM + 4GB swap."
        )
    if mode == "workspace" and ws_info.get("matching_sessions", 0) == 0:
        blockers.append(
            f"FAIL-CLOSED SCOPE ISOLATION: Current workspace '{workspace.name}' has 0 matching agent transcripts "
            f"(of {all_transcripts['total']} total discovered on this machine). "
            "Execution halted to prevent data leakage from other projects. "
            "Paxel will NEVER automatically expand scope to --all. "
            "To intentionally benchmark all repositories across this machine, you must explicitly pass '--mode all'."
        )
    elif ws_info.get("matching_sessions", 0) == 0 and all_transcripts["total"] > 0:
        warnings.append(
            f"Current directory '{workspace.name}' has 0 matching agent transcripts (of {all_transcripts['total']} total discovered). "
            f"Running with explicit scope '--mode {mode}'."
        )
    if not sqlite_status["installed"]:
        warnings.append(sqlite_status.get("note", "sqlite3 not installed."))
    if not ws_info["is_git_repo"]:
        warnings.append(
            "Current workspace is not a Git repository; consider --mode no-repo or --mode all."
        )
    if ws_info["env_files_detected"]:
        warnings.append(
            f"Local .env file(s) present ({', '.join(ws_info['env_files_detected'])}). "
            "Paxel redacts locally, or use --mode no-repo for strict isolation."
        )

    return {
        "ready": len(blockers) == 0,
        "workspace": ws_info,
        "docker": docker_status,
        "bash_path": bash_path or "",
        "sqlite3": sqlite_status,
        "token": token_status,
        "antigravity_transcripts": transcripts,
        "agent_transcripts": all_transcripts,
        "blockers": blockers,
        "warnings": warnings,
    }


def render_table(report: Dict[str, Any], mode: str, bash_cmd: str) -> str:
    ts_summary = (
        f"{report['agent_transcripts']['total']} sessions across harnesses "
        f"({', '.join(report['agent_transcripts']['details']) if report['agent_transcripts']['details'] else 'None'})"
        if "agent_transcripts" in report
        else f"{report['antigravity_transcripts']['transcript_count']} found"
    )
    lines: List[str] = [
        "=" * 96,
        f"YC PAXEL PRE-FLIGHT & LAUNCHER — {'READY' if report['ready'] else 'BLOCKED'}",
        "=" * 96,
        f"Workspace   : {report['workspace']['path']} (Git repo: {'Yes' if report['workspace']['is_git_repo'] else 'No'})",
        f"Docker      : {'RUNNING' if report['docker']['running'] else 'STOPPED'} ({report['docker']['detail']})",
        f"Memory      : {'HEALTHY (' + str(report['docker'].get('memory_gb', 0)) + 'GB allocated)' if report['docker'].get('memory_healthy') else 'LOW (' + str(report['docker'].get('memory_gb', 0)) + 'GB; >=2.5GB recommended - run --fix-memory)'}",
        f"Bash        : {report['bash_path'] or 'NOT FOUND'}",
        f"SQLite3     : {'Available (' + report['sqlite3']['version'] + ')' if report['sqlite3']['installed'] else 'Not installed (fallback enabled)'}",
        f"Token       : {'SAVED (' + report['token']['masked'] + ') — headless run enabled' if report['token']['exists'] else 'NOT SAVED (browser device sign-in on first run)'}",
        f"Transcripts : {ts_summary}",
        f"Mode        : {mode}",
        f"Command     : {bash_cmd}",
        "-" * 96,
    ]
    if report["blockers"]:
        lines.append("BLOCKERS (MUST RESOLVE BEFORE --run):")
        for idx, b in enumerate(report["blockers"], start=1):
            lines.append(f"  [{idx}] {b}")
    if report["warnings"]:
        lines.append("WARNINGS & ADVISORIES:")
        for w in report["warnings"]:
            lines.append(f"  ! {w}")
    if not report["blockers"]:
        lines.append("PASS: Environment is ready. Run with --run to launch Paxel and complete device sign-in.")
    lines.append("=" * 96)
    return "\n".join(lines)


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="paxel_runner.py",
        description="Pre-flight checker and safe cross-platform launcher for YC Paxel from any repo folder.",
    )
    parser.add_argument("--workspace", default=".", help="Target repository directory (default: current directory).")
    parser.add_argument(
        "--mode",
        choices=["workspace", "all", "no-repo"],
        default="workspace",
        help="Paxel scope mode: workspace (default), all (--all), or no-repo (--no-repo).",
    )
    parser.add_argument("--since", default="", help="Filter sessions by duration (e.g. 7d, 30d, all).")
    parser.add_argument("--commits", type=int, default=0, help="Maximum number of commits to analyze (default: 1000).")
    parser.add_argument("--project", default="", help="Filter sessions by specific project name.")
    parser.add_argument("--no-skill", action="store_true", help="Skip remote-setup skill checks.")
    parser.add_argument("--clean", action="store_true", help="Clear local container caches before running.")
    parser.add_argument("--verbose", action="store_true", help="Verbose session output.")
    parser.add_argument("--token", default="", help="Save YC Paxel upload token to ~/.paxel/token for automated/headless runs.")
    parser.add_argument("--bash-path", default="", help="Optional explicit path to bash / Git Bash executable.")
    parser.add_argument("--start-docker", action="store_true", help="Attempt to start Docker Desktop on Windows if stopped.")
    parser.add_argument("--fix-memory", action="store_true", help="Automatically set ~/.wslconfig to 4GB RAM + 4GB swap on Windows to prevent Docker OOM.")
    parser.add_argument("--preflight", action="store_true", help="Run environment pre-flight checks only.")
    parser.add_argument("--dry-run", action="store_true", help="Print the exact launch command without executing.")
    parser.add_argument("--run", action="store_true", help="Run pre-flight checks and launch YC Paxel interactively.")
    parser.add_argument("--format", choices=["table", "json"], default="table", help="Output format (default: table).")
    return parser.parse_args(argv)


def prepare_optimized_upload_script() -> Optional[Path]:
    """Download and optimize upload.sh with in-memory functions to prevent MSYS2 fork exhaustion on Windows."""
    try:
        import urllib.request
        cache_dir = Path.home() / ".paxel" / "cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        script_path = cache_dir / "upload.sh"

        req = urllib.request.Request(
            PAXEL_UPLOAD_URL,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) PaxelRunner/1.0"}
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            content = resp.read().decode("utf-8", errors="replace")

        # Inject in-memory basename() to eliminate subprocess fork storm across Antigravity sessions
        preamble = (
            "#!/usr/bin/env bash\n"
            "# --- Paxel Windows Fork Optimization Preamble ---\n"
            "basename() {\n"
            '  local p="${1%/}"\n'
            '  p="${p##*/}"\n'
            '  printf "%s\\n" "$p"\n'
            "}\n"
            "# ------------------------------------------------\n\n"
        )
        # Direct variable expansion for Antigravity directory extraction (0 forks)
        if 'uuid=$(basename "$brain_dir")' in content:
            content = content.replace(
                'uuid=$(basename "$brain_dir")',
                'uuid="${brain_dir%/}"; uuid="${uuid##*/}"'
            )

        script_path.write_text(preamble + content, encoding="utf-8")
        return script_path
    except Exception as e:
        return None


def stream_paxel_execution(bash_bin: str, bash_cmd: str, workspace: Path, flags_only: str = "") -> int:
    """Execute Paxel in bash, stream stdout in real-time, detect YC device code, and auto-open browser."""
    print(f"Launching YC Paxel in {workspace} via {bash_bin} ...\n")
    auth_opened = False
    auth_regex = re.compile(r"https://paxel\.ycombinator\.com/auth/cli\?code=([A-Z0-9]+)")

    # On Windows, use optimized local upload.sh if available to avoid MSYS2 fork exhaustion
    run_cmd = bash_cmd
    if platform.system() == "Windows":
        opt_script = prepare_optimized_upload_script()
        if opt_script and opt_script.is_file():
            posix_path = str(opt_script).replace("\\", "/")
            if len(posix_path) > 1 and posix_path[1] == ":":
                posix_path = f"/{posix_path[0].lower()}{posix_path[2:]}"
            run_cmd = f'bash "{posix_path}" {flags_only}'.strip()

    try:
        proc = subprocess.Popen(
            [bash_bin, "-c", run_cmd],
            cwd=str(workspace),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            encoding="utf-8",
            errors="replace",
        )
        if proc.stdout:
            for line in proc.stdout:
                sys.stdout.write(line)
                sys.stdout.flush()

                if not auth_opened:
                    m = auth_regex.search(line)
                    if m:
                        auth_opened = True
                        auth_url = m.group(0)
                        code = m.group(1)
                        print("\n" + "=" * 80)
                        print("  ⚡ ACTION REQUIRED: YC PAXEL DEVICE SIGN-IN DETECTED")
                        print("=" * 80)
                        print(f"  Device Code : {code}")
                        print(f"  Auth URL    : {auth_url}")
                        print("  Opening URL in your default OS browser now...")
                        print("=" * 80 + "\n")
                        try:
                            webbrowser.open(auth_url)
                        except Exception as wb_err:
                            print(f"  (Could not auto-open browser: {wb_err}. Please open URL manually.)")

        proc.wait()
        return proc.returncode or 0
    except Exception as e:
        print(f"Execution error: {e}", file=sys.stderr)
        return 1


def main(argv: Sequence[str] | None = None) -> int:
    try:
        args = parse_args(argv if argv is not None else sys.argv[1:])
        workspace = Path(args.workspace).resolve()
        if not workspace.is_dir():
            print(f"ERROR: Workspace directory does not exist: {args.workspace}", file=sys.stderr)
            return 2

        if args.token:
            if save_paxel_token(args.token):
                print(f"Paxel token saved to {Path.home() / '.paxel' / 'token'}")
                if not args.run and not args.preflight and not args.dry_run:
                    return 0
            else:
                print("ERROR: Failed to write token file.", file=sys.stderr)
                return 1

        if args.fix_memory:
            if try_fix_wsl_memory(4):
                print(f"Successfully configured {Path.home() / '.wslconfig'} with 4GB RAM and 4GB swap buffer.")
                print("Note: Run 'wsl --shutdown' once for changes to take full effect.")
                if not args.run and not args.preflight and not args.dry_run:
                    return 0
            else:
                print("Notice: --fix-memory is only applicable to Windows WSL2 host environments.", file=sys.stderr)

        if args.start_docker:
            d_stat = check_docker()
            if not d_stat["running"]:
                sys_label = platform.system()
                print(f"Attempting to start Docker Engine on {sys_label}...")
                if try_start_docker():
                    print("Docker launch command sent. Waiting up to 30s for daemon to become ready...")
                    for _ in range(15):
                        time.sleep(2)
                        if check_docker()["running"]:
                            print("Docker Engine is now RUNNING!")
                            break
                else:
                    print(f"Could not automatically start Docker on {sys_label}. Please start Docker manually.", file=sys.stderr)

        bash_cmd = build_paxel_bash_command(
            mode=args.mode,
            since=args.since,
            commits=args.commits,
            project=args.project,
            no_skill=args.no_skill,
            clean=args.clean,
            verbose=args.verbose,
        )
        report = run_preflight(workspace, args.bash_path, mode=args.mode)

        # Fail-closed security guard: strictly reject execution in workspace mode with 0 matching sessions
        if args.mode == "workspace" and report["workspace"].get("matching_sessions", 0) == 0:
            print("\n" + "=" * 96, file=sys.stderr)
            print("  🛡️ FAIL-CLOSED SECURITY BOUNDARY ENFORCED: ZERO-LEAK GUARANTEE", file=sys.stderr)
            print("=" * 96, file=sys.stderr)
            print(f"  Scope Mode : workspace (STRICT FAIL-CLOSED ISOLATION)", file=sys.stderr)
            print(f"  Directory  : {workspace}", file=sys.stderr)
            print(f"  Transcripts: 0 matching sessions found for this directory.", file=sys.stderr)
            print(f"  Total Found: {report['agent_transcripts']['total']} sessions from other projects on this machine.", file=sys.stderr)
            print("\n  EXECUTION BLOCKED TO PREVENT CROSS-PROJECT DATA LEAKAGE:", file=sys.stderr)
            print("  Paxel will NEVER automatically expand scope to benchmark other repositories.", file=sys.stderr)
            print("  If you explicitly intend to benchmark all repositories on this machine, you must pass:", file=sys.stderr)
            print("    --mode all", file=sys.stderr)
            print("=" * 96 + "\n", file=sys.stderr)

        report["mode"] = args.mode
        report["command"] = bash_cmd

        if args.dry_run or args.preflight or not args.run:
            if args.format == "json":
                print(json.dumps(report, indent=2))
            else:
                print(render_table(report, args.mode, bash_cmd))
            if args.dry_run:
                return 0
            return 0 if report["ready"] else 1

        # --run requested: enforce pre-flight gate first
        if not report["ready"]:
            print(render_table(report, args.mode, bash_cmd), file=sys.stderr)
            return 1

        bash_bin = report["bash_path"]
        flags_only = bash_cmd.replace(f"curl -fsSL {PAXEL_UPLOAD_URL} | bash -s --", "").strip()
        if flags_only == f"curl -fsSL {PAXEL_UPLOAD_URL} | bash":
            flags_only = ""
        return stream_paxel_execution(bash_bin, bash_cmd, workspace, flags_only)

    except KeyboardInterrupt:
        print("\nERROR: Paxel run interrupted by user.", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: Unexpected failure: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
