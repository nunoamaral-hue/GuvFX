# Candidate A rollback rehearsal — operator evidence template (BLANK)

Fill this in with **redacted evidence only** and return it to Claude for validation. See the runbook:
`CANDIDATE_A_ROLLBACK_REHEARSAL_RUNBOOK.md`.

> **DO NOT put in this file (or in chat/logs/Notion):** backup passphrase or any decryption material,
> plaintext dumps, DB credentials, or any user/trade record contents. Digests, sizes, durations,
> schema/migration names, object lists, aggregate counts, route status codes and verdicts are fine.

---

## Environment + revisions (confirm before execution)

- Operator: `____`   Date/time (UTC): `____`
- Isolated infrastructure (identifier, not prod): `____`   Free capacity (GB): `____`
- Isolation marker DB `guvfx_recovery_isolated_ok` present: `[ ] yes`
- Schedulers / trading / workers / outbound disabled; broker + prod egress blocked: `[ ] yes`
- Candidate A PR #717 head still `d6b073fe`: `[ ] yes / drift: ____`
- Production baseline still revision `9f8b0a58`: `[ ] yes / drift: ____`

## Step A — backup scope (metadata-only)

- Source database: `____`   Server version: `____`   Included schemas: `____`
- Sealed-EURUSD exclusion — objects checked (market-data/quote/candle/tick/window tables, etc.): `____`
- Result: `[ ] every sealed object absent, or holds 0 rows dated >= 2026-11-30T00:00Z`
- If exclusion could NOT be established → **BLOCKED** (stop before restore): `[ ] blocked, reason: ____`

## Step B — exact prior-image identity

- Running production container image ID: `sha256:____`
- Packet V baseline: `sha256:975e2d60a88041ea9ac98e478c49ca9941ee725ae0f6c573687c9713cddd51d8`
- Image ID loaded in isolation (before boot): `sha256:____`
- All three match / drift reconciled: `[ ] yes / notes: ____`   (mutable tag or rebuild does NOT count)

---

## Verdicts + evidence

| check | redacted evidence | verdict (pass / pending / fail / blocked) |
| --- | --- | --- |
| Backup scope (step A) | schemas: `____`; sealed-exclusion objects + counts: `____` | `____` |
| Retained encrypted backup | timestamp `____`; sha256 `____`; size `____` B; verify.sh (integrity+TOC): `____`; OFF-HOST retained: `[ ]` | `____` |
| Isolated restore | restore duration `____` s; schema baseline (backtests `____` / trading `____` / research_library absent `[ ]`); integrity counts: `____` | `____` |
| Exact-image identity (step B) | all three IDs = `975e2d60…51d8` `[ ]`; drift reconciled: `____` | `____` |
| Candidate migration | migrations applied (`0011_strategy_lab`,`0012_realised_fill_study`,`0023_tradingaccount_is_research`) `[ ]`; `check` clean `[ ]`; Study API — realised P&L `____` (exp 371.00), final equity `____` (exp 100371.00), net return `____` (exp 0.371%), max drawdown `____` (exp 305.00); research-trade excluded from live reporting `[ ]` | `____` |
| Image-only rollback | prior image ID used `____`; route statuses: `____`; redacted log scan (schema errors?): `____` | `____` |
| Snapshot fallback | recovery time `____` s; post-backup writes a restore would discard: `____` | `____` |

## Notes / blockers

`____`
