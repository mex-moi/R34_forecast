from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


class GovernanceDocsTest(unittest.TestCase):
    def test_runbook_contains_canonical_commands_and_inactive_items(self) -> None:
        text = (ROOT / "docs" / "llm_execution_runbook.md").read_text(encoding="utf-8")
        self.assertIn('python -m pip install -e ".[dev]"', text)
        self.assertIn("python -m compileall src tests scripts", text)
        self.assertIn("python -m pytest -q", text)
        self.assertIn("dual_scale_temporal.forward()", text)
        self.assertIn("Lightning", text)
        self.assertIn("SLURM", text)

    def test_prompt_docs_reference_runbook_contracts_fixtures_and_drift(self) -> None:
        for relative_path in [
            Path("docs/project_status/TASK_PROMPT_TEMPLATE.md"),
            Path("docs/project_status/T0_TASK_PROMPTS.md"),
        ]:
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            with self.subTest(path=relative_path):
                self.assertIn("docs/llm_execution_runbook.md", text)
                self.assertIn("docs/contracts/", text)
                self.assertIn("tests/fixtures/", text)
                self.assertTrue(
                    "shared_contract_drift" in text or "contract boundary" in text,
                    msg=f"Expected drift guidance in {relative_path}",
                )

    def test_git_strategy_and_gitignore_cover_repo_policy(self) -> None:
        git_strategy = (ROOT / "docs" / "git_strategy.md").read_text(encoding="utf-8")
        self.assertIn("`main`", git_strategy)
        self.assertIn("PROJECT_STATUS.md", git_strategy)
        self.assertIn("experiment_registry.csv", git_strategy)
        self.assertIn("feat/T4-01-R1-I1-baseline-cli", git_strategy)

        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pattern in [
            "/data/raw/**",
            "/data/interim/**",
            "/data/processed/**",
            "/experiments/checkpoints/**",
            "/experiments/logs/**",
            "pytest-cache-files-*/",
            "*.egg-info/",
        ]:
            with self.subTest(pattern=pattern):
                self.assertIn(pattern, gitignore)

        commit_template = (ROOT / ".gitmessage.txt").read_text(encoding="utf-8")
        self.assertIn("feat(train): add baseline runner [T4-01 R1 I1]", commit_template)

    def test_readme_and_architecture_point_to_new_truth_sources(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        architecture = (ROOT / "docs" / "project_architecture.md").read_text(encoding="utf-8")
        self.assertIn("docs/contracts/README.md", readme)
        self.assertIn("docs/llm_execution_runbook.md", readme)
        self.assertIn("docs/git_strategy.md", readme)
        self.assertIn("Thin CLI entrypoint skeletons", readme)
        self.assertIn("python -m compileall src tests scripts", readme)
        self.assertIn("tests/fixtures", architecture)
        self.assertIn("src/r34_forecast/data/contracts.py", architecture)

    def test_scripts_readme_tracks_exit_semantics(self) -> None:
        scripts_readme = (ROOT / "scripts" / "README.md").read_text(encoding="utf-8")
        self.assertIn("entrypoint skeleton available", scripts_readme)
        self.assertIn("`2`", scripts_readme)
        self.assertIn("`3`", scripts_readme)
        self.assertIn("--config PATH", scripts_readme)


if __name__ == "__main__":
    unittest.main()
