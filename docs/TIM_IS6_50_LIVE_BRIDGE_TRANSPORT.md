# TIM IS6FX #50 — live bridge transport (GFX-TIM-IS6-50-SEAL, ADR-0140)

> **STOP line.** Code + synthetic fake-bridge tests only. No merge, host provisioning, bridge rollout, live
> identity/rates read, or capture. The transport is **prepared, not wired**: the one-shot runner's
> `--source live-bridge` still raises `NotImplementedError`, so there is no CLI path to a live read. An operator
> uses it only through `run_oneshot(transport=LiveBridgeTransport(...), ...)` under a SEPARATE Sponsor-gated step
> (provisioned host, fresh UTC bounds). EURUSD forward window stays sealed.

Branch `feat/tim-is6-50-live-bridge`, stacked on #722 (`feat/tim-is6-50-sealed-runner`).

## 1. Transport (`research/market_data/tim_is6_50_live_bridge_transport.py`)

`LiveBridgeTransport` satisfies the capture library's transport contract (`account_snapshot()` +
`rates(symbol, timeframe, count, start_pos, timeout_s)`) as an authenticated, read-only HTTP client:

- **Authentication** — every request sends `X-GuvFX-Agent-Token`; a missing/blank token or base URL, or a
  non-`http(s)` URL, fails at construction. Server-side the bridge's own token check is constant-time + fail-closed.
- **Bounded paging** — `count` capped at ≤ 1000 (the bridge's cap); out-of-range `count`/`start_pos` refused
  before any request.
- **Timeouts** — an explicit positive timeout is required and passed to every request.
- **Identity echo** — rates always requested with `bind_identity=1`; the per-page identity the bridge echoes is
  verified by the capture library (the transport only transports; it never relaxes that check).
- **Fail-closed** — transport/HTTP-status/JSON-parse failures raise `LiveBridgeError`; the capture driver counts a
  failed rates page (zero tolerated by default → `TransportError`). No bar rows or prices are logged here. The
  default client **refuses HTTP redirects** (a 3xx surfaces as a non-200, so the agent token is never re-sent to a
  redirect host and a foreign host's body is never accepted) and **bounds the response body size**.

`http_get` is injectable; the default uses `urllib`.

## 2. Proofs (synthetic fake bridge, external network DISABLED)

`tests/test_tim_is6_50_live_bridge_transport.py` (13 tests). The whole suite patches `socket.socket` to raise, so
no real network is possible; every behavioural test injects a fake in-process bridge (no sockets at all), and one
test shows the DEFAULT `urllib` path needs the network and is blocked. Covered:

- **Authentication** — token sent on every request; a wrong token is rejected (401 → `LiveBridgeError`); missing
  token/url/timeout fails closed at construction.
- **Bounded paging** — `count` > 1000 and `count` 0 refused.
- **Timeouts** — the timeout is passed through; a transport timeout raises `LiveBridgeError`.
- **Identity mismatch rejection** — end-to-end through `run_oneshot`: a wrong-login bridge → `IdentityMismatchError`.
- **Metadata-only output** — end-to-end seal → receipt has no bar rows/prices; `COMPLETE`.
- **Fail-closed** — an HTTP 500 on rates → a failed page → `TransportError`; an HTTP 500 on the account snapshot →
  `LiveBridgeError`, nothing sealed; `bind_identity=1` is always requested; malformed JSON fails closed.

## 3. Intended merge order + CI rerun requirements (the stack)

Three stacked PRs; merge in order, bottom-up. The 5 required checks are **backend, frontend, governance,
market-data-foundation, research-foundation**.

1. **#721** (`cf535b83`) → `main`. Its verifier uses the old `read_payload` API, which matches main's store — self-consistent; already 5/5 green.
2. **#722** (`feat/tim-is6-50-sealed-runner`) — on #721's merge + branch deletion it **auto-retargets to `main`**; **rerun all 5 required checks** against main; then merge.
3. **This PR** (`feat/tim-is6-50-live-bridge`) — on #722's merge it **auto-retargets to `main`**; **rerun all 5 required checks** against main; then merge.

Do not merge out of order (each PR's base is the one below it). Each retarget changes the merge base, so the full
required set must rerun and be green against `main` before that PR merges.

## 4. Remaining before a live capture (unchanged; all Sponsor-gated, separate)

Wiring `--source live-bridge` to this transport behind an explicit live-read gate, provisioning the Linux runner +
service accounts, running the verifier as each real identity, evidencing the deployed registry, confirming the
bridge env, and taking **fresh** UTC bounds at run time — see `docs/TIM_IS6_50_RUNNER_AND_READ_AUTHORITY.md` and
the TIM Programme Control pre-live-capture evidence gate. **Retention UNMEASURED.**
