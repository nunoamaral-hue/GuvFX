"""Synthetic tests for the TIM IS6FX #50 sealed-store read authority (GFX-TIM-IS6-50-SEAL, ADR-0140).
synthetic_test_only. No network / MT5 / broker / credential / live dependency.

Proves the pre-close seal is enforced at the APPLICATION BOUNDARY from the authenticated principal: the role is
DERIVED from the principal (never caller-asserted), unknown identities are denied, and a blocked principal cannot
read by supplying an alternate role (there is no role argument to supply).
"""
import inspect
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_is6_50_sealed_read_authority as RA  # noqa: E402
from research.market_data import tim_is6_50_sealed_store as S  # noqa: E402

PRE = "2026-12-01T00:00:00Z"
POST = "2026-12-19T00:00:00Z"   # == window close; _window_closed treats now==close as CLOSED


def seeded():
    st = S.InMemorySealedStore()
    st.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k", payload=b"row\n",
           receipt_meta={"coverage_verdict": "COMPLETE", "row_count": 1})
    return st


class TestIdentityRoleRegistry(unittest.TestCase):
    def test_role_for_and_unknown(self):
        reg = RA.IdentityRoleRegistry({"svc_eval": "evaluator", "svc_cap": "capture"})
        self.assertEqual(reg.role_for("svc_eval"), "evaluator")
        self.assertEqual(reg.role_for("svc_cap"), "capture")
        with self.assertRaises(RA.UnknownIdentityError):
            reg.role_for("nobody")

    def test_rejects_unknown_role(self):
        with self.assertRaises(RA.ReadAuthorityError):
            RA.IdentityRoleRegistry({"p": "superuser"})

    def test_rejects_empty_mapping_and_bad_principal(self):
        with self.assertRaises(RA.ReadAuthorityError):
            RA.IdentityRoleRegistry({})
        with self.assertRaises(RA.ReadAuthorityError):
            RA.IdentityRoleRegistry({"  ": "capture"})


class TestStoreIdentityDerivedRead(unittest.TestCase):
    def test_each_blocked_role_denied_preclose_allowed_postclose(self):
        st = seeded()
        for role in sorted(S.PRE_CLOSE_BLOCKED_ROLES):   # evaluator, release_builder, researcher
            reg = RA.IdentityRoleRegistry({f"svc_{role}": role})
            with self.subTest(role=role):
                with self.assertRaises(S.SealedAccessDenied):
                    st.read_payload(reader_principal=f"svc_{role}", role_resolver=reg.role_for,
                                    artifact_key="k", now_utc=PRE)
                self.assertEqual(
                    st.read_payload(reader_principal=f"svc_{role}", role_resolver=reg.role_for,
                                    artifact_key="k", now_utc=POST), b"row\n")

    def test_capture_may_read_preclose(self):
        st = seeded()
        reg = RA.IdentityRoleRegistry({"svc_cap": "capture"})
        self.assertEqual(
            st.read_payload(reader_principal="svc_cap", role_resolver=reg.role_for, artifact_key="k", now_utc=PRE),
            b"row\n")

    def test_unknown_identity_denied_even_postclose(self):
        st = seeded()
        reg = RA.IdentityRoleRegistry({"svc_eval": "evaluator"})
        with self.assertRaises(S.SealedAccessDenied):
            st.read_payload(reader_principal="ghost", role_resolver=reg.role_for, artifact_key="k", now_utc=POST)

    def test_resolver_that_raises_is_denied(self):
        st = seeded()

        def boom(_p):
            raise RuntimeError("resolver blew up")
        with self.assertRaises(S.SealedAccessDenied):
            st.read_payload(reader_principal="x", role_resolver=boom, artifact_key="k", now_utc=POST)

    def test_resolver_returning_unknown_role_is_denied(self):
        st = seeded()
        with self.assertRaises(S.SealedAccessDenied):
            st.read_payload(reader_principal="x", role_resolver=lambda _p: "superuser", artifact_key="k",
                            now_utc=POST)

    def test_store_read_has_no_caller_role_parameter(self):
        params = set(inspect.signature(S.SealedStore.read_payload).parameters)
        self.assertNotIn("reader_role", params)
        self.assertNotIn("role", params)
        self.assertEqual(params, {"self", "reader_principal", "role_resolver", "artifact_key", "now_utc"})


class TestSealedReadAuthority(unittest.TestCase):
    def _auth(self, st, principal, mapping, clock=POST):
        return RA.SealedReadAuthority(st, RA.IdentityRoleRegistry(mapping),
                                      principal_provider=lambda: principal, clock_provider=lambda: clock)

    def test_blocked_principal_denied_preclose_allowed_postclose(self):
        st = seeded()
        pre = self._auth(st, "svc_eval", {"svc_eval": "evaluator"}, clock=PRE)
        post = self._auth(st, "svc_eval", {"svc_eval": "evaluator"}, clock=POST)
        with self.assertRaises(S.SealedAccessDenied):
            pre.read_rows(artifact_key="k")
        self.assertEqual(post.read_rows(artifact_key="k"), b"row\n")

    def test_blocked_cannot_assert_an_alternate_role_or_a_post_close_clock(self):
        # The negative test the packet requires, strengthened: the read path has NO role AND NO time argument, so a
        # blocked principal can neither elevate to 'capture' nor assert a post-close instant. The trusted clock is
        # pre-close here, so the blocked principal is denied even though it would love to claim the window is shut.
        st = seeded()
        auth = self._auth(st, "svc_eval", {"svc_eval": "evaluator"}, clock=PRE)
        read_params = set(inspect.signature(auth.read_rows).parameters)
        for forbidden in ("role", "reader_role", "claimed_role", "now_utc"):
            self.assertNotIn(forbidden, read_params)
        self.assertEqual(auth.effective_role(), "evaluator")
        with self.assertRaises(S.SealedAccessDenied):
            auth.read_rows(artifact_key="k")

    def test_unknown_principal_denied(self):
        st = seeded()
        auth = self._auth(st, "ghost", {"svc_eval": "evaluator"}, clock=POST)
        with self.assertRaises(S.SealedAccessDenied):
            auth.read_rows(artifact_key="k")
        with self.assertRaises(RA.UnknownIdentityError):
            auth.effective_role()

    def test_effective_identity_and_role(self):
        st = seeded()
        auth = self._auth(st, "svc_eval", {"svc_eval": "evaluator"})
        self.assertEqual(auth.effective_principal(), "svc_eval")
        self.assertEqual(auth.effective_role(), "evaluator")

    def test_default_clock_is_trusted_system_time_and_governs_the_gate(self):
        # Exercises the DEFAULT (real) clock path: the pre-close gate follows the trusted system clock, not a
        # caller. Robust across dates via a lexicographic compare of fixed-width canonical 'Z' instants.
        st = seeded()
        auth = RA.SealedReadAuthority(st, RA.IdentityRoleRegistry({"p": "evaluator"}),
                                      principal_provider=lambda: "p")  # default clock_provider = system UTC
        now = RA._default_clock_provider()
        self.assertRegex(now, r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
        if now >= S.WINDOW_CLOSE_UTC:
            self.assertEqual(auth.read_rows(artifact_key="k"), b"row\n")
        else:
            with self.assertRaises(S.SealedAccessDenied):
                auth.read_rows(artifact_key="k")


if __name__ == "__main__":
    unittest.main()
