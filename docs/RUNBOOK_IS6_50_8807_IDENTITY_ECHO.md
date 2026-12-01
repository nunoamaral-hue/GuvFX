# Operator runbook — add the read-only per-page identity echo to the Live #50 `:8807` bridge only

- **Status: PREPARED — review-only. NOT executed.** This document changes nothing. No host change, service
  restart, or market-data request is performed by preparing it.
- **Scope: the dedicated Live #50 bridge instance on `:8807` ONLY.** The shared OHLC bridge on `:8788` and all
  of its consumers are **left untouched** — do not edit, restart, reconfigure, or probe `:8788` except the
  read-only health check in §9. Every bridge in this estate runs the *same* `scripts/mt5_signal_bridge.py`
  source as a **separate per-path on-disk copy** (e.g. `C:\GuvFX\node2\…` on `:8789`, per-slot
  `C:\GuvFX\tenants\<id>\…`), some carrying host-local edits — so correctly identifying the `:8807` copy is a
  hard precondition (§2a), and a whole-file replace is **not** a safe default (§6).
- **Two separate authorizations are required (neither performed here):** (i) **read-only** production host
  access for the §2/§2a comparison and the §8/§9 verification reads; (ii) a **distinct explicit Sponsor GO**
  for the mutating steps §5–§7 (§4). The agent never touches the host; a human operator performs every host
  step.
- **Pinned repository revision:** `main` = `4f184de18e390ff2ba6d9d73bde6b78b43cfe832`.
- **Goal:** make `GET /mt5/snapshots/rates?...&bind_identity=1` on the `:8807` instance return the per-page
  identity fields (`account_login`, `account_server`, `trade_mode`) alongside the echoed `symbol`/`timeframe`,
  so a governed caller (the TIM bridge reader, ADR-0142) can bind each rates page to the verified Live #50
  terminal. Without `bind_identity=1` the response stays byte-for-byte unchanged.

## 1. The smallest verified artifact (the patch)

The identity echo already exists in the reviewed repository, merged as a **Part-1 safeguard (Amber,
packet-authorized, NOT rolled out)**. The smallest artifact that adds it is the
`scripts/mt5_signal_bridge.py` portion of commit **`7fa7cb3d`** (GFX-TIM-IS6-50-SEAL) — **+36 / −3, one file**
(git numstat), additive and behaviour-preserving. CI (`tests/test_mt5_bridge_rates_identity_echo.py`,
governance job) verifies the echo fields, the `parse_bind_identity` parsing, and the **default-off
byte-identical** contract; the `account_identity_unavailable` **fail-closed** branch is **review-verified**
(the cited test does not drive it). File `sha256`: pre-echo baseline (`7fa7cb3d^`) =
`09d805a3c2ecf7f8ab502fe422dc52ec3f7ae510632d7ade3245424e495ec7f7`; with the echo (`4f184de1`) =
`2e252f8b7ca3f310333525621aa238ae04336bf19ef18d3eef35c40ea1f0e906`.

**Apply the literal commit `7fa7cb3d` `scripts/mt5_signal_bridge.py` hunk** — the block below is an
**illustrative summary**, not a hand-retyped patch to paste:

```diff
@@ fetch_ohlc_rates section @@
+def build_rates_identity_echo(account_info) -> Dict[str, Any]:
+    """Read-only identity echo for GET /mt5/snapshots/rates?bind_identity=1 (GFX-TIM-IS6-50-SEAL safeguard)."""
+    return {
+        "account_login": str(getattr(account_info, "login", "") or ""),
+        "account_server": str(getattr(account_info, "server", "") or ""),
+        "trade_mode": getattr(account_info, "trade_mode", None),
+    }
+
+def parse_bind_identity(params: Dict) -> bool:
+    """True iff the rates request opted into the read-only identity echo (bind_identity in {1,true,yes})."""
+    raw = str(params.get("bind_identity", ["0"])[0]).strip().lower()
+    return raw in ("1", "true", "yes")
+
 def fetch_ohlc_rates(symbol, timeframe, count, start_pos=0, bind_identity=False):
     ...
-        return {"ok": True, "symbol": symbol, "timeframe": timeframe, "count": len(data), "data": data}
+        response = {"ok": True, "symbol": symbol, "timeframe": timeframe, "count": len(data), "data": data}
+        if bind_identity:
+            acc = mt5.account_info()
+            if acc is None:
+                return {"ok": False, "error": "account_identity_unavailable"}  # fail closed
+            response.update(build_rates_identity_echo(acc))
+        return response

@@ class OHLCRequestHandler(BaseHTTPRequestHandler): do_GET rates handler @@
+        bind_identity = parse_bind_identity(params)
         ...
-        result = fetch_ohlc_rates(symbol, timeframe, count, start_pos)
+        result = fetch_ohlc_rates(symbol, timeframe, count, start_pos, bind_identity=bind_identity)
```

Properties (why it is safe): opt-in (default off → byte-identical), read-only (adds **nothing executable**),
fails closed if the account identity cannot be read, and touches no auth, order, trading, terminal, or
network-binding code.

## 2. Compare the deployed `:8807` revision with the reviewed implementation (metadata-only)

The agent cannot see the host (production access is Sponsor-gated), so the operator performs the comparison and
records **metadata only** (paths, hashes, env var **names** — never token/credential values):

1. Identify the `:8807` instance's bridge script path and its service / scheduled-task name (its supported
   launch mechanism). Record `sha256` of the deployed script and, if available, its git revision / build tag.
2. Grep the deployed script for the four markers: `def build_rates_identity_echo`, `def parse_bind_identity`,
   `bind_identity: bool = False` in `fetch_ohlc_rates`, and `bind_identity=bind_identity` in the `do_GET` rates
   handler.
3. **Decision:**
   - **All four present** → the instance already has the echo; **skip §5–§7 (no change)** and go straight to
     the §8 verification to prove it (the comparison alone does not prove the *running* build serves it).
   - **Any absent** → the deployed build predates `7fa7cb3d` (expected: the safeguard was "NOT rolled out"); a
     patch is required — continue to §4.

Record the comparison result as: `{deployed_sha256, deployed_revision_or_"unknown", echo_markers_present: 0..4,
baseline_match: (deployed_sha256 == 09d805a3…), decision: PATCH|ALREADY_PRESENT}`.

## 2a. Confirm the `:8807` instance is DEDICATED (hard precondition, before any change)

Because every bridge runs the same source as a separate per-path copy, a misidentified or shared path would
let §6 edit another instance's on-disk code and §7 restart the wrong service. **Before §5**, positively confirm
— and STOP + report if any check fails or is ambiguous:

1. The `:8807` copy's **script path and directory are unique to this instance** and are **NOT identical** to
   the `:8788` instance's path/dir (or any other instance's).
2. Its launch config / env sets `HTTP_SERVER_PORT=8807`, and the **process actually LISTENING on `:8807`** is
   the one started from that path/service (match PID ↔ listening port ↔ script path).
3. Its **service / scheduled-task is distinct** from the `:8788` service and from every other instance's.
4. Record the `:8807` instance's **agent-token env-var NAME and source file** (e.g. which `*.tokens.bat` /
   env file — **values never copied**), and note whether that token is **dedicated to `:8807`** or **shared**
   with `:8788` (token sharing across instances is a documented reality here). Use the correct per-instance
   token for every read in §8/§9.

Only once path, directory, service, listening port, and token source are confirmed unique/known to `:8807` may
§5 proceed.

## 3. Invariants that MUST be preserved (do not change any of these)

The patch touches none of these; the rollout must leave every one exactly as deployed:

| Invariant | How it is enforced on the `:8807` instance | Rollout rule |
|---|---|---|
| **Managed authentication** | Inbound HTTP auth is `GUVFX_AGENT_TOKEN` via the `X-GuvFX-Agent-Token` header, **no fallback** (RULE-3 hardened); the bridge refuses to start if unset. | Do not change, clear, or rotate the token in this rollout. The echo endpoint stays behind the same auth. |
| **Access restriction** | `BRIDGE_BIND_HOST` controls the bind address (loopback/isolated as deployed). | Leave `BRIDGE_BIND_HOST` exactly as deployed — do not widen the bind. |
| **Dedicated terminal binding** | `MT5_TERMINAL_PATH` + `MT5_EXPECTED_LOGIN` + `MT5_REQUIRE_IDENTITY_PIN` + `MT5_GUARDED_ATTACH` pin the one Live #50 terminal. | Leave all four unchanged. |
| **Disabled trading** | LIVE execution is gated behind `MT5_ALLOW_LIVE` (+ a time-bound `MT5_LIVE_EXPIRY`); **unset ⇒ demo-only / refused**. | `MT5_ALLOW_LIVE` stays **UNSET**. The echo adds nothing executable; trading remains disabled throughout. |

## 4. Approvals required (two, distinct)

- **Read-only host access** — the §2/§2a comparison and the §8/§9 verification reads touch the production host
  read-only; they require Sponsor authorization for read-only production host access before they run. They
  mutate nothing.
- **Mutation GO (RED)** — executing §5–§7 is a **production change to a LIVE bridge instance**. It requires
  **Nuno's explicit Sponsor "GO"** naming this runbook and the `:8807` instance, **distinct** from the
  read-only-access authorization above. No §5–§7 step may run before that GO.

In all cases the operator (human) performs the host steps; the agent never touches the host.

## 5. Backup (this instance only)

1. Copy the deployed `:8807` bridge script to the instance's rollback directory, named with the pre-change
   `sha256` and a UTC timestamp (e.g. `mt5_signal_bridge.pre-<sha8>-<UTCstamp>.py`).
2. Copy the instance's service / scheduled-task definition and its environment file (env **names** recorded;
   secret **values** not copied into any report).
3. Record `{backup_path, pre_change_sha256, service_name}` in the rollback note.

## 6. Apply (this instance only)

**Default (preferred): apply only the minimal echo hunk.** Apply commit `7fa7cb3d`'s
`scripts/mt5_signal_bridge.py` hunk (§1) to the confirmed `:8807` copy. This adds only the echo and **preserves
any host-local drift** on that copy.

**Whole-file replacement is allowed ONLY when the deployed copy is a clean baseline.** Replace the `:8807`
script with revision `4f184de1` **only if** the deployed `sha256` equals the pre-echo baseline
`09d805a3c2ecf7f8ab502fe422dc52ec3f7ae510632d7ade3245424e495ec7f7` (i.e. exactly `7fa7cb3d^`, no host-local
drift). If the deployed `sha256` differs, **do not whole-file-replace**: full-diff the deployed script against
`4f184de1`, confirm the **only** delta is the echo portion, account for every other differing line, and if any
unexplained host-local drift exists, fall back to the minimal hunk (never overwrite drift).

Then, for either path:

1. Change **no other file**; touch **no** `:8788` or other instance.
2. Before restart, confirm the script parses on the target interpreter
   (`python -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" <script>`), per the install-gate discipline
   (RULE 9/11). If this parse gate fails, **abort and go to §10** (restore the §5 backup; do not restart).
3. Confirm every env var from §3 is unchanged and `MT5_ALLOW_LIVE` is still unset.

## 7. Restart (this instance only — RULE 1)

Restart **only** the `:8807` service / scheduled-task through its **supported mechanism** (service manager /
scheduled task / compose service). **Never** start it with `Start-Process` / `nohup` over an interactive SSH
session — a session-bound process dies when the session closes and silently takes the bridge down. Leave the
shared `:8788` service running and untouched.

## 8. Verification checks (metadata-only evidence)

Run against `:8807` with a valid `GUVFX_AGENT_TOKEN`. **Record metadata only** — statuses, server, trade_mode,
symbol, timeframe, match booleans, bar_count. **Never** record bar prices, the raw token, or the raw login
(record a login match boolean or last-4 only).

- **A. Authenticated health** — an authenticated request returns HTTP 200 and the service is listening on
  `:8807`; an **unauthenticated** request is rejected (401/403). *(Confirms auth is intact and fails closed.)*
- **B. Exact Live #50 identity** — `GET /mt5/snapshots/account` → `account_login` matches the expected Live #50
  login (record `login_match=true` / last-4 only), `account_server == IS6Technologies-Live`, `trade_mode == 2`.
- **C. One `XAUUSD.std` M1 diagnostic page** —
  `GET /mt5/snapshots/rates?symbol=XAUUSD.std&timeframe=M1&count=1&start_pos=0&bind_identity=1` → HTTP 200 with
  `account_login` (match), `account_server == IS6Technologies-Live`, `trade_mode == 2`, `symbol == XAUUSD.std`,
  `timeframe == M1`, and `bar_count` recorded. Confirms all five: account, server, live trade mode, symbol,
  timeframe. (This single page is also the standing check the TIM pilot's first probe performs, so the pilot
  fails closed on a non-conformant bridge.) **Caution:** the raw `count=1` response body itself contains the
  full `account_login` **and** the bar's OHLC prices — **never store or paste the raw JSON**; read it transiently
  and record only the derived metadata (`login_match`/last-4, `account_server`, `trade_mode`, `symbol`,
  `timeframe`, `bar_count`).

**Evidence template (fill with metadata only; no secrets, no prices):**

```json
{
  "instance": "is6_50_bridge_8807",
  "deployed_pre_change_sha256": "<hex>",
  "post_change_sha256": "<hex>",
  "pinned_revision": "4f184de1",
  "A_auth_health": {"authed_status": 200, "unauthed_status": 401, "listening_8807": true},
  "B_identity": {"login_match": true, "account_server": "IS6Technologies-Live", "trade_mode": 2},
  "C_xauusd_m1_page": {"http_status": 200, "login_match": true, "account_server": "IS6Technologies-Live",
                        "trade_mode": 2, "symbol": "XAUUSD.std", "timeframe": "M1", "bar_count": 1},
  "verdict": "PASS|FAIL",
  "ts_utc": "<UTC>"
}
```

## 9. Confirm the shared `:8788` bridge remains healthy

After the `:8807` work, run **one read-only health check on `:8788`** (it was not touched) and confirm it still
serves. **Prefer the lock-free `/health` probe** (it never takes the MT5 lock, so it does not contend with live
traffic); use `GET /mt5/snapshots/account` only if `/health` is unavailable. Use the correct `:8788` token (see
§2a — it may be dedicated or shared). Record `{shared_8788_health: 200, probe: "/health"|"/mt5/snapshots/account"}`.
Do **not** restart or reconfigure `:8788`.

## 10. Rollback (this instance only) — on ANY failed check OR aborted step

Trigger: any §8 check fails, **or** §9 shows the shared `:8788` bridge disturbed, **or** any §6/§7 step aborts
(including a failed §6 parse gate after the on-disk script was already replaced).

1. Restore the backed-up script + service/env from §5 to the `:8807` instance (no other instance). If the abort
   happened **before** the §7 restart (e.g. a failed parse gate), restore the backup and **do not restart**.
2. If the instance was already restarted, restart **only** the `:8807` service through its supported mechanism
   (RULE 1) on the restored script.
3. Re-run §8.A authenticated health to confirm the restored instance serves, and re-run §9 to confirm `:8788`
   is healthy.
4. **Report the blocker** with redacted detail (status codes, which check/step failed, server/trade_mode/symbol/
   timeframe, `sha256`s) — never the token, the raw login, or any bar price.

## 11. What this runbook returns to the PM

- **Pinned revision:** `main = 4f184de1`.
- **Artifact / diff:** the `scripts/mt5_signal_bridge.py` portion of commit `7fa7cb3d` (**+36/−3**, git numstat),
  §1 above; CI-verified for echo fields + default-off byte-identity, fail-closed branch review-verified.
- **Exact approval needed:** (i) Sponsor authorization for **read-only** production host access before §2/§2a
  and §8/§9; and (ii) Nuno's **distinct explicit Sponsor "GO" (RED)** naming this runbook and the `:8807`
  instance before any of §5–§7 runs. The operator executes the host steps; the agent does not.

## Safety

Preparation only — **no host change, no service restart, no market-data request, no `:8807`/`:8788` call, no
signing, no trading, no scheduling.** The shared `:8788` bridge and its consumers are untouched. Trading stays
disabled (`MT5_ALLOW_LIVE` unset); the dedicated terminal binding, managed auth, and access restrictions are
preserved by construction (the patch touches none of them). Prospective evaluator idle; EURUSD forward window
sealed. PM-owned lifecycle status unchanged.
