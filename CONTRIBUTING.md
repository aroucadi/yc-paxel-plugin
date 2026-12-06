# Contributing to `yc-paxel`

We welcome contributions to the `yc-paxel` Open Agent Skills bundle!

## Standards & Guidelines

1. **Open Agent Skills Standard:**
   - Keep `SKILL.md` strictly under 500 lines (target 120–250 lines).
   - Ensure YAML frontmatter has a descriptive, trigger-rich `description`.
   - Never write marketing hype; focus on actionable developer workflows.
2. **Deterministic Verification:**
   - Any new capability must be tested via `scripts/verify_paxel_env.py` and `tests/test_paxel_runner.py`.
   - Scripts must use only the Python standard library (zero external dependencies).
3. **Running Tests:**
   ```bash
   py -m unittest discover -s tests -p "test_*.py"
   ```
4. **Repository Audit:**
   Before opening a PR, ensure the repository passes the `skill-forge` auditor:
   ```bash
   py ~/.gemini/config/skills/skill-forge/scripts/audit_skill_repo.py . --format table
   ```
