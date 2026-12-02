"""Regression test (node-runnable) for the stage-1 calendar<->instrument binding guard: the workflow must
reject an XAUUSD calendar on a EURUSD candidate (and any cross-instrument calendar) BEFORE receipt issuance,
while still accepting a legitimate scoped calendar for the correct instrument. Needs the instrument registry."""
import sys, os
sys.path.insert(0, "/home/ubuntu/tim-validator-main")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wf_issue

def m(sym, cal):
    return {"canonical_symbol": sym, "session_calendar": ({"calendar_id": cal} if cal else {})}

CASES = [
    ("eurusd_on_XAUUSD_calendar_REJECT", m("EURUSD", "is6_xauusd_std_scoped_20261124_v1"), False, "calendar_instrument_binding_mismatch"),
    ("eurusd_on_eurusd_calendar_PASS",   m("EURUSD", "is6_eurusd_std_v1"), True, "ok"),
    ("xauusd_on_scoped_pilot_calendar_PASS", m("XAUUSD", "is6_xauusd_std_scoped_20261124_v1"), True, "ok"),
    ("xauusd_on_std_calendar_PASS",      m("XAUUSD", "is6_xauusd_std_v1"), True, "ok"),
    ("xauusd_on_EURUSD_calendar_REJECT", m("XAUUSD", "is6_eurusd_std_v1"), False, "calendar_instrument_binding_mismatch"),
    ("missing_calendar_REJECT",          m("EURUSD", None), False, "calendar_instrument_binding_mismatch"),
]
allok = True
for name, manifest, expect_ok, expect_reason in CASES:
    ok, reason = wf_issue.check_calendar_instrument_binding(manifest)
    passed = (ok == expect_ok and reason == expect_reason)
    allok = allok and passed
    print(("PASS " if passed else "FAIL ") + name + "  -> ok=%s reason=%s" % (ok, reason))
print("SUMMARY:", "ALL_PASS" if allok else "FAIL")
sys.exit(0 if allok else 1)
