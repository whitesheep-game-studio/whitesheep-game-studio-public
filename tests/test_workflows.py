from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from config import ContractError
from validate_workflows import validate


class WorkflowTests(unittest.TestCase):
    def test_shipped_workflow_policy(self):
        validate(Path(__file__).resolve().parents[1])

    def test_mutable_action_is_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            workflows = root / ".github/workflows"
            workflows.mkdir(parents=True)
            content = '''permissions:
  contents: read
jobs:
  check:
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@main
'''
            for index in range(5):
                (workflows / f"test-{index}.yml").write_text(content)
            with self.assertRaisesRegex(ContractError, "full SHA"):
                validate(root)

    def check_rejected(self, content, message, name="test-0.yml"):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            workflows = root / ".github/workflows"
            workflows.mkdir(parents=True)
            plain = "permissions:\n  contents: read\njobs:\n  check:\n    timeout-minutes: 5\n"
            for index in range(5):
                (workflows / f"test-{index}.yml").write_text(plain)
            (workflows / name).write_text(content)
            with self.assertRaisesRegex(ContractError, message):
                validate(root)

    def test_secret_inheritance_is_rejected(self):
        self.check_rejected(
            "permissions: {contents: read}\njobs: {call: {timeout-minutes: 5, secrets: 'inherit'}}\n",
            "pass or inherit",
        )

    def test_secret_outside_dependency_step_is_rejected(self):
        self.check_rejected(
            "permissions: {contents: read}\non: {workflow_call: {}}\njobs:\n  check:\n    timeout-minutes: 5\n"
            "    env:\n      KEY: ${{ secrets.flutter-shared-deploy-key }}\n",
            "outside the approved",
            "reusable-flutter.yml",
        )

    def test_extra_secret_declaration_is_rejected(self):
        self.check_rejected(
            "permissions: {contents: read}\non: {workflow_call: {secrets: {other: {required: false}}}}\n"
            "jobs: {check: {timeout-minutes: 5}}\n",
            "Unapproved secret",
            "reusable-flutter.yml",
        )
