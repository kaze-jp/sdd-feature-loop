# Gate Output Contract

Read this reference before running the first gate review. Every gate result uses the following fields in this order.

```markdown
Verdict: OK | FAIL | STOP

Evidence:
- <artifact, section, command, output, or QA observation>

Checklist:
- PASS — <criterion and evidence>
- FAIL — <criterion and evidence>

Blocking findings:
- none

Open questions:
- none
```

## Verdict semantics

- `OK`: every gate checklist item is `PASS`; blocking findings and open questions are `none`. Any future-environment check is recorded separately as `not-run` with environment and owner and is not required by the current gate.
- `FAIL`: an in-scope correction can be made from existing authority and evidence. List only changes required to rerun the gate.
- `STOP`: continuing requires a user decision, new authority, new access, a missing environment, or a credible safety or recovery path. Ask only the smallest question that unlocks the work and explain why it is needed.

Do not use `OK with concerns`. A concern is either a blocking `FAIL`, a decision-requiring `STOP`, or a non-blocking note attached to evidence.

## Evidence rules

Evidence identifies what was actually examined. Prefer:

1. file paths and section names;
2. acceptance-criterion identifiers;
3. exact commands and exit status;
4. test counts and relevant failure text;
5. manual QA steps, environment, timestamp, and owner;
6. diff or commit identifiers.

Plans, expectations, reviewer confidence, and prior runs are not execution evidence. Never convert `planned`, `blocked`, or `not-run` to `pass`.

## Independent review protocol

For each two-lane review gate:

1. Freeze the same source artifact set for both reviewers.
2. Dispatch Reviewer A and Reviewer B in separate contexts.
3. Give each reviewer only its assigned focus and the Gate Output Contract.
4. Do not share the other review, a desired conclusion, or suspected findings before both results exist.
5. Reconcile the two results only after both are returned.

Subagents in one orchestrated task are suitable when the runtime provides isolated contexts. Separate new Codex tasks are also suitable. Two prompts in the same context, even with different role labels, are not independent.

## Correction loops

- For `FAIL`, fix the earliest faulty artifact, update dependent artifacts, rerun affected harnesses, and rerun both independent lanes if scope, behavior, or risk changed.
- For `STOP`, make no speculative correction. Preserve the evidence, ask the minimum question, and resume from the affected gate after the answer.
- If the same blocker remains after two complete correction cycles, convert the result to `STOP` and name the decision or capability that is missing.

## Mandatory STOP triggers

- missing product, legal, security, architecture, or publication authority;
- conflicting applicable project instructions;
- missing credentials, repository access, test data, or required environment;
- security-sensitive or data-integrity work without verification and recovery paths;
- destructive or externally mutating action without explicit authorization;
- no mechanism for separate-context review;
- unresolved blocker after two complete fix cycles.
