# Candidate A — operator-led backup, isolated restore & rollback rehearsal runbook

**Status:** prepared by Claude for the **authorized operator** to execute on **approved isolated
infrastructure** (TIM Programme Control Packets V/W). The operator handles the backup, the secret, and
the real-data restore; Claude only validates **redacted** evidence afterward. **Not a deployment** —
no prod migration, restart, flag change, broker collection, or order execution.

> The automated approval review in Packet U denied Claude running the real-data restore
> (sensitive-data exposure). **Do not** route that step back through Claude or any other tool/location.

---

## 0. Pinned facts (read-only, confirmed 2026-11-29)

| Item | Value |
| --- | --- |
| Candidate A PR | **#717**, branch `candidate/tim-scoped-9f8b0a58`, head **`d6b073fe`** (base `base/prod-9f8b0a58`), CI **5/5 green** |
| Candidate migrations (the ONLY ones it adds) | `backtests/0011_strategy_lab`, `backtests/0012_realised_fill_study`, `trading/0023_tradingaccount_is_research` |
| Production baseline | guvfx-app HEAD **`9f8b0a58`**; source DB ≈ **11.1 GB** (PG 15.15, db `guvfx`) |
| **Exact prior backend image (immutable binary)** | **`sha256:975e2d60a88041ea9ac98e478c49ca9941ee725ae0f6c573687c9713cddd51d8`** (on the prod host as `guvfx-prod-guvfx-backend:latest`; `RepoDigests` empty ⇒ local binary, never pushed) |
| Sealed-EURUSD exclusion | `research_library` (where `sealed_window` lives) is **absent** from prod@`9f8b0a58` and the window `[2026-11-30T00:00Z, 2026-12-19T00:00Z)` is forward-dated. **This is necessary but NOT sufficient** — the operator must positively establish full exclusion at execution time (§2.0). |

**Before relying on this runbook:** re-confirm #717 is still `d6b073fe` and prod is still `9f8b0a58` /
image `975e2d60…`. If either changed, reconcile the new baseline first.

---

## 1. Rehearsal environment prerequisites (operator confirms BEFORE any backend boots)

1. **Approved isolated infrastructure** — NOT the production host/stack. Confirm:
   - **Capacity:** ≥ ~30 GB free (restore ≈ 11 GB per copy; two restored copies + images).
   - **Database isolation:** a dedicated PG 15 cluster that production structurally lacks the
     recovery marker DB `guvfx_recovery_isolated_ok` on — plant it (`createdb guvfx_recovery_isolated_ok`)
     so `ops/recovery/restore.sh` can positively verify isolation (it fails closed otherwise).
   - **Access controls:** restore role is **non-superuser and owns** the target DB; target DB is
     listed in `GUVFX_RECOVERY_ALLOWED_TARGET_DB`; it is not an admin/template/production DB.
2. **Disable, in the rehearsal environment, before booting any backend:** schedulers, trading,
   workers, and all outbound integrations. Concretely: boot backends only as one-shot
   `manage.py` / short-lived processes — **do not** start Celery/cron/worker/listener services, and
   **do not** pass any `*_ENABLED`/execution/arming flags. Block egress to brokers and to any
   production service (no `--network` to the prod compose network; firewall/offline the isolated host).
3. **Sealed EURUSD:** must be **positively excluded** (§2.0). If exclusion cannot be established,
   **STOP and mark the rehearsal BLOCKED before restoring** — do not restore sealed artifacts.

---

## 2.0 Operator verification step A — backup scope + sealed-EURUSD exclusion

Two **separate** sub-steps: a metadata **inventory** (what *could* hold sealed data) and a read-only
**aggregate data check** (whether any *does*). Absence of Research Library tables alone does **NOT**
establish exclusion. Claude documents these; the **operator** runs them read-only.

### A1 — Metadata inventory (read-only; catalogs + mounts, never row contents)

- **Source identity + scope:** confirm the exact source database (`guvfx`), server version, the
  **included schemas** (expected: `public` only), and that the dump is a full logical dump of that DB
  (no unexpected additional databases/schemas). Capture `db_size`, dump size, artifact digest.
- **Isolated target:** restore target is the isolated cluster (marker DB present), a fresh empty DB,
  owned by a non-superuser, allowlisted — not production.
- **Inventory every object that could contain sealed EURUSD records** — enumerate from the catalogs
  (and the `pg_restore --list` TOC) the **schemas, tables, and partitions** that hold EURUSD-scoped
  time-series or event rows: e.g. trade/deal tables, equity/snapshot tables, and any market-data /
  quote / candle / tick / bar / window-scoped tables (whether or not `research_library` is present).
  Also inventory **external data mounts** (files/Parquet/object-store paths) that could carry sealed
  EURUSD artifacts. Record the object list.

### A2 — Aggregate sealed-window data check (operator-run, read-only)

Run against **the backup's consistent source snapshot** (e.g. a repeatable-read transaction taken with
the backup) **or an equivalent scope tied to the exact backup** (e.g. the restored copy before it is
used). For **each** inventoried source, using the **reviewed EURUSD symbol mappings** (all broker
spellings that map to EURUSD, not one literal) and **that source's documented timestamp semantics**
(e.g. broker deal time = UTC+3; bar time = bar-open vs bar-close; tick time), count records against the
**exact half-open UTC interval**:

```
event time >= 2026-11-30T00:00:00Z   AND   event time < 2026-12-19T00:00:00Z
```

- **Point-in-time records** (trades, deals, ticks, equity points): the event timestamp (normalised to
  UTC per its source) falls in `[2026-11-30T00:00Z, 2026-12-19T00:00Z)`.
- **Interval / bar records:** the record **overlaps** the sealed interval —
  `record_start < 2026-12-19T00:00Z` **AND** `record_end > 2026-11-30T00:00Z` (a point record is the
  degenerate case). Use the bar's documented start/end, not a single column.
- **External mounts:** confirm any inventoried external sealed artifacts are **outside the backup and
  restore scope** and are **not mounted** into the rehearsal environment.

Emit, per source and in aggregate, one of **ZERO / NONZERO / UNVERIFIED** (an aggregate `count(*)`, not
rows). **ZERO** across every source (and no sealed external mount) establishes exclusion. **NONZERO**
(sealed records present) or **UNVERIFIED** (a source could not be checked — unknown mapping/semantics,
unreadable object, or an external mount that cannot be ruled out) ⇒ **BLOCKED before restore.**

**Return only redacted evidence:** backup reference, the logical scope checked (schemas/objects + the
symbol-mapping set used), the UTC bounds, and the per-source + aggregate **ZERO / NONZERO / UNVERIFIED**
verdict. **No rows, prices, event timestamps, trade IDs, credentials, or record contents.**

---

## 2. Create & retain a recoverable backup (operator secret)

Use the established procedure with an **operator-managed passphrase from the approved secret store**
(never a throwaway; never printed). pg_dump MAJOR must equal the server major (15).

```bash
export GUVFX_RECOVERY_TARGET_CLASS=production GUVFX_RECOVERY_ALLOW_PRODUCTION=1
export GUVFX_BACKUP_PASSPHRASE_FILE=/path/in/secret/store   # operator secret; NOT echoed
ops/recovery/backup.sh --out /approved/restricted/storage --label predeploy \
  --execute --i-understand-production
ops/recovery/verify.sh --meta /approved/restricted/storage/guvfx_predeploy_*.meta.json
```

- **Retain** the encrypted artifact + `.meta.json` in approved restricted storage, recoverable by an
  authorized operator **after this session** (copy OFF-HOST per the tool's Gate-D note).
- **Keep OUT of chat/logs/Notion:** the passphrase, any decryption material, any plaintext dump, and
  all user/trade record contents.
- **Redacted evidence:** backup timestamp, artifact **sha256 digest**, **size**, `verify.sh` result.
  *(Reference from Packet U's procedure run: 73 s → ~689 MB encrypted artifact from the ~11.1 GB DB.)*

---

## 3. Restore into a fresh isolated database (verified restore, not just a checksum)

```bash
createdb restore_baseline
export PGDATABASE=restore_baseline GUVFX_RECOVERY_ALLOWED_TARGET_DB=restore_baseline
ops/recovery/restore.sh --meta /approved/restricted/storage/guvfx_predeploy_*.meta.json          # dry-run
ops/recovery/restore.sh --meta /approved/restricted/storage/guvfx_predeploy_*.meta.json --execute # restore
```

- **Preserve `restore_baseline` UNCHANGED** as the pre-migration baseline for §4(d).
- **Scoped integrity + schema checks** (counts only, **no row contents**): table count; a few key
  table row-counts; **migration baseline must match prod** — `backtests` ≤ `0010`, `trading` ≤ `0022`,
  and **no `research_library`**. Run the baseline migration check with the **prior image** (§4a style).
- **Redacted evidence:** restore duration, schema baseline (migration heads), integrity counts.

---

## 4. Rollback proof — use the EXACT prior image binary (a rebuild is separate evidence)

### Operator verification step B — exact prior-image identity (before booting it)

- **Reconcile drift:** read the **running production container's immutable image ID**
  (`docker inspect guvfx-backend --format '{{.Image}}'`) and compare to the Packet V baseline
  **`sha256:975e2d60…51d8`** (prod revision `9f8b0a58`). If it differs, **production has drifted** —
  reconcile the new baseline (and whether Candidate A still applies) before proceeding.
- **Transfer the binary, verify its ID in isolation:** move the exact image as a **binary**
  (`docker save sha256:975e2d60…51d8 | (ssh isolated) docker load`). On the isolated host, confirm the
  **loaded image ID equals `sha256:975e2d60…51d8` before booting it**. A **mutable tag** (e.g.
  `:latest`) or a **source rebuild** at the same revision does **NOT** establish exact-image rollback —
  only the matching immutable ID does.

### Tests

**(a) Baseline — prior image vs restored baseline.** Boot the prior image against `restore_baseline`
(one-shot, no workers/flags) and run representative supported GET routes (e.g. `/api/` → 401 when
unauth = healthy; a portfolio/summary route behind auth). Record route statuses; scan logs (redacted)
for schema errors. **None expected.**

**(b) Candidate migration — on a SEPARATE restored copy.**
```bash
createdb restore_candidate   # second restore of the SAME artifact, or `createdb ... --template restore_baseline`
#   manage.py migrate backtests 0012   # applies 0011_strategy_lab + 0012_realised_fill_study
#   manage.py migrate trading 0023
```
With the **Candidate A** image (`d6b073fe`): verify startup (`manage.py check`), then a **synthetic**
Study API submit + reload and research-trade exclusion from live reporting. **Expected fixture
results:** **+371.00 realised P&L, 100371.00 final equity, 0.371% net return (pre-round), 305.00 max
drawdown.** (Synthetic fixture only — no live-account records.)

**(c) Image-only rollback — exact prior image vs the Candidate-A-migrated copy.** Boot the **exact
prior image** (verified ID, §4 step B) against `restore_candidate` (now migrated). Repeat §4(a) route
checks; inspect redacted logs for schema errors. Additive migrations ⇒ the prior image should boot and
serve with **no pending migrations and no data loss**. Record **PASS/FAIL**.

**(d) Snapshot fallback.** Restore the **retained pre-migration backup** into a fresh DB
(`restore_fallback`) and boot the **prior image** against it. Record **recovery time** and **which
post-backup writes a restore would discard** (everything written after the backup timestamp).

---

## 5. Redacted evidence to return to Claude (for validation)

Return ONLY redacted evidence (no secrets, no plaintext, no record contents). Separate verdicts:

| check | evidence | verdict |
| --- | --- | --- |
| Backup scope (step A) | source db + schemas, isolated target, **sealed-EURUSD exclusion result** (objects checked + counts), digests, timing | pass/pending/fail/**blocked** |
| Retained encrypted backup | timestamp, sha256 digest, size, verify.sh (integrity+TOC), OFF-HOST retention confirmed | pass/pending/fail |
| Isolated restore | restore duration, schema baseline (backtests≤0010/trading≤0022/no research_library), integrity counts | pass/pending/fail |
| Exact-image identity (step B) | running-prod ID vs baseline vs loaded-in-isolation ID (all `975e2d60…51d8`), drift reconciled | pass/pending/fail |
| Candidate migration | migrations applied (the 3), `check` clean, Study API 371.00/100371.00/0.371%/305.00 | pass/pending/fail |
| Image-only rollback | exact prior image ID used, route statuses, redacted log scan = no schema errors | pass/pending/fail |
| Snapshot fallback | elapsed recovery time, post-backup writes that a restore discards | pass/pending/fail |

Claude will reconcile these against #717 `d6b073fe` and record the verdicts in TIM Programme Control.

---

## 6. Safety invariants (throughout)

No deployment, merge, production migration, restart, runtime flag change, broker collection, or order
execution. Scheduling off. EURUSD forward window `[2026-11-30T00:00Z, 2026-12-19T00:00Z)` sealed.
`#711` provisioning out of scope. Do not retry the previously denied real-data restore through Claude.
