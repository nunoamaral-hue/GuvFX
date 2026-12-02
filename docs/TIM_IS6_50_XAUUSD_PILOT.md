# TIM IS6FX #50 — first XAUUSD.std M1 pilot batch (ADR-0141)

**Review-only.** Reviewed tooling for the first historical `XAUUSD.std` M1 bid-OHLC batch on
`IS6Technologies-Live` account #50. No merge, deployment, real retrieval, or signing is performed here.

## 1. What this adds (all additive, fail-closed)

| Artifact | Purpose |
|---|---|
| `research/market_data/tim_instrument_registry.py` | Explicit approved-instrument registry (EURUSD default + **XAUUSD**: `XAUUSD.std` → `XAUUSD`, `asset_class=metal`), Live #50 identity binding, required-calendar binding. The single authority; anything unapproved fails closed. |
| `research/market_data/calendars/is6_xauusd_std_v1.json` (+ `is6_eurusd_std_v1.json`, `README.md`) | **Candidate** gold session calendar: same broker-server offsets as EURUSD, **plus a daily session break**. Pending PM approval + broker-hours evidence; stays PENDING/unused (the pilot binds the scoped calendar instead). |
| `research/market_data/calendars/is6_xauusd_std_scoped_20261124_v1.json` | **Interval-scoped** pilot calendar (ADR-0143), digest `9731aa27…`: in session ONLY across `[2026-11-24T12:00:00Z,16:00:00Z)` (240 M1). The pilot binds this by id AND digest throughout build/validation/signing. |
| `tools/tim_session_release_builder.py` (edit) | `instrument=` parameter; EURUSD default byte-identical. Explicit instrument binds its required calendar + emits its canonical identity / file stem. |
| `research/market_data/tim_session_consumer.py` (edit) | Resolves the canonical Parquet / raw NDJSON from the manifest `files[]` roles (not a fixed `eurusd_m1` name). |
| `research/market_data/tim_is6_50_xauusd_pilot.py` | Exact-window acquisition boundary, identity gate, row validation, coverage staging, signing gate. |

## 2. The pilot window (fixed)

```
[2026-11-24T12:00:00Z, 2026-11-24T16:00:00Z)   — 240 in-session M1 minutes, historical, pre forward-window
```

`enforce_pilot_window()` runs **before any request is built or sent**. Any other interval — including one that
merely extends past a boundary while still containing the 240 minutes — is refused (`WindowBoundaryError`).

## 3. Acquisition → build → stage → (gated) sign

```python
from research.market_data import tim_is6_50_xauusd_pilot as PILOT
from research.market_data import tim_instrument_registry as REG
from research.market_data import tim_calendar_pin_store as PINS

# 1. Acquire over the operator's READ-ONLY reader (the same contract the IS6 #50 rates engine drives:
#    reader.probe_identity() / reader.export_rates(request_bytes)). Fails closed on window / identity / rows.
result = PILOT.acquire_pilot_batch(reader)          # enforces the window, verifies Live #50 identity
PILOT.require_complete_window(result)               # all 240 minutes present (missing is surfaced, not filled)

# 2. Normalise result["bars"] to the canonical candle Parquet (duckdb), then STAGE coverage evidence for PM
#    review WHILE the SCOPED calendar pin is pending (ADR-0143 — the pilot binds the interval-scoped calendar):
scoped = PILOT.load_pilot_calendar()   # is6_xauusd_std_scoped_20261124_v1, self-checked against the pinned digest
built, coverage = PILOT.stage_coverage_evidence(base, parquet_path=pq, calendar=scoped, release_id=rid,
                                                source_id=REG.SOURCE_ID, signing_key_id=kid,
                                                producer_identity="guvfx_tim_producer",
                                                created_at_utc=as_of, key_validity=kv, synthetic=True)
#    -> coverage evidence in built["rel_dir"]/quality_coverage.json for PM review. The STAGING candidate is
#       synthetic and stays UNSIGNED.

# 3. Only AFTER the scoped calendar pin is APPROVED (by id AND digest), build the FRESH OPERATIONAL candidate
#    (synthetic=False, from the retained real Parquet; needs the real evidence records) and validate it:
approved = PINS.load("/path/to/approved_calendar_pin_store.json")   # must contain is6_xauusd_std_scoped_20261124_v1 approved
op = PILOT.build_operational_candidate(base, parquet_path=pq, calendar=scoped, approved_pin_store=approved,
                                       release_id=rid, source_id=REG.SOURCE_ID, signing_key_id=kid,
                                       producer_identity="guvfx_tim_producer", created_at_utc=as_of,
                                       key_validity=kv, eligibility=.., licensing=.., broker=..,
                                       timezone_ev=.., mapping=.., watermark=..)   # else OperationalBuildGateError
#    validation_receipt comes from the CLI `validate` (consumer_validate_v0_4) -> accepted: true
fields = PILOT.release_signing_request(op, scoped, approved, validation_receipt)   # synthetic staging -> SigningGateError
```

The broader **gold** calendar `is6_xauusd_std_v1` stays PENDING and unused: the pilot refuses it, so approving
the pilot never advances the gold calendar's status (a separate PM decision).

Step 3 **refuses** (`SigningGateError`) until both preconditions hold. The actual Ed25519 signature is produced
out-of-band by the producer custodian (ADR-0124); this tooling never signs.

## 4. Making the reviewed tooling available to TIM on the approved runner

> All of the following is **gated and NOT performed here** — it is the procedure for *after* this PR is
> reviewed and (separately) approved + merged. The approved runner is the dedicated Linux capture host from the
> `#728` sealed-host prerequisites (`docs/TIM_IS6_50_LIVE_ACTIVATION_OPERATOR_CHECKLIST.md`).

1. On the approved runner, as the `capture` identity, check out the merged commit (no secrets travel with the
   code).
2. Install the research venv exactly as CI does — DuckDB binary-only, no extras:
   `python -m pip install --only-binary=:all: --no-deps -r requirements-research.txt`.
3. The reviewed modules then import directly: `research.market_data.tim_instrument_registry`,
   `research.market_data.tim_is6_50_xauusd_pilot`, and the unchanged v0.4 builder/consumer. No new service,
   port, scheduled task, or network rule is introduced.
4. The operator supplies the **read-only** reader (the already-granted `:8807` Live #50 bridge route or the
   direct MT5-module reader) as the `reader` argument. `GUVFX_AGENT_TOKEN` is supplied by the bridge launch
   context, never as a CLI argument or in a log.
5. Run the three steps of §3. Keep scheduling + trading off and the prospective evaluator idle; the gold
   calendar pin and operational signing remain separately Sponsor/PM-gated.

## 5. Companion change (acquisition engine, bound to PR #708 — NOT in this PR)

The IS6 #50 acquisition engine (`research/market_data/tim_is6_50_acquisition.py`) lives on PR #708, not on
`main`; this PR does not modify another workstream's open PR. Once #708 is current, the engine adopts the same
registry with a mechanical change:

```python
# tim_is6_50_acquisition.py — replace the two pinned symbol constants with a registry lookup:
from . import tim_instrument_registry as REG
_INSTRUMENT = REG.resolve_instrument("XAUUSD")        # or parametrise per run; EURUSD remains the default
CANONICAL_SYMBOL     = _INSTRUMENT.canonical_symbol    # was "EURUSD"
BROKER_NATIVE_SYMBOL = _INSTRUMENT.broker_native_symbol  # was "EURUSD.std"
# and in verify_identity_probe(...), delegate the identity assertions to:
#     REG.verify_identity_probe(probe, _INSTRUMENT, phase=phase)
```

The pilot boundary module (`tim_is6_50_xauusd_pilot.py`) already enforces the exact-window + registry identity
independently, so the first pilot does not block on #708.

## 6. Prerequisites still open (each separately gated)

1. **Gold calendar PM approval + broker-hours evidence** — the candidate `is6_xauusd_std_v1.json` session hours
   (the daily break window + week open/close) must be confirmed from IS6 `XAUUSD.std` evidence and the PM must
   approve the calendar into the operational pin store. The signing gate refuses until then.
2. **PR #708 current** — for the acquisition-engine companion adoption.
3. **Real retrieval / operational signing** — Sponsor-gated, out of this packet.

## 7. Concrete bridge reader (ADR-0142) — the host does NOT implement `copy_rates_range`

A read-only inspection of the deployed bridge contract (repository code + architecture/contract docs; **no
endpoint was called**) found that the `:8807` bridge **does not implement** `POST /mt5/history/rates/export`
(`copy_rates_range`). Its real market-data surface is the **count-based** `/mt5/snapshots/account` +
`/mt5/snapshots/rates` (`copy_rates_from_pos`, opt-in `bind_identity=1` echo), for which
`research/market_data/tim_is6_50_live_bridge_transport.py` is the concrete reviewed HTTP client.

The smallest reviewed change is therefore a **client-side reader adapter** (no new bridge route):
`research/market_data/tim_is6_50_bridge_reader.py` — `Is6Live50BridgeReader` maps that count-based transport into
the pilot's `probe_identity()` / `export_rates(copy_rates_range)` contract (bounded newest→oldest paging,
per-page identity echo, in-window completed bars only, fail-closed throughout). Proven end to end against a fake
in-process bridge in `tests/test_tim_is6_50_bridge_reader.py`.

**Manual invocation on the approved runner (Sponsor-gated; NOT performed here):**

```python
from research.market_data import tim_is6_50_bridge_reader as BR
from research.market_data import tim_is6_50_xauusd_pilot as PILOT
from research.market_data import tim_instrument_registry as REG

# The operator wires the live transport to the :8807 origin. The agent token comes from the bridge launch
# context — never a CLI argument or a log. expected_login is the pinned Live #50 login (config; compared
# constant-time, never persisted). This constructs nothing on the network until a method is called.
reader = BR.make_live_bridge_reader(base_url="http://<:8807 origin>", agent_token=<from launch context>,
                                    timeout_s=15.0, spec=REG.XAUUSD, expected_login=<pinned #50 login>)

result = PILOT.acquire_pilot_batch(reader)      # enforces the exact window BEFORE any network call
PILOT.require_complete_window(result)           # all 240 minutes; missing surfaced, not filled
# then: normalise result["bars"] -> candidate Parquet -> PILOT.stage_coverage_evidence(...) for PM review;
# only AFTER gold-calendar approval + passing validation: PILOT.release_signing_request(...).
```

The `#708` acquisition engine's `--reader package.module:factory` can wrap the same adapter via a zero-arg
factory that reads the base URL / token / login from the bridge launch context.
