# Paxel Growth Edge & "Crash Out" Remediation Matrix

This reference maps **Paxel Builder Profile feedback** (Growth Edges, "Crash Outs", and habit warnings) into concrete configuration patches for your repository's `AGENTS.md` or `.antigravity/rules/`.

---

## 1. Remediation Catalog

| Paxel Signal | What It Means | Root Cause | Concrete Fix in `AGENTS.md` |
| :--- | :--- | :--- | :--- |
| **"Crash Out": `I SAID DON'T TOUCH THAT FILE`** | You had to yell in all-caps after the agent modified protected files or refactored out-of-scope code. | Negative prompt instructions ("don't touch X") failed under long context. | Add a **Hard Directory / File Boundary**: <br>`### File Bounds`<br>`Edits strictly confined to src/components/*. Touching config/* or schema.* requires explicit pre-approval.` |
| **Long Agent Run (>2 hours)** | An agent spent hours chasing a flaky test or hallucinated root cause. | Agent entered an unconstrained retry loop without a stopping rule. | Add the **2-Strike Rule**: <br>`### Stopping Rule`<br>`If the same test or build error occurs twice consecutively, halt editing immediately. Report root-cause hypothesis and wait.` |
| **Low Planning Score (<40%)** | Jumped straight to writing multi-file code without shaping or architectural alignment. | Agent was prompted with vague feature asks and generated speculative code. | Add a **Tiered Build Contract**: <br>`### Pre-Code Contract`<br>`For any task modifying >2 files, output a 5-line contract (Result, Files, Interfaces, Constraints, Proof Commands) before editing.` |
| **Low Steering Score** | Agent ran off on 10+ tool calls before user noticed it went in the wrong direction. | Lack of stage gates or progressive review during execution. | Add **Turn-by-Turn Verification**: <br>`### Execution Cadence`<br>`Run one atomic test or check after every single file edit before proceeding to the next file.` |
| **Low Engineering Rigor** | Claimed completion without running test suite or verifying real surface. | Agent assumed syntax was correct because LLM generated it without syntax error. | Add **No Done Without Proof**: <br>`### Proof Requirement`<br>`Never mark a task complete without running and pasting terminal output for tests and linter.` |
| **Cryptic Prompts ("make teh other thing wrok")** | 1 AM instructions with zero context causing agent to guess randomly. | Context starvation in late-night sessions. | Add **Anchor Prompts**: <br>`Always reference file basename or function name rather than 'the other thing'.` |

---

## 2. Converting a Paxel Profile to a Rule Upgrade

Whenever a new Paxel report is generated:
1. Open `.agents/paxel-history.md` in your project root.
2. Log the scores and date.
3. Select the lowest scoring axis (or the specific Growth Edge quoted by Paxel).
4. Select 1 rule from the catalog above and append it to `.agents/rules.md` or `AGENTS.md`.
5. In your next Paxel run, verify whether the Growth Edge shifts to a higher-level capability!
