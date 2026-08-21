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
    "assets/feature/spec.md",
    "assets/feature/plan.md",
    "assets/feature/tests.md",
    "assets/feature/tasks.md",
    "assets/feature/decisions.md",
    "assets/feature/evidence.md",
    "assets/feature/progress.md",
    "assets/feature/reviews/spec-product.md",
    "assets/feature/reviews/spec-engineering-risk.md",
    "assets/feature/reviews/docs-traceability.md",
    "assets/feature/reviews/docs-engineering-risk.md",
    "assets/feature/reviews/post-conformance.md",
    "assets/feature/reviews/post-quality-risk.md",
    "assets/feature/reviews/approvals.md",
    "tests/scenarios.md",
    ".github/workflows/validate.yml",
)

WORKFLOW_STAGES = (
    "## 1. Ticket Hardening",
    "## 2. Specify",
    "## 3A. Spec Review: Product",
    "## 3B. Spec Review: Engineering and Risk",
    "## 4. Plan, Tests, and Tasks",
    "## 5A. Docs Review: Traceability",
    "## 5B. Docs Review: Engineering and Execution",
    "## 5C. Docs Fix Loop",
    "## 6. TDD Implementation",
    "## 7. Freeze Implementation Revision",
    "## 8A. Post-Implementation Review: Conformance",
    "## 8B. Post-Implementation Review: Quality and Risk",
    "## 9. PR Readiness",
)

GATE_FIELDS = (
    "Verdict",
    "Evidence",
    "Checklist",
    "Blocking findings",
    "Open questions",
)

CORE_ARTIFACTS = ("spec.md", "plan.md", "tests.md", "tasks.md")
EXECUTION_ARTIFACTS = ("evidence.md", "progress.md")

REVIEW_ARTIFACTS = {
    "reviews/spec-product.md": ("spec.md",),
    "reviews/spec-engineering-risk.md": ("spec.md",),
    "reviews/docs-traceability.md": CORE_ARTIFACTS,
    "reviews/docs-engineering-risk.md": CORE_ARTIFACTS,
    "reviews/post-conformance.md": CORE_ARTIFACTS + EXECUTION_ARTIFACTS,
    "reviews/post-quality-risk.md": CORE_ARTIFACTS + EXECUTION_ARTIFACTS,
}

FORBIDDEN_SKILL_PATTERNS = {
    "private project name": r"fastdoctor",
    "framework-specific Rails rule": r"\brails\b",
    "authorization-library-specific rule": r"\bpundit\b",
    "API-technology-specific rule": r"\bgraphql\b",
    "regulated-data acronym": r"\bphi\b",
    "private ticket prefix": r"\btob-",
    "project-only agent path": r"\.claude/agents",
    "project-only slash command": r"(?<![A-Za-z0-9._/-])`?/(?:specify|plan|tasks|implement)\b`?(?!\.md\b)",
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


def validate_feature_template(root: Path) -> List[str]:
    """Validate the default split feature artifacts and review audit contract."""
    root = root.resolve()
    errors: List[str] = []

    for artifact in CORE_ARTIFACTS:
        text = _read(root / artifact)
        if not text:
            errors.append(f"missing feature artifact: {artifact}")
            continue
        if "reviews/approvals.md" not in text:
            errors.append(f"{artifact} must delegate approval to reviews/approvals.md")
        if "Approved revision" in text:
            errors.append(f"{artifact} must not contain self-referential approval revision")

    tests_text = _read(root / "tests.md")
    tasks_text = _read(root / "tasks.md")
    evidence_text = _read(root / "evidence.md")
    progress_text = _read(root / "progress.md")
    if "| Status | Evidence |" in tests_text:
        errors.append("tests.md must not mix mutable execution results into approved design")
    mutable_status = re.compile(
        r"(?im)(?:"
        r"^\s*#{1,6}\s+(?:\*\*|__)?(?:execution\s+)?status(?:\*\*|__)?(?:\s*:\s*.*)?\s*$"
        r"|^\s*(?:[-*+]\s+)?(?:\*\*|__)?(?:execution\s+)?status(?:\*\*|__)?\s*:"
        r"|^\s*\|(?:[^|]*\|)*\s*(?:execution\s+)?status\s*\|"
        r")"
    )
    if mutable_status.search(tests_text):
        errors.append("tests.md must not own mutable execution status")
    if "- [ ]" in tasks_text or "- [x]" in tasks_text:
        errors.append("tasks.md must not mix mutable progress into approved design")
    if "| Status | Evidence |" not in evidence_text:
        errors.append("evidence.md must store verification status and evidence")
    if "| Task ID | Status |" not in progress_text:
        errors.append("progress.md must store task execution status")

    for review_path, artifacts in REVIEW_ARTIFACTS.items():
        text = _read(root / review_path)
        if not text:
            errors.append(f"missing review artifact: {review_path}")
            continue

        positions = [text.find(f"{field}:") for field in GATE_FIELDS]
        if any(position < 0 for position in positions):
            errors.append(f"{review_path} must contain every Gate Output Contract field")
        elif positions != sorted(positions):
            errors.append(f"{review_path} must preserve Gate Output Contract field order")

        if "Append a new review round" not in text:
            errors.append(f"{review_path} must preserve prior review rounds")

        for artifact in artifacts:
            revision_field = f"{artifact} SHA-256:"
            if revision_field not in text:
                errors.append(f"{review_path} missing exact revision field: {revision_field}")

        if review_path.startswith("reviews/docs-"):
            for artifact in ("plan.md", "tests.md", "tasks.md"):
                if f"`{artifact}`:" not in text:
                    errors.append(f"{review_path} missing artifact-specific result: {artifact}")

        if review_path.startswith("reviews/post-") and "Implementation Git commit SHA:" not in text:
            errors.append(f"{review_path} missing implementation Git commit revision")

    approvals = _read(root / "reviews" / "approvals.md")
    if not approvals:
        errors.append("missing review artifact: reviews/approvals.md")
    else:
        if "exact UTF-8 bytes" not in approvals or "lowercase SHA-256" not in approvals:
            errors.append("reviews/approvals.md must define the content revision algorithm")
        for artifact in CORE_ARTIFACTS:
            if f"| `{artifact}` |" not in approvals:
                errors.append(f"reviews/approvals.md missing artifact row: {artifact}")
        for field in ("Content SHA-256", "Required review files", "Status", "Approver"):
            if field not in approvals:
                errors.append(f"reviews/approvals.md missing approval field: {field}")
        if "append-only approval event log" not in approvals or "latest event" not in approvals:
            errors.append("reviews/approvals.md must define append-only current-state semantics")
        for field in ("Event ID", "Review rounds", "Recorded at"):
            if field not in approvals:
                errors.append(f"reviews/approvals.md missing approval event field: {field}")

    return errors


def validate_skill(root: Path) -> List[str]:
    """Return actionable validation findings for a skill directory."""
    root = root.resolve()
    errors: List[str] = []

    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            errors.append(f"missing required file: {relative}")

    for error in validate_feature_template(root / "assets" / "feature"):
        errors.append(f"feature template: {error}")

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
        "separate approval artifacts": ("spec.md", "plan.md", "tests.md", "tasks.md", "separate artifacts"),
        "default feature directory": ("docs/features/yyyy-mm-dd-<slug>",),
        "persisted review evidence": ("reviews/docs-traceability.md", "append a new round"),
        "separate execution evidence": ("evidence.md", "progress.md"),
        "frozen implementation revision": ("freeze implementation revision", "git commit"),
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
