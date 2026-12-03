"use client";

import { useEffect, useState, type CSSProperties } from "react";
import { apiFetch } from "@/lib/api";

// ─────────────────────────────────────────────────────────────────
// Strategy Lab — XAUUSD HTF pullback / 15-minute-confirmation study (ADR-0144).
//
// A dedicated, deterministic study surfaced through the Strategy Lab screens
// WITHOUT touching the generic evaluator or its queue. The study runs
// SYNCHRONOUSLY on submit (there is no queued/running lifecycle), so this panel
// is a submit → result → reopen → reproduce flow, not a polling loop. It only
// displays recorded, immutable evidence; costs and fills are simulated and
// labelled as such. Fixtures only — no scheduling, no trading.
// ─────────────────────────────────────────────────────────────────

type HtfVariant = {
  trades_taken: number;
  net_expectancy_per_opportunity_R: number;
  net_expectancy_per_trade_R: number;
  win_rate: number;
  max_drawdown_R: number;
  uncertainty_stderr_R: number;
  avg_win_R: number;
  avg_loss_R: number;
  total_R: number;
  opportunities: number;
  expired: number;
  missed: number;
  invalidated: number;
  unresolved: number;
  exit_reasons: Record<string, number>;
};

type HtfCostRow = {
  a_per_opportunity_R: number;
  b_per_opportunity_R: number;
  edge_per_opportunity_R: number;
};

type HtfCoverage = {
  opportunities_observed: number;
  sessions_observed: number;
  opportunities_per_session: number;
  min_opportunities_required: number;
  min_trades_required: number;
  min_sessions_required: number;
  estimated_session_days_for_credible_test: number | null;
  estimated_months_for_credible_test: number | null;
  note: string;
};

type HtfStudy = {
  id: number;
  status: string;
  verdict: string;
  summary_text: string;
  symbol: string;
  opportunities: number;
  sessions_covered: number;
  edge_per_opportunity_R: number;
  variant_a: HtfVariant;
  variant_b: HtfVariant;
  cost_sensitivity: Record<string, HtfCostRow>;
  coverage_report: HtfCoverage;
  tested_assumptions: string[];
  data_limitations: string[];
  fill_source: string;
  spread_is_simulated: boolean;
  result_digest: string;
  evaluator_revision: string;
};

type FixtureBundle = { symbol?: string; D: unknown[]; H4: unknown[]; M15: unknown[] };
type Fixture = { name: string; label: string; bundle: FixtureBundle };
type FixturesResp = { synthetic: boolean; note: string; fixtures: Fixture[] };
type ReproduceResp = {
  matches: boolean;
  stored_result_digest: string;
  recomputed_result_digest: string;
};

const BASE = "/api/backtests/htf-pullback-studies/";

const box: CSSProperties = {
  background: "rgba(15,23,42,0.55)",
  border: "1px solid rgba(255,255,255,0.08)",
  borderRadius: 10,
  padding: "1rem 1.1rem",
  marginBottom: "1rem",
};
const label: CSSProperties = { display: "block", fontSize: "0.72rem", color: "#94a3b8", marginBottom: 3 };
const field: CSSProperties = {
  padding: "0.4rem 0.6rem", background: "#0f172a", border: "1px solid #334155",
  borderRadius: 6, color: "#e5f4ff", fontSize: "0.82rem", width: "100%", boxSizing: "border-box",
};
const secHeader: CSSProperties = {
  fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.05em",
  color: "#8aa0bd", fontWeight: 600, marginBottom: "0.6rem",
};
const cell: CSSProperties = { padding: "0.3rem 0.5rem", fontSize: "0.78rem", color: "#cbd5e1", textAlign: "right", fontVariantNumeric: "tabular-nums" };
const cellHead: CSSProperties = { ...cell, color: "#8aa0bd", fontWeight: 600 };
const rowHead: CSSProperties = { ...cell, textAlign: "left", color: "#8aa0bd" };

function verdictColor(v: string): string {
  if (v === "evidence_of_edge") return "#86efac";
  if (v === "no_edge_demonstrated") return "#fbbf24";
  return "#94a3b8";
}
function verdictLabel(v: string): string {
  if (v === "evidence_of_edge") return "Evidence of edge";
  if (v === "no_edge_demonstrated") return "No edge demonstrated";
  if (v === "insufficient_evidence") return "Insufficient evidence";
  return v;
}
const r2 = (n: number) => (Number.isFinite(n) ? n.toFixed(2) : "—");
const r4 = (n: number) => (Number.isFinite(n) ? n.toFixed(4) : "—");

export function HtfPullbackStudy({ lang }: { lang: string }) {
  const bi = (en: string, ja: string) => (lang === "ja" ? ja : en);

  const [open, setOpen] = useState(false);
  const [fixtures, setFixtures] = useState<Fixture[]>([]);
  const [fixtureName, setFixtureName] = useState<string>("");
  const [idemKey, setIdemKey] = useState<string>("htf-demo-1");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [study, setStudy] = useState<HtfStudy | null>(null);
  const [reopenId, setReopenId] = useState<string>("");
  const [reproduce, setReproduce] = useState<ReproduceResp | null>(null);

  // Load the whitelisted synthetic fixtures the panel can submit.
  useEffect(() => {
    if (!open || fixtures.length > 0) return;
    let cancelled = false;
    (async () => {
      try {
        const r = await apiFetch<FixturesResp>(`${BASE}fixtures/`);
        if (cancelled) return;
        setFixtures(r.fixtures);
        if (r.fixtures.length) setFixtureName(r.fixtures[0].name);
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : String(e));
      }
    })();
    return () => { cancelled = true; };
  }, [open, fixtures.length]);

  async function submit() {
    const fx = fixtures.find((f) => f.name === fixtureName);
    if (!fx) { setError("select a fixture"); return; }
    setBusy(true); setError(null); setReproduce(null);
    try {
      const s = await apiFetch<HtfStudy>(BASE, {
        method: "POST",
        body: JSON.stringify({ bundle: fx.bundle, idempotency_key: idemKey }),
      });
      setStudy(s);
      setReopenId(String(s.id));
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  async function reopen() {
    const id = reopenId.trim();
    if (!id) return;
    setBusy(true); setError(null); setReproduce(null);
    try {
      const s = await apiFetch<HtfStudy>(`${BASE}${id}/`);
      setStudy(s);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  async function doReproduce() {
    if (!study) return;
    setBusy(true); setError(null);
    try {
      const r = await apiFetch<ReproduceResp>(`${BASE}${study.id}/reproduce/`, { method: "POST" });
      setReproduce(r);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  if (!open) {
    return (
      <div style={{ ...box, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <div style={{ fontSize: "0.95rem", color: "#e5f4ff", fontWeight: 600 }}>
            {bi("XAUUSD HTF pullback study", "XAUUSD 上位足プルバック研究")}
          </div>
          <div style={{ fontSize: "0.76rem", color: "#94a3b8", marginTop: 2 }}>
            {bi(
              "Does a 15-minute confirmation improve entry on 4-hour XAUUSD pullbacks? Submit a synthetic fixture, reopen and reproduce the result.",
              "15分足の確認は4時間足XAUUSDプルバックのエントリーを改善するか？合成フィクスチャを送信し、結果を再オープン・再現します。"
            )}
          </div>
        </div>
        <button onClick={() => setOpen(true)} style={{ ...field, width: "auto", cursor: "pointer", color: "#4ab3ff" }}>
          {bi("Open", "開く")}
        </button>
      </div>
    );
  }

  return (
    <div style={box}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.8rem" }}>
        <div style={secHeader}>{bi("HTF pullback study", "HTF プルバック研究")}</div>
        <button onClick={() => setOpen(false)} style={{ ...field, width: "auto", cursor: "pointer" }}>
          {bi("Hide", "隠す")}
        </button>
      </div>

      {error && (
        <div style={{ ...box, borderColor: "rgba(248,113,113,0.35)", color: "#f87171", fontSize: "0.82rem" }}>
          {error}
        </div>
      )}

      {/* Submit */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "0.7rem", alignItems: "end" }}>
        <div style={{ gridColumn: "1 / -1" }}>
          <label style={label}>{bi("Synthetic fixture (not market data)", "合成フィクスチャ（市場データではない）")}</label>
          <select style={field} value={fixtureName} onChange={(e) => setFixtureName(e.target.value)}>
            {fixtures.map((f) => (
              <option key={f.name} value={f.name}>{f.label}</option>
            ))}
          </select>
        </div>
        <div>
          <label style={label}>{bi("Idempotency key", "冪等キー")}</label>
          <input style={field} value={idemKey} onChange={(e) => setIdemKey(e.target.value)} />
        </div>
        <div>
          <button onClick={submit} disabled={busy || !fixtureName} style={{ ...field, cursor: busy ? "default" : "pointer", color: "#86efac", fontWeight: 600 }}>
            {busy ? bi("Running…", "実行中…") : bi("Submit & run", "送信して実行")}
          </button>
        </div>
      </div>

      {/* Reopen / reproduce */}
      <div style={{ display: "flex", gap: "0.6rem", alignItems: "end", marginTop: "0.8rem", flexWrap: "wrap" }}>
        <div style={{ maxWidth: 160 }}>
          <label style={label}>{bi("Reopen by study id", "研究IDで再オープン")}</label>
          <input style={field} value={reopenId} onChange={(e) => setReopenId(e.target.value)} />
        </div>
        <button onClick={reopen} disabled={busy || !reopenId.trim()} style={{ ...field, width: "auto", cursor: "pointer" }}>
          {bi("Reopen", "再オープン")}
        </button>
        <button onClick={doReproduce} disabled={busy || !study} style={{ ...field, width: "auto", cursor: "pointer", color: "#4ab3ff" }}>
          {bi("Reproduce", "再現")}
        </button>
      </div>

      {reproduce && (
        <div style={{ ...box, marginTop: "0.8rem", marginBottom: 0, borderColor: reproduce.matches ? "rgba(134,239,172,0.35)" : "rgba(248,113,113,0.35)" }}>
          <div style={{ fontSize: "0.82rem", color: reproduce.matches ? "#86efac" : "#f87171", fontWeight: 600 }}>
            {reproduce.matches ? bi("Reproduced — identical result digest", "再現成功 — 結果ダイジェスト一致") : bi("Reproduction MISMATCH", "再現不一致")}
          </div>
          <div style={{ fontSize: "0.68rem", color: "#64748b", marginTop: 4 }}>
            {bi("stored", "保存")} {reproduce.stored_result_digest.slice(0, 16)}… · {bi("recomputed", "再計算")} {reproduce.recomputed_result_digest.slice(0, 16)}…
          </div>
        </div>
      )}

      {/* Result */}
      {study && (
        <div style={{ ...box, marginTop: "0.9rem", marginBottom: 0 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: "0.6rem", flexWrap: "wrap" }}>
            <span style={{
              fontSize: "0.8rem", fontWeight: 700, color: verdictColor(study.verdict),
              border: `1px solid ${verdictColor(study.verdict)}`, borderRadius: 999, padding: "2px 10px",
            }}>
              {verdictLabel(study.verdict)}
            </span>
            <span style={{ fontSize: "0.72rem", color: "#64748b" }}>
              {bi("study", "研究")} #{study.id} · {study.status} · {study.evaluator_revision}
            </span>
            {study.spread_is_simulated && (
              <span style={{ fontSize: "0.68rem", color: "#fbbf24", border: "1px solid rgba(251,191,36,0.4)", borderRadius: 999, padding: "1px 8px" }}>
                {bi("simulated fills/spread", "シミュレーションの約定/スプレッド")}
              </span>
            )}
          </div>

          <div style={{ fontSize: "0.82rem", color: "#cbd5e1", marginBottom: "0.7rem", lineHeight: 1.55 }}>
            {study.summary_text}
          </div>

          <div style={{ fontSize: "0.78rem", color: "#94a3b8", marginBottom: "0.7rem" }}>
            {bi("Opportunities", "機会")} <b style={{ color: "#e5f4ff" }}>{study.opportunities}</b> ·{" "}
            {bi("sessions", "セッション")} <b style={{ color: "#e5f4ff" }}>{study.sessions_covered}</b> ·{" "}
            {bi("edge B−A / opportunity", "エッジ B−A / 機会")} <b style={{ color: "#e5f4ff" }}>{r4(study.edge_per_opportunity_R)}R</b>
          </div>

          {/* A vs B comparison */}
          <div style={label}>{bi("Entry variants — A (4-hour confirm) vs B (15-minute confirm)", "エントリー種別 — A（4時間確認）対 B（15分確認）")}</div>
          <div style={{ overflowX: "auto" }}>
            <table style={{ borderCollapse: "collapse", width: "100%", marginBottom: "0.6rem" }}>
              <thead>
                <tr>
                  <th style={rowHead}>{bi("metric (R-multiple)", "指標（R倍数）")}</th>
                  <th style={cellHead}>A</th>
                  <th style={cellHead}>B</th>
                </tr>
              </thead>
              <tbody>
                <VRow name={bi("Trades taken", "取引数")} a={study.variant_a.trades_taken} b={study.variant_b.trades_taken} fmt={String} />
                <VRow name={bi("Net exp / opportunity", "純期待値/機会")} a={study.variant_a.net_expectancy_per_opportunity_R} b={study.variant_b.net_expectancy_per_opportunity_R} fmt={r4} />
                <VRow name={bi("Net exp / trade", "純期待値/取引")} a={study.variant_a.net_expectancy_per_trade_R} b={study.variant_b.net_expectancy_per_trade_R} fmt={r4} />
                <VRow name={bi("Win rate", "勝率")} a={study.variant_a.win_rate} b={study.variant_b.win_rate} fmt={(n) => `${(n * 100).toFixed(0)}%`} />
                <VRow name={bi("Max drawdown", "最大DD")} a={study.variant_a.max_drawdown_R} b={study.variant_b.max_drawdown_R} fmt={r2} />
                <VRow name={bi("Uncertainty (SE)", "不確実性(SE)")} a={study.variant_a.uncertainty_stderr_R} b={study.variant_b.uncertainty_stderr_R} fmt={r4} />
              </tbody>
            </table>
          </div>

          {/* Dispositions */}
          <div style={label}>{bi("Dispositions (missed / expired / invalidated / unresolved)", "処理（見送り/失効/無効/未解決）")}</div>
          <div style={{ overflowX: "auto" }}>
            <table style={{ borderCollapse: "collapse", width: "100%", marginBottom: "0.6rem" }}>
              <thead>
                <tr>
                  <th style={rowHead}>{bi("variant", "種別")}</th>
                  <th style={cellHead}>{bi("missed", "見送り")}</th>
                  <th style={cellHead}>{bi("expired", "失効")}</th>
                  <th style={cellHead}>{bi("invalidated", "無効")}</th>
                  <th style={cellHead}>{bi("unresolved", "未解決")}</th>
                </tr>
              </thead>
              <tbody>
                <DRow name="A" v={study.variant_a} />
                <DRow name="B" v={study.variant_b} />
              </tbody>
            </table>
          </div>

          {/* After-cost sensitivity (nested) */}
          <div style={label}>{bi("After-cost sensitivity (simulated spread ×)", "コスト後感応度（シミュレーションのスプレッド×）")}</div>
          <div style={{ overflowX: "auto" }}>
            <table style={{ borderCollapse: "collapse", width: "100%", marginBottom: "0.6rem" }}>
              <thead>
                <tr>
                  <th style={rowHead}>×</th>
                  <th style={cellHead}>A / opp</th>
                  <th style={cellHead}>B / opp</th>
                  <th style={cellHead}>{bi("edge", "エッジ")}</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(study.cost_sensitivity).map(([k, row]) => (
                  <tr key={k}>
                    <td style={rowHead}>{k}</td>
                    <td style={cell}>{r4(row.a_per_opportunity_R)}</td>
                    <td style={cell}>{r4(row.b_per_opportunity_R)}</td>
                    <td style={cell}>{r4(row.edge_per_opportunity_R)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Coverage — why the verdict is what it is */}
          <div style={label}>{bi("Coverage (why the verdict)", "カバレッジ（判定理由）")}</div>
          <div style={{ fontSize: "0.76rem", color: "#9fb2cc", lineHeight: 1.55 }}>
            {bi("Observed", "観測")}: {study.coverage_report.opportunities_observed} {bi("opportunities", "機会")} / {study.coverage_report.sessions_observed} {bi("sessions", "セッション")} ·{" "}
            {bi("required", "必要")}: ≥{study.coverage_report.min_opportunities_required} / ≥{study.coverage_report.min_trades_required} {bi("trades", "取引")} / ≥{study.coverage_report.min_sessions_required} {bi("sessions", "セッション")}
            {study.coverage_report.estimated_months_for_credible_test != null && (
              <> · ≈{study.coverage_report.estimated_months_for_credible_test} {bi("months for a credible test", "ヶ月で信頼できるテスト")}</>
            )}
            <div style={{ marginTop: 4, color: "#64748b", fontSize: "0.72rem" }}>{study.coverage_report.note}</div>
          </div>

          <DetailList title={bi("Tested assumptions", "検証した前提")} items={study.tested_assumptions} />
          <DetailList title={bi("Data limitations", "データの限界")} items={study.data_limitations} />

          <div style={{ fontSize: "0.68rem", color: "#475569", marginTop: "0.6rem" }}>
            {bi("result id", "結果ID")} {study.id} · {bi("digest", "ダイジェスト")} {study.result_digest.slice(0, 16)}… · {study.fill_source}
          </div>
        </div>
      )}
    </div>
  );
}

function VRow({ name, a, b, fmt }: { name: string; a: number; b: number; fmt: (n: number) => string }) {
  return (
    <tr>
      <td style={rowHead}>{name}</td>
      <td style={cell}>{fmt(a)}</td>
      <td style={cell}>{fmt(b)}</td>
    </tr>
  );
}

function DRow({ name, v }: { name: string; v: HtfVariant }) {
  return (
    <tr>
      <td style={rowHead}>{name}</td>
      <td style={cell}>{v.missed}</td>
      <td style={cell}>{v.expired}</td>
      <td style={cell}>{v.invalidated}</td>
      <td style={cell}>{v.unresolved}</td>
    </tr>
  );
}

function DetailList({ title, items }: { title: string; items: string[] }) {
  if (!items || items.length === 0) return null;
  return (
    <div style={{ marginTop: "0.7rem" }}>
      <div style={label}>{title}</div>
      <ul style={{ margin: 0, paddingLeft: "1.1rem", fontSize: "0.76rem", color: "#9fb2cc" }}>
        {items.map((it, i) => (
          <li key={i}>{it}</li>
        ))}
      </ul>
    </div>
  );
}
