"use client";

import { useEffect, useState, type CSSProperties } from "react";
import { apiFetch } from "@/lib/api";

// ─────────────────────────────────────────────────────────────────
// Strategy Lab — Design & Test
//
// A self-contained flow: turn a hypothesis into an editable test
// specification, submit a durable queued research run, and render the
// deterministic verdict.  The evaluator owns the verdict; this UI only
// displays recorded evidence.  Fixture datasets are used in this build;
// live data acquisition and scheduling are separately gated, so a submitted
// run sits QUEUED until a research worker drains it (shown honestly below).
// ─────────────────────────────────────────────────────────────────

type LabResult = {
  verdict: string;
  net_expectancy_after_costs: number;
  uncertainty: number;
  max_drawdown: number;
  trade_count: number;
  baseline_label: string;
  accuracy: number;
  baseline_accuracy: number;
  edge_vs_baseline_pp: number;
  cost_aware_pnl: number;
  cost_sensitivity: Record<string, number>;
  tested_assumptions: string[];
  data_limitations: string[];
  sample_bars: number;
  trading_days: number;
  evaluator_revision: string;
  result_digest: string;
  summary_text: string;
  attempt_count: number;
};

type JobStatus = {
  id: number;
  status: string;
  failure_reason: string;
  attempt_count: number;
  recovered: boolean;
};

type SpecResp = { id: number; version: number };
type RunResp = { id: number; status: string };
type ResultResp = { job: JobStatus; result: LabResult | null };

const TERMINAL = ["completed", "failed", "cancelled"];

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

export function DesignAndTest({ lang }: { lang: string }) {
  const bi = (en: string, ja: string) => (lang === "ja" ? ja : en);

  const [open, setOpen] = useState(false);
  const [title, setTitle] = useState("Mean reversion probe");
  const [hypothesis, setHypothesis] = useState(
    "Short-horizon EURUSD reverts after a run of same-sign minutes."
  );
  const [symbol, setSymbol] = useState("EURUSD");
  const [timeframe, setTimeframe] = useState("M1");
  const [template, setTemplate] = useState("mean_reversion");
  const [datasetRef, setDatasetRef] = useState("synthetic:eurusd-m1-demo");
  const [dateFrom, setDateFrom] = useState("2026-09-01");
  const [dateTo, setDateTo] = useState("2026-10-01");
  const [lookback, setLookback] = useState(5);
  const [costPerBar, setCostPerBar] = useState(0.00008);
  const [baseline, setBaseline] = useState("no_change");
  const [edgeMarginPp, setEdgeMarginPp] = useState(1.0);
  const [minSample, setMinSample] = useState(15000);
  const [minTradingDays, setMinTradingDays] = useState(10);

  const [phase, setPhase] = useState<"form" | "review" | "submitted">("form");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [jobId, setJobId] = useState<number | null>(null);
  const [job, setJob] = useState<JobStatus | null>(null);
  const [result, setResult] = useState<LabResult | null>(null);

  // Prefill from a dashboard "Research this setup" hand-off (?symbol=&timeframe=).
  useEffect(() => {
    try {
      const params = new URLSearchParams(window.location.search);
      const s = params.gebi("symbol");
      const tf = params.gebi("timeframe");
      const tpl = params.gebi("template");
      if (s || tf || tpl) setOpen(true);
      if (s) setSymbol(s);
      if (tf) setTimeframe(tf);
      if (tpl) setTemplate(tpl);
    } catch {
      /* window may be unavailable; ignore */
    }
  }, []);

  // Poll the durable queue until the run reaches a terminal state.
  useEffect(() => {
    if (jobId == null) return;
    let cancelled = false;
    const poll = async () => {
      while (!cancelled) {
        try {
          const st = await apiFetch<JobStatus>(`/api/backtests/lab/runs/${jobId}/status/`);
          if (cancelled) return;
          setJob(st);
          if (TERMINAL.includes(st.status)) {
            const r = await apiFetch<ResultResp>(`/api/backtests/lab/runs/${jobId}/result/`);
            if (!cancelled) setResult(r.result);
            return;
          }
        } catch (e) {
          if (!cancelled) setError(e instanceof Error ? e.message : String(e));
          return;
        }
        await new Promise((res) => setTimeout(res, 2500));
      }
    };
    poll();
    return () => {
      cancelled = true;
    };
  }, [jobId]);

  function buildPayload() {
    return {
      title,
      origin: "user_idea",
      hypothesis_text: hypothesis,
      symbol,
      timeframe,
      template,
      parameters: { lookback: Number(lookback) },
      dataset_ref: datasetRef,
      date_from: dateFrom,
      date_to: dateTo,
      costs: { cost_per_directional_bar: Number(costPerBar) },
      baseline,
      success_criteria: {
        edge_margin_pp: Number(edgeMarginPp),
        require_cost_aware_pnl_positive: true,
        min_sample: Number(minSample),
        min_trading_days: Number(minTradingDays),
      },
    };
  }

  async function submit() {
    setBusy(true);
    setError(null);
    try {
      const spec = await apiFetch<SpecResp>("/api/backtests/lab/specs/", {
        method: "POST",
        body: JSON.stringify(buildPayload()),
      });
      const run = await apiFetch<RunResp>("/api/backtests/lab/runs/", {
        method: "POST",
        body: JSON.stringify({ specification_id: spec.id }),
      });
      setJobId(run.id);
      setPhase("submitted");
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  async function cancel() {
    if (jobId == null) return;
    try {
      const st = await apiFetch<JobStatus>(`/api/backtests/lab/runs/${jobId}/cancel/`, { method: "POST" });
      setJob(st);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  function reset() {
    setPhase("form");
    setJobId(null);
    setJob(null);
    setResult(null);
    setError(null);
  }

  if (!open) {
    return (
      <div style={{ ...box, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <div style={{ fontSize: "0.95rem", color: "#e5f4ff", fontWeight: 600 }}>
            {bi("Design & Test a hypothesis", "仮説を設計してテスト")}
          </div>
          <div style={{ fontSize: "0.76rem", color: "#94a3b8", marginTop: 2 }}>
            {bi(
              "Turn an idea into an editable test spec, run it, and get a deterministic verdict.",
              "アイデアを編集可能なテスト仕様にして実行し、決定論的な判定を得ます。"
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
        <div style={secHeader}>{bi("Design & Test", "設計とテスト")}</div>
        <button onClick={() => setOpen(false)} style={{ ...field, width: "auto", cursor: "pointer" }}>
          {bi("Hide", "隠す")}
        </button>
      </div>

      {error && (
        <div style={{ ...box, borderColor: "rgba(248,113,113,0.35)", color: "#f87171", fontSize: "0.82rem" }}>
          {error}
        </div>
      )}

      {phase === "form" && (
        <>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(170px, 1fr))", gap: "0.7rem" }}>
            <div style={{ gridColumn: "1 / -1" }}>
              <label style={label}>{bi("Title", "タイトル")}</label>
              <input style={field} value={title} onChange={(e) => setTitle(e.target.value)} />
            </div>
            <div style={{ gridColumn: "1 / -1" }}>
              <label style={label}>{bi("Hypothesis (falsifiable)", "仮説（反証可能）")}</label>
              <textarea style={{ ...field, minHeight: 54 }} value={hypothesis} onChange={(e) => setHypothesis(e.target.value)} />
            </div>
            <div>
              <label style={label}>{bi("Symbol", "銘柄")}</label>
              <input style={field} value={symbol} onChange={(e) => setSymbol(e.target.value)} />
            </div>
            <div>
              <label style={label}>{bi("Timeframe", "時間軸")}</label>
              <input style={field} value={timeframe} onChange={(e) => setTimeframe(e.target.value)} />
            </div>
            <div>
              <label style={label}>{bi("Rule family", "ルール系統")}</label>
              <select style={field} value={template} onChange={(e) => setTemplate(e.target.value)}>
                <option value="mean_reversion">mean_reversion</option>
                <option value="momentum">momentum</option>
                <option value="no_change">no_change</option>
              </select>
            </div>
            <div>
              <label style={label}>{bi("Baseline", "ベースライン")}</label>
              <select style={field} value={baseline} onChange={(e) => setBaseline(e.target.value)}>
                <option value="no_change">no_change</option>
                <option value="majority">majority</option>
                <option value="buy_and_hold">buy_and_hold</option>
              </select>
            </div>
            <div style={{ gridColumn: "1 / -1" }}>
              <label style={label}>{bi("Dataset (fixture)", "データセット（フィクスチャ）")}</label>
              <input style={field} value={datasetRef} onChange={(e) => setDatasetRef(e.target.value)} />
            </div>
            <div>
              <label style={label}>{bi("From", "開始")}</label>
              <input style={field} type="date" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} />
            </div>
            <div>
              <label style={label}>{bi("To (exclusive)", "終了（排他的）")}</label>
              <input style={field} type="date" value={dateTo} onChange={(e) => setDateTo(e.target.value)} />
            </div>
            <div>
              <label style={label}>{bi("Lookback", "ルックバック")}</label>
              <input style={field} type="number" value={lookback} onChange={(e) => setLookback(Number(e.target.value))} />
            </div>
            <div>
              <label style={label}>{bi("Cost / bar", "コスト/バー")}</label>
              <input style={field} type="number" step="0.00001" value={costPerBar} onChange={(e) => setCostPerBar(Number(e.target.value))} />
            </div>
            <div>
              <label style={label}>{bi("Edge margin (pp)", "エッジ余裕 (pp)")}</label>
              <input style={field} type="number" step="0.1" value={edgeMarginPp} onChange={(e) => setEdgeMarginPp(Number(e.target.value))} />
            </div>
            <div>
              <label style={label}>{bi("Min sample (bars)", "最小サンプル")}</label>
              <input style={field} type="number" value={minSample} onChange={(e) => setMinSample(Number(e.target.value))} />
            </div>
            <div>
              <label style={label}>{bi("Min trading days", "最小取引日数")}</label>
              <input style={field} type="number" value={minTradingDays} onChange={(e) => setMinTradingDays(Number(e.target.value))} />
            </div>
          </div>
          <div style={{ marginTop: "0.9rem" }}>
            <button onClick={() => setPhase("review")} style={{ ...field, width: "auto", cursor: "pointer", color: "#4ab3ff", fontWeight: 600 }}>
              {bi("Review →", "確認 →")}
            </button>
          </div>
        </>
      )}

      {phase === "review" && (
        <div>
          <div style={{ fontSize: "0.82rem", color: "#cbd5e1", lineHeight: 1.6 }}>
            <div><b>{symbol}</b> {timeframe} · {template} vs <b>{baseline}</b></div>
            <div>{bi("Window", "期間")}: {dateFrom} → {dateTo} ({bi("exclusive", "排他的")}) · {bi("dataset", "データセット")}: {datasetRef}</div>
            <div>{bi("Lookback", "ルックバック")} {lookback} · {bi("cost/bar", "コスト/バー")} {costPerBar}</div>
            <div>{bi("Gates", "判定基準")}: {bi("edge", "エッジ")} ≥ {edgeMarginPp}pp · {bi("min", "最小")} {minSample} {bi("bars", "バー")} / {minTradingDays} {bi("days", "日")} · {bi("cost-aware PnL > 0", "コスト考慮PnL > 0")}</div>
          </div>
          <div style={{ marginTop: "0.9rem", display: "flex", gap: "0.6rem" }}>
            <button onClick={() => setPhase("form")} style={{ ...field, width: "auto", cursor: "pointer" }}>
              {bi("← Edit", "← 編集")}
            </button>
            <button onClick={submit} disabled={busy} style={{ ...field, width: "auto", cursor: busy ? "default" : "pointer", color: "#86efac", fontWeight: 600 }}>
              {busy ? bi("Submitting…", "送信中…") : bi("Submit for testing", "テストを送信")}
            </button>
          </div>
        </div>
      )}

      {phase === "submitted" && (
        <div>
          <div style={{ fontSize: "0.82rem", color: "#cbd5e1", marginBottom: "0.6rem" }}>
            {bi("Run", "実行")} #{jobId} · {bi("status", "状態")}:{" "}
            <b style={{ color: job && TERMINAL.includes(job.status) ? "#e5f4ff" : "#fbbf24" }}>
              {job ? job.status : "queued"}
            </b>
            {job?.recovered && <span style={{ color: "#94a3b8" }}> · {bi("recovered", "回復済み")}</span>}
            {job && job.attempt_count > 1 && <span style={{ color: "#94a3b8" }}> · {bi("attempt", "試行")} {job.attempt_count}</span>}
          </div>

          {job && !TERMINAL.includes(job.status) && (
            <div style={{ fontSize: "0.76rem", color: "#94a3b8", marginBottom: "0.6rem" }}>
              {bi(
                "Queued on the durable research queue. It is drained by a bounded worker (not scheduled live in this build).",
                "永続的なリサーチキューに登録されました。バウンドされたワーカーが処理します（このビルドではライブ起動しません）。"
              )}
              <button onClick={cancel} style={{ ...field, width: "auto", cursor: "pointer", marginLeft: 10 }}>
                {bi("Cancel", "キャンセル")}
              </button>
            </div>
          )}

          {job?.status === "failed" && (
            <div style={{ color: "#f87171", fontSize: "0.82rem" }}>
              {bi("Failed", "失敗")}: {job.failure_reason || "unknown"}
            </div>
          )}

          {result && (
            <div style={{ ...box, marginBottom: 0 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: "0.6rem" }}>
                <span style={{
                  fontSize: "0.8rem", fontWeight: 700, color: verdictColor(result.verdict),
                  border: `1px solid ${verdictColor(result.verdict)}`, borderRadius: 999, padding: "2px 10px",
                }}>
                  {verdictLabel(result.verdict)}
                </span>
                <span style={{ fontSize: "0.72rem", color: "#64748b" }}>{result.evaluator_revision}</span>
              </div>
              <div style={{ fontSize: "0.82rem", color: "#cbd5e1", marginBottom: "0.7rem", lineHeight: 1.55 }}>
                {result.summary_text}
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: "0.6rem" }}>
                <Metric label={bi("Net expectancy/bar", "期待値/バー")} value={result.net_expectancy_after_costs.toExponential(2)} />
                <Metric label={bi("Uncertainty (SE)", "不確実性 (SE)")} value={result.uncertainty.toExponential(2)} />
                <Metric label={bi("Edge vs baseline", "ベース比エッジ")} value={`${result.edge_vs_baseline_pp.toFixed(2)}pp`} />
                <Metric label={bi("Cost-aware PnL", "コスト考慮PnL")} value={result.cost_aware_pnl.toFixed(4)} />
                <Metric label={bi("Max drawdown", "最大DD")} value={result.max_drawdown.toFixed(4)} />
                <Metric label={bi("Trades", "取引")} value={String(result.trade_count)} />
                <Metric label={bi("Sample bars", "サンプルバー")} value={String(result.sample_bars)} />
                <Metric label={bi("Trading days", "取引日数")} value={String(result.trading_days)} />
                <Metric label={bi("Accuracy", "精度")} value={`${(result.accuracy * 100).toFixed(2)}%`} />
                <Metric label={`${bi("Baseline", "ベースライン")} (${result.baseline_label})`} value={`${(result.baseline_accuracy * 100).toFixed(2)}%`} />
                <Metric label={bi("Attempts", "試行回数")} value={String(result.attempt_count)} />
              </div>

              <div style={{ marginTop: "0.8rem" }}>
                <div style={label}>{bi("Cost sensitivity", "コスト感応度")}</div>
                <div style={{ fontSize: "0.78rem", color: "#cbd5e1" }}>
                  {Object.entries(result.cost_sensitivity).map(([k, v]) => `${k}: ${v.toFixed(4)}`).join("   ·   ")}
                </div>
              </div>

              <DetailList title={bi("Tested assumptions", "検証した前提")} items={result.tested_assumptions} />
              <DetailList title={bi("Data limitations", "データの限界")} items={result.data_limitations} />

              <div style={{ fontSize: "0.68rem", color: "#475569", marginTop: "0.6rem" }}>
                {bi("digest", "ダイジェスト")}: {result.result_digest.slice(0, 16)}…
              </div>
            </div>
          )}

          <div style={{ marginTop: "0.8rem" }}>
            <button onClick={reset} style={{ ...field, width: "auto", cursor: "pointer" }}>
              {bi("New test", "新しいテスト")}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function Metric({ label: lbl, value }: { label: string; value: string }) {
  return (
    <div>
      <div style={{ fontSize: "0.68rem", color: "#8aa0bd" }}>{lbl}</div>
      <div style={{ fontSize: "0.92rem", color: "#e5f4ff", fontVariantNumeric: "tabular-nums" }}>{value}</div>
    </div>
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
