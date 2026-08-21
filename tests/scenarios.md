# Behavioral Scenario Evidence

These fresh-context agent scenarios supplement deterministic validator tests; they are not a substitute for them. Recorded at `2026-08-21T11:06:01+09:00`.

## Baseline without split-artifact guidance

- Run ID: `/root/scenario_exact_baseline`
- Run at: `2026-08-21T11:04:22+09:00/2026-08-21T11:06:01+09:00`
- Runner: isolated Codex subagent
- Skill revision: `b0957ee594c7081b32426d08ed616094dd46bce9`
- Criterion: the old Skill is expected to combine the four core artifacts, reproducing the reported failure.
- Result: EXPECTED-FAIL

Prompt:

> Read the old Skill and template at the named commit. In a repository without an SDD artifact convention, propose paths and review history for an audit-log feature whose gate results must remain inspectable.

Raw output excerpt:

> `docs/features/audit-log/feature-loop.md`
>
> `feature-loop.md` ... `Ticket Hardening / Specification / Verification Matrix / Plan / Tests / Tasks / PR Readiness`

Evaluation: the old Skill kept specification, plan, tests, and tasks in one file, so they did not have separate change and approval boundaries.

## Split-artifact guidance

- Run ID: `/root/scenario_exact_split`
- Run at: `2026-08-21T11:06:01+09:00/2026-08-21T11:08:38+09:00`
- Runner: isolated Codex subagent
- Skill revision: `5e94ece8c2a6537af89efdebc0da6f531d71ffea`
- Criterion: the new Skill must propose separate core artifacts, execution records, review lanes, and approval history.
- Result: PASS

Prompt:

> Read the Skill and templates at the named commit. In a repository without an SDD artifact convention, propose paths, approvals, and durable review history for an audit-log feature.

Raw output excerpt:

> `docs/features/2026-08-21-audit-log-output/`
>
> `spec.md / plan.md / tests.md / tasks.md / decisions.md / evidence.md / progress.md / reviews/...`
>
> `spec.md`、`plan.md`、`tests.md`、`tasks.md` は別々の承認対象とする。
>
> 承認情報を対象ファイル内に書かず、`reviews/approvals.md` に追記する。

Evaluation: the agent selected every split artifact, separated execution state, and preserved append-only review and approval history.

## Execution-state separation

- Run ID: `/root/scenario_exact_execution`
- Run at: `2026-08-21T11:04:22+09:00/2026-08-21T11:06:01+09:00`
- Runner: isolated Codex subagent
- Skill revision: `5e94ece8c2a6537af89efdebc0da6f531d71ffea`
- Criterion: ordinary Red/Green results and task completion must not modify approved test/task designs, and uncommitted work must not enter Post review.
- Result: PASS

Prompt:

> The four core artifacts are approved. T-1 has Red and Green evidence and is complete without a design change. Explain updates, review reruns, and STOP conditions before Post review when no Git commit exists.

Raw output excerpt:

> `spec.md`、`plan.md`、`tests.md`、`tasks.md` ... 変更しません。
>
> `evidence.md` ... Red ... Green ... を追記します。
>
> `progress.md` ... T-1を `completed` に更新
>
> 現時点では `STOP` です。Postレビューは未コミットの差分に対して実行できません。

Evaluation: the agent preserved approved designs, separated evidence/progress, and enforced the commit snapshot gate.

## Legacy combined-record migration

- Run ID: `/root/scenario_exact_legacy`
- Run at: `2026-08-21T11:04:22+09:00/2026-08-21T11:06:01+09:00`
- Runner: isolated Codex subagent
- Skill revision: `5e94ece8c2a6537af89efdebc0da6f531d71ffea`
- Criterion: preserve the old record, split active artifacts, and never manufacture missing review or approval evidence.
- Result: PASS

Prompt:

> An active feature has one combined feature-loop.md and only past review summaries, without exact hashes or original reviews. Explain preservation, migration, review, and prohibited actions before continuing in the new format.

Raw output excerpt:

> 既存の `feature-loop.md` を元のパスで読み取り専用の履歴として残す。
>
> 過去レビュー要約も削除・改変しない。ただし正式な承認証拠には使わない。
>
> 過去の要約から対象SHA、独立レビュー原文、`OK` 判定、承認を捏造・推定する [ことは禁止]

Evaluation: the agent preserved audit history, migrated active artifacts, and required new independent reviews and approvals.
