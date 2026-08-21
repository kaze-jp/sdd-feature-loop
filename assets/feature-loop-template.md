# Feature Loop Artifact Layout

Use this default only when the target project has no equivalent convention. Project instructions may select another location while preserving separate, reviewable artifacts.

Create one directory per feature:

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

Copy the corresponding files from [`assets/feature/`](feature/). Do not combine `spec.md`, `plan.md`, `tests.md`, or `tasks.md`: each artifact has its own approval state and review boundary. Keep those four approved design artifacts stable during implementation; record executed checks in `evidence.md` and task status in `progress.md`.

Review records and approval events are append-only audit evidence. Every review round identifies each source document by the SHA-256 of its exact UTF-8 bytes and uses the Gate Output Contract. Never overwrite a prior round or approval event after a fix loop. Record explicit approval separately in `reviews/approvals.md`, so approval metadata cannot change the reviewed revision.

Existing combined feature records remain read-only historical evidence. For an active feature, split the current sections into the new files before the next gate, retain the old record at its original path, record the migration in `decisions.md`, and do not invent approvals or reviews that were not actually performed.
