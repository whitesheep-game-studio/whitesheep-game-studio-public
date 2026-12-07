"""Enforce immutable actions, explicit permissions and starter metadata."""

import json
from pathlib import Path
import re

import yaml

from config import ContractError, UniqueLoader


SHARED_SECRET = "flutter-shared-deploy-key"
SHARED_REFERENCE = "${{ secrets.flutter-shared-deploy-key }}"


def check_secrets(path, workflow):
    """The only approved secret is the flutter-shared deploy key of the Flutter dependency step."""
    flutter = path.name == "reusable-flutter.yml"
    event = workflow.get("on", workflow.get(True, {}))
    call = (event.get("workflow_call") if isinstance(event, dict) else None) or {}
    declared = call.get("secrets") or {}
    if declared and (not flutter or set(declared) != {SHARED_SECRET} or declared[SHARED_SECRET].get("required")):
        raise ContractError(f"Unapproved secret declaration: {path}")
    if any("secrets" in job for job in workflow["jobs"].values()):
        raise ContractError(f"Do not pass or inherit secrets: {path}")
    uses = len(re.findall(r"\bsecrets\s*[.\[]", path.read_text()))
    approved = sum(
        step.get("name") == "Frozen dependency install"
        and step.get("env", {}).get("FLUTTER_SHARED_DEPLOY_KEY") == SHARED_REFERENCE
        for job in workflow["jobs"].values()
        for step in job.get("steps", [])
    )
    if uses != (approved if flutter else 0) or approved > 1:
        raise ContractError(f"Secret used outside the approved dependency step: {path}")


def validate(root):
    workflows = sorted((root / ".github/workflows").glob("*.yml"))
    if len(workflows) < 5:
        raise ContractError("Expected four reusable profiles and their validation workflow")
    for path in workflows:
        workflow = yaml.load(path.read_text(), Loader=UniqueLoader)
        if workflow.get("permissions") != {"contents": "read"}:
            raise ContractError(f"Read-only contents permissions required: {path}")
        check_secrets(path, workflow)
        for job in workflow["jobs"].values():
            if "timeout-minutes" not in job:
                raise ContractError(f"Set a job timeout: {path}")
            for step in job.get("steps", []):
                reference = step.get("uses")
                if reference and not re.fullmatch(r"[\w.-]+/[\w./-]+@[0-9a-f]{40}", reference):
                    raise ContractError(f"Action must use a full SHA: {reference}")
                if step.get("continue-on-error"):
                    raise ContractError("Do not mask required step failures")
        if path.name.startswith("reusable-"):
            event = workflow.get("on", workflow.get(True, {}))
            if "workflow_call" not in event:
                raise ContractError("Reusable workflow requires workflow_call")
    for stack in ["flutter", "godot", "web", "python"]:
        template = root / "workflow-templates" / f"{stack}-ci.yml"
        metadata = template.with_suffix(".properties.json")
        data = json.loads(metadata.read_text())
        if not data.get("name") or not data.get("description") or not data.get("categories"):
            raise ContractError(f"Invalid workflow template metadata: {metadata}")
        content = template.read_text()
        if f"reusable-{stack}.yml@REPLACE_WITH_TESTED_HUB_SHA" not in content:
            raise ContractError("Starter must explicitly require a tested hub revision")
        if "secrets: inherit" in content:
            raise ContractError("Do not inherit all caller secrets")
    print(f"Workflow policy valid: {len(workflows)} workflows, 4 starter pairs")


if __name__ == "__main__":
    validate(Path(__file__).resolve().parents[1])
