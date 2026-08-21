# sdd-feature-loop

A reusable Codex Skill for moving a scoped feature request from ticket hardening to PR readiness with explicit evidence gates.

It is framework-neutral and command-runner-neutral. The target repository's `AGENTS.md`, existing skills, templates, CI, and verification harnesses remain authoritative.

## Workflow

1. Ticket Hardening
2. Specify
3. Independent Spec Review A: product and behavior
4. Independent Spec Review B: engineering and risk
5. Separate Plan, Tests, and Tasks artifacts
6. Independent Docs Review A: traceability
7. Independent Docs Review B: engineering and execution
8. Docs Fix Loop
9. TDD Implementation
10. Freeze the authorized implementation commit
11. Independent Post-Implementation Review A: conformance
12. Independent Post-Implementation Review B: quality and risk
13. PR Readiness

Every review returns `Verdict`, `Evidence`, `Checklist`, `Blocking findings`, and `Open questions`. Unrun checks are never reported as passed.

## Default artifact layout

When a target project has no stronger convention, the Skill creates one reviewable directory per feature:

```text
docs/features/YYYY-MM-DD-<slug>/
├── spec.md
├── plan.md
├── tests.md
├── tasks.md
├── decisions.md
├── evidence.md
├── progress.md
└── reviews/
    ├── spec-product.md
    ├── spec-engineering-risk.md
    ├── docs-traceability.md
    ├── docs-engineering-risk.md
    ├── post-conformance.md
    ├── post-quality-risk.md
    └── approvals.md
```

The four core documents have independent approval state in `reviews/approvals.md`. Reviews identify each document by the SHA-256 of its exact UTF-8 bytes; approval is stored outside the reviewed document to avoid changing that revision. Actual test results go to `evidence.md`, and task execution status goes to `progress.md`, so normal implementation does not invalidate the approved designs. Review rounds and approval events are append-only, so correction loops do not erase earlier evidence. Projects may override the directory location in `AGENTS.md`, while preserving separate artifacts and review boundaries.

Completed legacy combined records remain read-only. Split an active legacy record before its next gate, retain the original, document the migration in `decisions.md`, and review the new document hashes without inventing historical approvals.

## Installation

### Codex skill installer

Ask Codex:

```text
$skill-installer Install the skill from https://github.com/kaze-jp/sdd-feature-loop
```

### User scope

Codex discovers user skills under `~/.agents/skills` and follows symlinked skill folders.

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/kaze-jp/sdd-feature-loop.git ~/.agents/skills/sdd-feature-loop
```

To update an existing clone:

```bash
git -C ~/.agents/skills/sdd-feature-loop pull --ff-only
```

### Repository scope

To pin the Skill in a project repository:

```bash
mkdir -p .agents/skills
git submodule add https://github.com/kaze-jp/sdd-feature-loop.git .agents/skills/sdd-feature-loop
```

Do not overwrite an existing skill directory. Choose user scope or reconcile the existing repository-scoped skill first. Codex detects changes automatically; restart Codex if the Skill does not appear.

The supported locations and invocation behavior follow the [official OpenAI documentation for Codex skills](https://learn.chatgpt.com/docs/build-skills).

## Usage

Invoke it explicitly with `$sdd-feature-loop`, or let Codex select it when the request matches its description.

```text
$sdd-feature-loop Harden and implement issue ABC-123. Use this repository's existing spec templates and test commands, and stop for any unresolved product or security decision.
```

The Skill first discovers applicable project instructions and local workflow assets. It does not require `/specify`, `/plan`, a particular ticket provider, or a particular application framework.

## Multi-agent requirements

The two Spec reviews, two Docs reviews, and two Post-Implementation reviews must each be independent:

- Preferred: two isolated subagents dispatched from the same source artifacts.
- Acceptable: two fresh Codex tasks, each receiving the same artifacts and only its assigned review focus.
- Invalid: two role prompts in one context, or showing one reviewer the other's conclusion before it decides.

If neither isolated subagents nor fresh tasks are available, the workflow stops before the affected review gate. For in-session subagents, enable the runtime's multi-agent feature and verify the actual agent tools are available; configuration and tool names can vary by Codex version.

## Escalation

The Skill returns `STOP` when progress requires an external decision or capability, including:

- missing product, legal, security, architecture, or publication authority;
- conflicting project instructions;
- missing credentials, access, test data, or required environment;
- security-sensitive or data-integrity changes without verification and recovery paths;
- destructive or external mutation without explicit authorization;
- no independent review mechanism;
- the same blocker after two complete correction cycles.

`STOP` asks the smallest question that unlocks the affected gate and preserves all evidence collected so far.

## Using it from muni-ai

User-scope installation is the simplest option. Install once under `~/.agents/skills/sdd-feature-loop`, open Codex in the `muni-ai` repository, and prompt:

```text
$sdd-feature-loop Use muni-ai's AGENTS.md, existing skills, templates, and test harnesses to harden and implement this feature request: <request>
```

To pin a version for the whole `muni-ai` team instead, run the repository-scope submodule command from the `muni-ai` root and commit the new `.gitmodules` entry and submodule pointer through that project's normal review process.

## Validation

Requires Python 3.9 or later and no third-party packages.

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate.py .
```

The validator checks Skill metadata, ordered workflow stages, split artifact and approval contracts, gate fields, STOP semantics, project-neutral language, linked resources, Codex metadata, README coverage, and licensing. `tests/scenarios.md` records fresh-context baseline and application checks; the invalid fixture proves that incomplete Skills are rejected.

## License

MIT. See [LICENSE](LICENSE).
