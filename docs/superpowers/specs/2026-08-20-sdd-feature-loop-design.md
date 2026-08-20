# Public SDD Feature Loop Design

## Goal

Publish a reusable Codex Skill that moves a scoped feature request through evidence-backed specification, implementation, independent review, and PR-readiness gates without assuming a framework, ticket system, or command runner.

## Design decisions

1. The repository root is the installable skill directory. `SKILL.md` is the entrypoint, `references/` holds detailed contracts, `assets/` holds copyable templates, and `scripts/` provides deterministic validation.
2. Project instructions are authoritative. The Skill discovers and follows repository instructions, existing skills, templates, and harnesses before proposing replacements.
3. The workflow keeps ten ordered stages: Ticket Hardening; Specify; two independent Spec Reviews; Plan/Tests/Tasks; Docs Fix Loop; TDD Implementation; two independent Post-Implementation Reviews; PR Readiness.
4. Every review emits the same Gate Output Contract: Verdict, Evidence, Checklist, Blocking findings, and Open questions.
5. Independent reviews require separate contexts and conclusions. In-session subagents are preferred, separate fresh Codex tasks are acceptable, and lack of either mechanism is a STOP condition.
6. Security-sensitive changes and data-integrity changes receive explicit risk, verification, recovery, and approval treatment without naming a particular framework or regulated data type.
7. MIT is used because this is a lightweight instruction-and-template repository with no bundled third-party runtime dependencies.

## Components

- `SKILL.md`: trigger, invariants, gates, loops, escalation, and tool-independent execution rules.
- `references/gate-contract.md`: exact gate semantics, independence rules, STOP conditions, and evidence rules.
- `assets/feature-loop-template.md`: copyable ticket, specification, verification matrix, review, and PR-readiness templates.
- `scripts/validate.py`: dependency-free structural and policy validation.
- `tests/`: validator unit tests and invalid fixtures.
- `agents/openai.yaml`: Codex UI metadata with implicit invocation enabled.
- `README.md`: installation, usage, multi-agent prerequisites, escalation, validation, and `muni-ai` examples.

## Validation

The validator must reject missing or malformed metadata, missing workflow stages, missing Gate Output fields, missing STOP semantics, private project terminology in `SKILL.md`, broken linked resources, and incomplete Codex metadata. Unit tests must demonstrate both rejection and acceptance. GitHub Actions runs the same commands on pushes and pull requests.

## Error handling

Validation errors are reported as a numbered list and return non-zero. The Skill itself stops when required decisions, authority, access, recovery paths, or independent review capacity are missing. It never labels an unrun check as passed.

## Scope

This repository defines the workflow and its validation. It does not ship project-specific agents, ticket integrations, external API calls, or an implementation framework.
