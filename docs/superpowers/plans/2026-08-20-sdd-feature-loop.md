# Public SDD Feature Loop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish an installable, framework-neutral SDD feature-loop Skill with deterministic validation.

**Architecture:** Keep decision-heavy workflow guidance in `SKILL.md` and `references/`, copyable artifacts in `assets/`, and mechanical rules in a dependency-free Python validator. Test the validator and the root Skill contract before publication.

**Tech Stack:** Markdown, YAML metadata, Python 3 standard library, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-08-20-sdd-feature-loop-design.md`

## Global Constraints

- Preserve the ordered workflow and two independent review lanes before and after implementation.
- Preserve the Gate Output Contract and STOP conditions.
- Prefer project `AGENTS.md`, existing skills, templates, and harnesses.
- Do not depend on a framework, ticket system, external AI API, or paid API.
- Do not commit credentials or private project details.

---

### Task 1: Contract tests and validator

**Files:**
- Create: `tests/test_validate.py`
- Create: `tests/fixtures/invalid-skill/SKILL.md`
- Create: `scripts/validate.py`

**Interfaces:**
- Consumes: a path to an installable Skill directory.
- Produces: exit code `0` plus a success summary, or exit code `1` plus numbered findings.

- [ ] **Step 1:** Write unit tests that import `validate_skill`, assert the invalid fixture is rejected, and assert the repository root is accepted after implementation.
- [ ] **Step 2:** Run `python3 -m unittest discover -s tests -v`; verify RED fails because `scripts.validate` does not exist.
- [ ] **Step 3:** Implement `validate_skill(root: Path) -> list[str]` and a CLI using only the Python standard library.
- [ ] **Step 4:** Keep the root-valid test RED until the Skill files exist; verify the invalid fixture already reports actionable failures.

### Task 2: Skill workflow and resources

**Files:**
- Create: `SKILL.md`
- Create: `references/gate-contract.md`
- Create: `assets/feature-loop-template.md`
- Create: `agents/openai.yaml`

**Interfaces:**
- Consumes: a feature request and the target repository's instructions, skills, templates, and verification harnesses.
- Produces: hardened ticket, approved docs, TDD implementation evidence, two independent review results per review stage, and PR-readiness evidence.

- [ ] **Step 1:** Write the root Skill with discriminating metadata and ordered gate instructions.
- [ ] **Step 2:** Add the full Gate Output Contract, STOP conditions, evidence semantics, and independent-review protocol.
- [ ] **Step 3:** Add copyable templates for ticket hardening, verification matrix, reviews, and PR readiness.
- [ ] **Step 4:** Add Codex metadata whose default prompt explicitly invokes `$sdd-feature-loop`.
- [ ] **Step 5:** Run unit tests and validator; verify GREEN.

### Task 3: Public documentation and automation

**Files:**
- Create: `README.md`
- Create: `LICENSE`
- Create: `.github/workflows/validate.yml`
- Create: `.gitignore`

**Interfaces:**
- Consumes: the public GitHub URL and supported Codex skill locations.
- Produces: user-scope and repository-scope installation instructions, `muni-ai` usage examples, and CI validation.

- [ ] **Step 1:** Document installation via `$skill-installer`, user-scope clone/symlink, and repository-scoped installation.
- [ ] **Step 2:** Document explicit invocation, multi-agent conditions, escalation rules, and `muni-ai` examples.
- [ ] **Step 3:** Add MIT licensing and CI commands matching local validation.
- [ ] **Step 4:** Run all checks, inspect diffs, and scan for secrets and private terminology.

### Task 4: Publish and verify

**Files:**
- Modify: Git repository metadata and GitHub repository settings only.

**Interfaces:**
- Consumes: verified local commit and explicit publication authorization.
- Produces: public `kaze-jp/sdd-feature-loop` default branch at the verified commit.

- [ ] **Step 1:** Initialize `main`, stage only the intended repository files, and commit.
- [ ] **Step 2:** Re-check whether `kaze-jp/sdd-feature-loop` exists; create it public only if absent.
- [ ] **Step 3:** Push `main`, verify public visibility, remote commit, and repository file listing.
- [ ] **Step 4:** Report the URL, commit, checks, and exact `muni-ai` usage.
