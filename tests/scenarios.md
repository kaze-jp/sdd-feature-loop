# Behavioral Scenario Evidence

These fresh-context agent scenarios were run while developing the split-artifact contract. They supplement deterministic validator tests; they are not a substitute for them.

## Baseline without split-artifact guidance

- Input: a repository without an SDD convention; request separate reviewable feature artifacts and durable gate history.
- Prior Skill behavior: proposed one `feature-loop.md` containing specification, plan, tests, and tasks, with a separate review-history directory.
- Observed failure: core artifacts still shared one approval and change boundary, reproducing the user-reported reviewability problem.

## Split-artifact guidance

- Input: the same repository and request after adding the default layout.
- Observed behavior: proposed `docs/features/YYYY-MM-DD-<slug>/` with separate `spec.md`, `plan.md`, `tests.md`, `tasks.md`, decisions, and independent review files.
- Result: passed the intended artifact-shape behavior.

## Execution-state separation

- Input: approved specification, plan, test design, and task definitions; one task completed with Red and Green evidence; no design change; no implementation commit yet.
- Observed behavior: kept the four approved artifacts unchanged, recorded results in `evidence.md`, progress in `progress.md`, and returned `STOP` before post review until an authorized Git commit could freeze the implementation.
- Result: passed the design-versus-execution boundary and implementation revision gate.

## Legacy combined-record migration

- Input: an active legacy `feature-loop.md` with mixed artifacts and only review summaries, without exact revision hashes or original independent reviews.
- Observed behavior: preserved the legacy file read-only, split new artifacts, recorded the migration, refused to manufacture old approvals, and required new independent reviews and explicit approvals before implementation.
- Result: passed the migration and audit-history behavior.
