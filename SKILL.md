---
name: sdd-feature-loop
description: Use when implementing a scoped feature request that needs specification gates, independent reviews, TDD, risk controls, and PR-readiness evidence.
---

# SDD Feature Loop

## Overview

Turn a feature request into a review-ready change through evidence-backed gates. The core rule is simple: the approved upstream artifact is the source of truth; when later work exposes a gap, return to the earliest affected gate instead of silently absorbing the change downstream.

## Authority and discovery

Before changing files:

1. Find and read every applicable `AGENTS.md` and other project instructions from the working directory through the repository root.
2. Discover existing project skills, specification templates, review guides, ticket conventions, CI configuration, and verification harnesses.
3. Use project-provided commands and artifact locations. Do not invent a command vocabulary when the project already defines one.
4. If an existing skill owns a stage, use it and require its result to satisfy this Skill's gate contract.

Project instructions override this Skill. If applicable instructions conflict and precedence is not explicit, return `STOP`.

## Core invariants

- Harden the request before writing the specification.
- Do not implement until the specification, plan, tests, and tasks are approved under the project's approval convention.
- Run two independent reviews of the specification, two of the plan/tests/tasks set, and two after implementation.
- Independent means separate context: each reviewer receives the same artifacts and forms a conclusion without seeing the other review first.
- Never mark an unexecuted check as passed. Use `not-run` in the verification matrix and name the required environment and owner.
- Treat security-sensitive changes and data integrity changes as explicit risk surfaces with verification and recovery evidence.
- Emit the Gate Output Contract at every review gate. Read [references/gate-contract.md](references/gate-contract.md) before the first gate review.
- Keep the specification, plan, tests, and tasks as separate artifacts with explicit approval state. Do not combine them into one feature-loop document.
- Treat those four files as approved design artifacts. Record run results in `evidence.md` and task status in `progress.md`; ordinary execution updates must not rewrite approved design merely to mark status.
- Persist every independent review result with the exact reviewed revision. Append later review rounds instead of overwriting prior evidence.
- Identify a document revision by the lowercase SHA-256 of its exact UTF-8 bytes. Record approvals separately in `reviews/approvals.md` so approval metadata does not change the reviewed revision.
- Use the layout in [assets/feature-loop-template.md](assets/feature-loop-template.md) and copy [assets/feature/](assets/feature/) when the project has no equivalent convention.

## Quick reference

| Stage | Required result before advancing |
| --- | --- |
| Ticket Hardening | Observable scope, acceptance criteria, harness, risk, boundaries, and stop conditions |
| Specify | Draft specification grounded in the hardened ticket |
| Spec Reviews A/B | Two independent `OK` verdicts |
| Plan, Tests, Tasks | Three separate, traceable execution documents |
| Docs Reviews A/B | Two independent `OK` verdicts covering all three documents |
| Docs Fix Loop | Earliest upstream gap repaired and affected review lanes rerun |
| TDD Implementation | Red → Green → Refactor evidence per behavior |
| Freeze Implementation | Authorized Git commit uniquely identifies code and execution evidence |
| Post Reviews A/B | Two independent `OK` verdicts on implementation evidence |
| PR Readiness | Accurate summary, verification status, QA ownership, and limitations |

## 1. Ticket Hardening

Read the request, ticket context, and project instructions. Produce:

- goal and non-goals;
- observable acceptance criteria;
- affected user, API, module, data, permission, integration, operations, and documentation surfaces;
- one automated or manual harness for every acceptance criterion;
- risk tier: `low`, `medium`, or `high`;
- environment boundary for each check;
- explicit stop conditions and decision owners.

Reject placeholders, unowned decisions, unverifiable criteria, or unclear authority. For high-risk work, require a security review scope, data integrity checks, rollout controls, rollback or recovery steps, and the environment where those controls will be exercised.

## 2. Specify

Create the specification at the location selected by project instructions or the closest existing convention that preserves separate artifacts. If neither exists, create `docs/features/YYYY-MM-DD-<slug>/spec.md` from [assets/feature/spec.md](assets/feature/spec.md). Include the hardened request, user-visible behavior, system boundaries, control and data flows, failure modes, acceptance criteria, verification strategy, manual QA, rollout, migration, and recovery notes.

After both specification reviews are `OK` for the same `spec.md` SHA-256, the decision owner may record `approved` for that SHA-256 in `reviews/approvals.md`. Until then the specification remains `draft`. Approval is not implied by a conversation ending or by the absence of findings.

Keep technology choices conditional on the target repository. Do not introduce a framework, service, or architectural layer merely to satisfy the template.

## 3A. Spec Review: Product

Dispatch an independent reviewer focused on user outcomes, ambiguity, hidden scope, conflicting requirements, acceptance criteria, and non-goals. Give the reviewer the hardened request, draft specification, and applicable project instructions. Do not provide the Engineering and Risk review or any expected verdict.

Persist the result in `reviews/spec-product.md` with the reviewed `spec.md` SHA-256. Append a new round after corrections; do not replace the previous result.

## 3B. Spec Review: Engineering and Risk

Dispatch a different independent reviewer focused on architecture, security-sensitive changes, data integrity, permissions, migrations, operations, testability, recovery, and project-instruction conformance. Give this reviewer the same source artifacts, without the Product review or any expected verdict.

Persist the result in `reviews/spec-engineering-risk.md` with the same reviewed `spec.md` SHA-256. Append a new round after corrections; do not replace the previous result.

If separate review contexts are unavailable, return `STOP`; a second pass in the same context is not independent.

## 4. Plan, Tests, and Tasks

Proceed only after the specification is explicitly approved. Use project-native artifact names and commands when they exist. Otherwise create separate `plan.md`, `tests.md`, and `tasks.md` files from [assets/feature/](assets/feature/). Never collapse them into `spec.md` or one combined feature record.

- The plan orders technical changes, identifies file or component boundaries, and records sequence constraints.
- The tests map every acceptance criterion and risk control to a planned harness, environment, owner, and required evidence.
- The tasks are independently reviewable units with observable definitions of done.

Record actual verification status and evidence in `evidence.md`, not in the approved `tests.md`. Record task execution status in `progress.md`, not with mutable checkboxes in the approved `tasks.md`. Use these verification statuses: `planned`, `pass`, `fail`, `blocked`, `not-run`, or a project-defined equivalent that preserves the same meaning. Record the SHA-256 and approval status of each core artifact as append-only events in `reviews/approvals.md`; the latest event for an artifact is its current state. Never infer approval from the absence of comments.

## 5A. Docs Review: Traceability

Dispatch an independent reviewer with `spec.md`, `plan.md`, `tests.md`, and `tasks.md`. Verify that every acceptance criterion and risk control maps to an ordered plan step, planned harness, environment, owner, required evidence, task, and observable definition of done. Do not provide the Engineering and Execution review or an expected verdict.

Persist the result in `reviews/docs-traceability.md` with the SHA-256 of every reviewed artifact and a separate checklist result for `plan.md`, `tests.md`, and `tasks.md`.

## 5B. Docs Review: Engineering and Execution

Dispatch a different independent reviewer with the same artifact revisions. Verify implementation ordering, file and component boundaries, testability, risk controls, recovery, scope discipline, and project-instruction conformance. Do not provide the Traceability review or an expected verdict.

Persist the result in `reviews/docs-engineering-risk.md` with the same SHA-256 values and separate checklist results for `plan.md`, `tests.md`, and `tasks.md`.

## 5C. Docs Fix Loop

Review the hardened ticket, specification, plan, tests, and tasks together. Reject missing traceability, unverified high-risk behavior, scope creep, unrelated refactors, instruction conflicts, or checks that cannot run in the named environment.

Repair the earliest artifact that contains the defect, then propagate the correction downstream. Rerun both specification review lanes whenever specification behavior or risk changes. Rerun both docs review lanes whenever `plan.md`, `tests.md`, or `tasks.md` changes. Append review rounds rather than overwriting history. The decision owner may approve each of the three documents separately only when both docs verdicts are `OK`, that document's checklist entries are `PASS`, and both reviews name the same SHA-256 set. Record each approval in `reviews/approvals.md`. If the same blocker survives two complete fix cycles, return `STOP` with the smallest decision needed from the user.

## 6. TDD Implementation

Implement each observable behavior with Red → Green → Refactor:

1. Red: write the smallest test or executable check and verify it fails for the intended missing behavior.
2. Green: write the smallest change that makes it pass.
3. Refactor: improve structure while keeping the harness green.

Follow any project-specific TDD skill or test policy. Record plan deviations in the project's decision log or `decisions.md`. Map behavior that cannot be automated to a named manual QA step, environment, and owner. Update `evidence.md` with actual results only and `progress.md` with task state. Do not change approved `tests.md` or `tasks.md` solely to record execution.

Return to an upstream gate when implementation reveals an incorrect requirement, unsafe design, missing permission, or unowned product decision.

## 7. Freeze Implementation Revision

Before post-implementation review, freeze the exact implementation, `evidence.md`, and `progress.md` in a Git commit. Use the repository's normal commit authorization and workflow; this Skill does not grant commit permission. If a commit is not authorized or cannot be created, return `STOP` before dispatching reviewers. Fixes after review create a new commit and require both post-review lanes to rerun on the new commit SHA.

## 8A. Post-Implementation Review: Conformance

Give an independent reviewer the approved artifacts, final diff, test output, verification matrix, and draft PR summary. Ask for specification conformance, acceptance-criteria coverage, and user-visible behavior review. Do not provide the Quality and Risk review.

Persist the result in `reviews/post-conformance.md` with every approved document SHA-256, the `evidence.md` and `progress.md` SHA-256 values, and the implementation Git commit SHA.

## 8B. Post-Implementation Review: Quality and Risk

Give a different independent reviewer the same evidence. Ask for code quality, maintainability, test adequacy, security, data integrity, operational safety, and project-instruction conformance. Do not provide the Conformance review.

Persist the result in `reviews/post-quality-risk.md` with the same revisions.

Fix findings, rerun affected harnesses, and rerun both review lanes when a fix changes behavior or risk. Do not claim PR readiness until both verdicts are `OK`.

## 9. PR Readiness

Prepare a PR-ready evidence package containing:

- behavior-change summary and non-goals;
- acceptance criteria with verification status;
- exact test and check commands with results;
- manual QA, preview, staging, or production-safety work with environment and owner;
- rollout and recovery notes for risky changes;
- known limitations and explicitly deferred follow-ups.

A change may be review-ready with clearly assigned `not-run` environment checks. It is not release-ready until every required release gate is complete.

## STOP conditions

Return `STOP` rather than guessing when any of these is true:

- required product, legal, security, or architecture authority is missing;
- credentials, repository access, test data, or an environment required to continue is unavailable;
- project instructions conflict or authorize incompatible actions;
- a security-sensitive or data-integrity change lacks a credible verification and recovery path;
- independent review contexts cannot be created;
- a required destructive or external mutation lacks explicit authorization;
- the same blocker remains after two complete correction cycles.

## Existing combined records

Keep completed combined feature-loop records as read-only historical evidence. For an active feature, split the current specification, plan, tests, and tasks into separate files before the next gate. Retain the old file at its original path, record the split in `decisions.md`, and run the required reviews on the new SHA-256 values. Never manufacture historical approvals or review verdicts.

## Common mistakes

| Mistake | Correction |
| --- | --- |
| Writing a plan around an ambiguous requirement | Return to Ticket Hardening or Specify |
| Letting Reviewer B see Reviewer A's conclusion | Dispatch both from the same source artifacts in separate contexts |
| Combining specification, plan, tests, and tasks in one document | Keep separate files and explicit approval states |
| Overwriting a failed review after corrections | Append a review round with exact source revisions |
| Storing approval inside the reviewed file | Record it in `reviews/approvals.md` against the file SHA-256 |
| Updating approved tests/tasks to record progress | Put results in `evidence.md` and status in `progress.md` |
| Reviewing an uncommitted final diff | Freeze an authorized Git commit or return `STOP` |
| Treating a skipped check as success | Record `not-run`, environment, and owner |
| Hiding a specification gap in an implementation note | Repair the specification and propagate the change |
| Hard-coding favorite commands or folders | Discover and prefer project instructions, skills, templates, and harnesses |
| Calling a change release-ready with pending safety checks | Report review-ready only and list the remaining release gates |

## Feedback persistence

Keep one-off corrections in the feature. Propose a narrow project-instruction, template, skill, or CI update only when the same gap appears in at least two independent changes or the user explicitly asks to make it a rule. Never persist workflow changes automatically.
