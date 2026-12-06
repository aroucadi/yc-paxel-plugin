#!/usr/bin/env python3
"""
verify_paxel_env.py — Deterministic Environment Verification Script for YC Paxel.

Part of the `yc-paxel` Open Agent Skills bundle for Google Antigravity.
Validates environment readiness against Open Agent Skills Standard requirements.

Exit Codes:
  0 — Environment fully ready to run YC Paxel (Docker running, Bash located, transcripts present)
  1 — Blocker detected (Docker stopped or Bash missing)
  2 — Invocation error or missing prerequisites
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Add script directory to sys.path to import paxel_runner
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

try:
    import paxel_runner
except ImportError:
    print("ERROR: Could not import paxel_runner module.", file=sys.stderr)
    sys.exit(2)


def main() -> int:
    workspace = Path.cwd()
    report = paxel_runner.run_preflight(workspace, "")
    output_json = "--json" in sys.argv

    if output_json:
        print(json.dumps(report, indent=2))
    else:
        status_str = "READY" if report["ready"] else "BLOCKED"
        print(f"YC Paxel Environment Verification: {status_str}")
        print(f"- Docker Engine : {'RUNNING' if report['docker']['running'] else 'STOPPED'}")
        print(f"- Bash Path     : {report['bash_path'] or 'MISSING'}")
        ts_info = (
            f"{report['agent_transcripts']['total']} sessions across harnesses "
            f"({', '.join(report['agent_transcripts']['details']) if report['agent_transcripts']['details'] else 'None'})"
            if "agent_transcripts" in report
            else f"{report['antigravity_transcripts']['transcript_count']} Antigravity sessions detected"
        )
        print(f"- Transcripts   : {ts_info}")
        token_info = report.get("token", {})
        print(f"- Token File    : {'SAVED (' + token_info['masked'] + ')' if token_info.get('exists') else 'NOT CONFIGURED (interactive browser sign-in on first run)'}")
        if report["blockers"]:
            print("\nBlockers:")
            for b in report["blockers"]:
                print(f"  [x] {b}")

    return 0 if report["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
