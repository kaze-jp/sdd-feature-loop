#!/usr/bin/env python3
"""Validate the portable SDD Feature Loop skill without third-party packages."""

from pathlib import Path
import re
import sys
from typing import Dict, List, Tuple


REQUIRED_FILES = (
    "SKILL.md",
    "README.md",
    "LICENSE",
    "agents/openai.yaml",
    "references/gate-contract.md",
    "assets/feature-loop-template.md",
    ".github/workflows/validate.yml",
)

WORKFLOW_STAGES = (
    "## 1. Ticket Hardening",
    "## 2. Specify",
    "## 3A. Spec Review: Product",
    "## 3B. Spec Review: Engineering and Risk",
    "## 4. Plan, Tests, and Tasks",
    "## 5. Docs Fix Loop",
    "## 6. TDD Implementation",
    "## 7A. Post-Implementation Review: Conformance",
    "## 7B. Post-Implementation Review: Quality and Risk",
    "## 8. PR Readiness",
)

GATE_FIELDS = (
    "Verdict",
    "Evidence",
    "Checklist",
    "Blocking findings",
    "Open questions",
)

FORBIDDEN_SKILL_PATTERNS = {
    "private project name": r"fastdoctor",
    "framework-specific Rails rule": r"\brails\b",
    "authorization-library-specific rule": r"\bpundit\b",
    "API-technology-specific rule": r"\bgraphql\b",
    "regulated-data acronym": r"\bphi\b",
    "private ticket prefix": r"\btob-",
    "project-only agent path": r"\.claude/agents",
    "project-only slash command": r"/(?:specify|plan|tasks|implement)\b",
}


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    try:
        closing = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        return {}, text

    values: Dict[str, str] = {}
    for line in lines[1:closing]:
        if ":" not in line or line.startswith((" ", "\t")):
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip('"\'')
    return values, "\n".join(lines[closing + 1 :])


def validate_skill(root: Path) -> List[str]:
    """Return actionable validation findings for a skill directory."""
    root = root.resolve()
    errors: List[str] = []

    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            errors.append(f"missing required file: {relative}")

    skill_text = _read(root / "SKILL.md")
    metadata, body = _frontmatter(skill_text)
    name = metadata.get("name", "")
    description = metadata.get("description", "")

    if name != "sdd-feature-loop":
        errors.append("frontmatter name must be exactly 'sdd-feature-loop'")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", name):
        errors.append("frontmatter name must use lowercase letters, digits, and hyphens")
    if not description.startswith("Use when "):
        errors.append("frontmatter description must start with 'Use when '")
    if len(description) > 500:
        errors.append("frontmatter description must be 500 characters or fewer")

    positions = [body.find(stage) for stage in WORKFLOW_STAGES]
    for stage, position in zip(WORKFLOW_STAGES, positions):
        if position < 0:
            errors.append(f"missing workflow stage: {stage}")
    present_positions = [position for position in positions if position >= 0]
    if present_positions != sorted(present_positions):
        errors.append("workflow stages must appear in the required order")

    contract_text = body + "\n" + _read(root / "references/gate-contract.md")
    if "Gate Output Contract" not in contract_text:
        errors.append("missing Gate Output Contract")
    for field in GATE_FIELDS:
        if field not in contract_text:
            errors.append(f"Gate Output Contract missing field: {field}")

    required_concepts = {
        "STOP conditions": ("STOP", "stop condition"),
        "project instruction precedence": ("AGENTS.md", "project instructions"),
        "independent fresh-context review": ("independent", "separate context"),
        "security-sensitive changes": ("security-sensitive",),
        "data integrity checks": ("data integrity",),
        "TDD cycle": ("Red", "Green", "Refactor"),
        "unrun check semantics": ("not-run",),
    }
    lowered_contract = contract_text.lower()
    for label, needles in required_concepts.items():
        if not all(needle.lower() in lowered_contract for needle in needles):
            errors.append(f"missing required concept: {label}")

    lowered_skill = skill_text.lower()
    for label, pattern in FORBIDDEN_SKILL_PATTERNS.items():
        if re.search(pattern, lowered_skill, flags=re.IGNORECASE):
            errors.append(f"SKILL.md contains {label}")

    readme = _read(root / "README.md")
    for label, needle in {
        "installation instructions": "Installation",
        "usage example": "Usage",
        "multi-agent conditions": "Multi-agent requirements",
        "escalation conditions": "Escalation",
        "muni-ai instructions": "muni-ai",
        "validation instructions": "scripts/validate.py",
    }.items():
        if needle.lower() not in readme.lower():
            errors.append(f"README missing {label}")

    openai_yaml = _read(root / "agents/openai.yaml")
    if "$sdd-feature-loop" not in openai_yaml:
        errors.append("agents/openai.yaml default_prompt must invoke $sdd-feature-loop")
    if "allow_implicit_invocation: true" not in openai_yaml:
        errors.append("agents/openai.yaml must enable implicit invocation")

    if "MIT License" not in _read(root / "LICENSE"):
        errors.append("LICENSE must contain the MIT License text")

    return errors


def main(argv: List[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path.cwd()
    errors = validate_skill(root)
    if errors:
        print(f"FAIL: {len(errors)} validation finding(s)")
        for index, error in enumerate(errors, 1):
            print(f"{index}. {error}")
        return 1
    print(f"OK: validated sdd-feature-loop at {root.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
