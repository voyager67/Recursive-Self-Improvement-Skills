# Contributing to RSI-Skills

1. **Preserve Evaluation Integrity**: Never allow candidate skills or improvement engines to mutate benchmark splits, expected outputs, or scoring logic. Changes to `EvaluationEngine` or `rsi-skills-core-bench` require bumping the benchmark version.
2. **Security First**: Any new execution capability must enforce static AST checks, least-privilege `PermissionSet`, and subprocess/container isolation, accompanied by adversarial tests in `tests/test_sandbox_security.py`.
3. **Honest Reporting**: Never present mocked or fixture runs as live API evaluations. Mark credential- or compute-blocked checks as `BLOCKED`.
4. **Verification Before PR**: Run:
   ```bash
   PYTHONPATH=src python3 -m unittest discover -s tests -v
   python3 experiments/run_all.py
   ```
