# TIM IS6FX #50 — dedicated read-only route (reuse + hardening proposal)

> **STOP line.** This is a reviewable **proposal + operator procedure**. It changes **nothing** on the host or
> network: no config edit, no listener/ACL/firewall change, no deployment, no retrieval. Scheduling + trading stay
> off; the prospective evaluator stays idle; the EURUSD forward window stays sealed. Any config/ACL change below is
> a **separate Sponsor-gated step**.

Goal: the **smallest dedicated read-only route** for `IS6Technologies-Live` account **#50**, with a separate
listener, explicit terminal binding, authentication, and access restricted to the approved research runner — while
**preserving the shared `:8788` route**.

## 1. A suitable account-specific bridge already EXISTS — reuse it
Read-only host inspection (`guvfx-windows-mt5` / `WIN-RD8VDS93DK7`) found a dedicated per-tenant bridge for #50,
**separate from the shared `:8788`** (which is untouched and still serving):

| Property | Observed value |
|---|---|
| Listener | **`0.0.0.0:8807`** (separate from the shared `:8788`), PID of `C:\GuvFX\tenants\50\mt5_signal_bridge.py` |
| Launcher | `C:\GuvFX\tenants\50\start_tenant_bridge.bat` (run by scheduled task `GuvFX_TenantBridgeWatchdog_50`, Ready) |
| Terminal binding | `MT5_TERMINAL_PATH=C:\GuvFX\accounts\50\terminal\terminal64.exe`, `MT5_GUARDED_ATTACH=1` (attaches to the already-running #50 terminal; never launches) |
| Auth | `GUVFX_AGENT_TOKEN` set (token required; the bridge has **no fallback** — a missing token refuses startup); value **not inspected** |
| Identity-pin | `MT5_REQUIRE_IDENTITY_PIN=1` (execution binding requires a per-request identity pin, fail-closed) |
| Access restriction | Tailscale ACL grants **`dst :8807` only from `guvfx-ubuntu` (`100.119.23.29`)** — the backend runner; no other node reaches it. Windows firewall has no `:8807`-specific rule (inbound is the tailnet-wide `Tailscale-In` allow, gated by the Tailscale ACL). |
| Transport | HTTP **over Tailscale** (WireGuard-encrypted) + token auth — the established tailnet-internal pattern |

**How to reuse it (read-only acquisition):** from the **approved research runner** (currently the backend
`guvfx-ubuntu`, which holds the `:8807` ACL grant), call `http://guvfx-windows-mt5:8807/<GET endpoint>` with the
`X-GuvFX-Agent-Token` header. Use only the **read** endpoints: `/health`, `/mt5/snapshots/account` (identity
proof), `/mt5/symbols` + symbol info (XAUUSD specs), `/mt5/snapshots/rates` (bars). The order/execution `POST`
path is never exercised. The historical tick path (`tim_is6_50_tick_runner` → `export_ticks` → `Mt5TickAdapter`)
already verifies the #50 identity (login/server/trade_mode, constant-time, discarded) **before** any read.

## 2. Gap → the smallest hardening to make it a PROVEN LIVE route (proposal; NOT applied)
The existing bridge is terminal-bound and token-authed, but it is **not yet a proven LIVE `IS6Technologies-Live`
#50 route**:
- `MT5_EXPECTED_LOGIN` and `MT5_EXPECTED_SERVER` are **empty** in `tenants\50\bridge.env.bat` (a template; the four
  placeholders were never materialised), so the bridge does **not** env-pin the expected LIVE identity for the read
  path, and the template comment frames it as the "BETA tenant's **demo** account." Whether the attached terminal
  is the genuine LIVE IS6 #50 is **UNVERIFIED**.

**Smallest proposed hardening** (a separate Sponsor-gated config step; nothing here edits the host):
1. **Materialise the LIVE identity pin** — set `MT5_EXPECTED_LOGIN=51763832` and
   `MT5_EXPECTED_SERVER=IS6Technologies-Live` in the #50 config (currently empty), so the bridge fails closed if the
   attached terminal is not LIVE #50 — defense in depth beyond the adapter's own check. Keep `MT5_GUARDED_ATTACH=1`
   and `MT5_REQUIRE_IDENTITY_PIN=1`.
2. **Restrict to the approved research runner** — confirm the Tailscale ACL grants `dst :8807` **only** from the
   approved runner's node (currently `guvfx-ubuntu`); if the TIM runner is a different host, add that one grant.
   **Do not** broaden it, and **do not** touch the `:8788` grants.
3. **Read-only usage** — the acquisition uses only the GET endpoints + token; the order `POST` path is not used.
4. **HTTPS** — **not required** for this route: it is tailnet-internal and the transport is already WireGuard-
   encrypted, with token auth. (The separate `#728` remote-bridge contract pins `https` via
   `GUVFX_BRIDGE_ALLOWED_ENDPOINT`; that is a different route and is unaffected here.)

## 3. Operator steps — prove LIVE #50 identity BEFORE requesting XAUUSD specs or data
Each step is read-only and separately Sponsor-gated; this doc runs none of them.
1. **Reachability** — from the approved runner, `GET http://guvfx-windows-mt5:8807/health` with the token → `200`
   (`/health` never takes the MT5 lock). A `401` still proves the listener serves; a timeout means the ACL has not
   granted this runner `:8807` (see §2.2).
2. **LIVE identity proof** — `GET /mt5/snapshots/account` → assert `account_login == 51763832`,
   `account_server == IS6Technologies-Live`, and the trade mode indicates **LIVE / real** (not demo). The route is
   **not** proven until this account snapshot matches the pinned LIVE #50 identity on **this** `:8807` source.
3. **LIVE #50 timestamp semantics (UNVERIFIED until evidenced on this source)** — measure the broker-server UTC
   offset **on the LIVE IS6 #50 source itself** with a RULE-11 positive + negative control, and record evidence.
   **Demo offsets do not establish Live #50** — the winter `UTC+2` is `TradersWay-Demo` only; the summer `UTC+3`
   is a different-season single observation. The adapter's `server_utc_offset_seconds` must come from **this**
   source's evidence (see `docs/TIM_IS6_50_MT5_TIMESTAMP_SEMANTICS.md`).
4. **XAUUSD specs — only after 2 + 3 pass** — `GET /mt5/symbols` + symbol info for the broker-native gold symbol;
   verify the broker-native name, price digits, tick size/value, and volume limits, then add the verified mapping
   to `VERIFIED_SYMBOLS` (`docs/TIM_IS6_50_MT5_TICK_ADAPTER.md`).
5. **Data — only after 1–4 pass (separately Sponsor-gated)** — one bounded historical batch ending **before** the
   sealed window: bars via the sealed runner, or ticks via `tim_is6_50_tick_runner --activate` with the evidenced
   offset. No scheduling, no trading, evaluator idle.

## 4. The historical tick stack (#729–#732) — one stack
This route feeds the reviewable historical tick stack (all OPEN, auto-merge OFF, bases intact; preserve the stacked
branches on any authorized merge — delete a base branch only after its dependent PR is merged or retargeted):

| PR | Head | Base | CI |
|---|---|---|---|
| #729 tick export | `e291b4a1` | `main` | run 46449245195 success |
| #730 MT5 adapter | `ddf0734b` | #729 | run 46462613741 success |
| #731 same-ms contract (intra_ms_seq) | `051b4095` | #730 | run 46471300947 success |
| #732 gated historical-only runner | `88353754` | #731 | run 46475025652 success |

Merge order: **#729 → #730 → #731 → #732**, strictly bottom-up.
