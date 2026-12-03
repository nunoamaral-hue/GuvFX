"""HTF-pullback Study — DRF view tests (GuvFX-TIM, ADR-0144 follow-up).

Exercises the HTTP surface that lets the dedicated XAUUSD HTF-pullback study be
submitted, run (synchronously), reopened, and reproduced through the Strategy Lab
screens — mirroring the realised-fill view tests (APIClient + force_authenticate).
Fixtures only; no scheduler, no broker, no real data.

    cd backend && .venv/bin/python manage.py test backtests.tests_htf_pullback_study_views
"""
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from backtests import htf_pullback_fixtures as F
from backtests.models import HtfPullbackStudy

SUBMIT = "/api/backtests/htf-pullback-studies/"
FIXTURES = "/api/backtests/htf-pullback-studies/fixtures/"


class HtfPullbackStudyViewTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="owner", email="o@x.invalid", password="x")
        self.other = User.objects.create_user(username="other", email="o2@x.invalid", password="x")
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.bundle = F.uptrend_pullback_with_trigger()

    def _submit(self, *, key="k1", bundle=None, spec=None, client=None):
        body = {"bundle": bundle if bundle is not None else self.bundle, "idempotency_key": key}
        if spec is not None:
            body["spec"] = spec
        return (client or self.client).post(SUBMIT, body, format="json")

    # ---- auth ----
    def test_submit_requires_auth(self):
        anon = APIClient()
        self.assertIn(anon.post(SUBMIT, {}, format="json").status_code, (401, 403))

    def test_detail_requires_auth(self):
        anon = APIClient()
        self.assertIn(anon.get(f"{SUBMIT}1/").status_code, (401, 403))

    # ---- submit -> run (synchronous) ----
    def test_submit_runs_and_persists_insufficient_evidence(self):
        r = self._submit()
        self.assertEqual(r.status_code, 201, r.content)
        body = r.json()
        self.assertEqual(body["verdict"], "insufficient_evidence")
        self.assertEqual(body["status"], "completed")
        self.assertTrue(body["id"])
        # Both entry variants present, with trade counts and dispositions.
        for v in ("variant_a", "variant_b"):
            self.assertIn("trades_taken", body[v])
            for disp in ("expired", "missed", "invalidated", "unresolved"):
                self.assertIn(disp, body[v])
        # After-cost sensitivity at 0.5x / 1.0x / 2.0x.
        self.assertEqual(set(body["cost_sensitivity"].keys()), {"0.5x", "1.0x", "2.0x"})
        # Simulated-cost labels are explicit.
        self.assertTrue(body["spread_is_simulated"])
        self.assertEqual(body["fill_source"], "simulated_from_candles")
        # Coverage report makes the insufficient verdict honest.
        self.assertIn("min_opportunities_required", body["coverage_report"])

    def test_submit_shows_non_zero_disposition_and_edge(self):
        r = self._submit(key="edge", bundle=F.b_sidesteps_a_loser_via_invalidation())
        self.assertEqual(r.status_code, 201, r.content)
        body = r.json()
        self.assertEqual(body["variant_b"]["invalidated"], 1)
        self.assertEqual(body["variant_b"]["trades_taken"], 0)
        # B sidesteps a loser A takes -> positive per-opportunity edge.
        self.assertGreater(body["edge_per_opportunity_R"], 0.0)
        self.assertEqual(body["verdict"], "insufficient_evidence")

    # ---- reopen ----
    def test_reopen_returns_same_result_and_input_ref(self):
        sid = self._submit().json()["id"]
        r = self.client.get(f"{SUBMIT}{sid}/")
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["id"], sid)
        self.assertIn("input_ref", body)
        self.assertIn("spec", body["input_ref"])
        self.assertIn("bundle", body["input_ref"])

    def test_reopen_not_found(self):
        self.assertEqual(self.client.get(f"{SUBMIT}999999/").status_code, 404)

    def test_cross_user_reopen_denied(self):
        sid = self._submit().json()["id"]
        other = APIClient()
        other.force_authenticate(self.other)
        self.assertEqual(other.get(f"{SUBMIT}{sid}/").status_code, 404)

    # ---- reproduce ----
    def test_reproduce_matches(self):
        submitted = self._submit().json()
        sid, digest = submitted["id"], submitted["result_digest"]
        r = self.client.post(f"{SUBMIT}{sid}/reproduce/")
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertTrue(body["matches"])
        self.assertEqual(body["recomputed_result_digest"], digest)
        self.assertEqual(body["stored_result_digest"], digest)

    def test_reproduce_get_convenience(self):
        sid = self._submit().json()["id"]
        r = self.client.get(f"{SUBMIT}{sid}/reproduce/")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["matches"])

    def test_reproduce_reports_the_replayed_revision(self):
        # A normal reproduce surfaces the revision the record was produced at and replayed at
        # (they agree -> the result is faithfully reproducible at its own revision).
        submitted = self._submit(key="rev").json()
        r = self.client.post(f"{SUBMIT}{submitted['id']}/reproduce/").json()
        self.assertTrue(r["reproduced"])
        self.assertEqual(r["evaluator_revision"], submitted["evaluator_revision"])
        self.assertEqual(r["stored_evaluator_revision"], submitted["evaluator_revision"])
        self.assertEqual(r["evaluator_revision"], "htf-pullback-study-v2")

    def test_reproduce_reports_unsupported_version_explicitly(self):
        # A record whose stored revision this build cannot reproduce (e.g. written by a NEWER build)
        # yields an EXPLICIT unsupported-version outcome -- NOT a 500 and NOT a silent recompute at
        # the current revision. .update() rewrites the row without the model's immutable save().
        sid = self._submit(key="unsupported").json()["id"]
        HtfPullbackStudy.objects.filter(pk=sid).update(evaluator_revision="htf-pullback-study-v99")
        r = self.client.post(f"{SUBMIT}{sid}/reproduce/")
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertFalse(body["reproduced"])
        self.assertEqual(body["reason"], "unsupported_evaluator_revision")
        self.assertEqual(body["stored_evaluator_revision"], "htf-pullback-study-v99")
        self.assertIn("htf-pullback-study-v2", body["supported_evaluator_revisions"])
        # No digest was fabricated: the response carries no recomputed digest.
        self.assertNotIn("recomputed_result_digest", body)

    # ---- idempotency / conflict ----
    def test_idempotent_same_key_same_study(self):
        a = self._submit(key="dup").json()
        b = self._submit(key="dup").json()
        self.assertEqual(a["id"], b["id"])
        self.assertEqual(HtfPullbackStudy.objects.filter(owner=self.user, idempotency_key="dup").count(), 1)

    def test_conflict_same_key_different_bundle(self):
        self._submit(key="c1")
        r = self._submit(key="c1", bundle=F.b_sidesteps_a_loser_via_invalidation())
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json()["reason"], "idempotency_conflict")

    # ---- validation / governance ----
    def test_empty_bundle_rejected(self):
        r = self._submit(bundle={"symbol": "XAUUSD", "D": [], "H4": [], "M15": []})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["reason"], "invalid_input")

    def test_sealed_window_spec_refused(self):
        # A spec whose window overlaps the sealed EURUSD forward window is refused.
        r = self._submit(key="sealed", spec={"date_from": "2026-12-01", "date_to": "2026-12-10"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["reason"], "sealed_window")

    def test_bad_date_range_is_400_not_500(self):
        r = self._submit(key="baddate", spec={"date_from": "2026-11-20", "date_to": "2026-11-10"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["reason"], "invalid_input")

    # ---- fixtures endpoint ----
    def test_fixtures_endpoint_lists_synthetic(self):
        r = self.client.get(FIXTURES)
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertTrue(body["synthetic"])
        names = {f["name"] for f in body["fixtures"]}
        self.assertIn("uptrend_pullback_with_trigger", names)
        self.assertIn("b_sidesteps_a_loser_via_invalidation", names)
        for f in body["fixtures"]:
            for tf in ("D", "H4", "M15"):
                self.assertIn(tf, f["bundle"])

    def test_fixtures_endpoint_requires_auth(self):
        self.assertIn(APIClient().get(FIXTURES).status_code, (401, 403))

    def test_submitting_a_served_fixture_round_trips(self):
        # The exact flow the browser walkthrough uses: fetch a fixture, submit it.
        served = self.client.get(FIXTURES).json()["fixtures"][0]["bundle"]
        r = self._submit(key="served", bundle=served)
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.json()["verdict"], "insufficient_evidence")
