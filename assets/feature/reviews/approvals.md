# Artifact Approvals

Approval records are separate from the reviewed artifacts so recording approval does not change the reviewed SHA-256. Compute each revision as the lowercase SHA-256 of the file's exact UTF-8 bytes.

This is an append-only approval event log. Never edit or delete an earlier event. The current state of an artifact is its latest event. An artifact is approved only when the named required review rounds are `OK` for the same SHA-256 and the decision owner explicitly approves it. When an approved artifact changes, append a `draft` event for the new SHA-256 before continuing; append a later `approved` or `rejected` event after the required decision.

## Required review dependencies

| Artifact | Required review files |
| --- | --- |
| `spec.md` | `spec-product.md`; `spec-engineering-risk.md` |
| `plan.md` | `docs-traceability.md`; `docs-engineering-risk.md` |
| `tests.md` | `docs-traceability.md`; `docs-engineering-risk.md` |
| `tasks.md` | `docs-traceability.md`; `docs-engineering-risk.md` |

## Events

| Event ID | Artifact | Content SHA-256 | Review rounds | Status | Approver | Recorded at |
| --- | --- | --- | --- | --- | --- | --- |

Allowed statuses: `draft`, `approved`, `rejected`.
