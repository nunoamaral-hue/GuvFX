"use client";

// =============================================================================
// PX-2.4 — Dashboard Alignment: translate intelligence into human understanding.
//
// Aligns the live dashboard with PX Design Principles v1 + PX Dashboard
// Reference Design v1. Frontend-only — reuses existing read APIs, no backend,
// no new models/migrations, no execution, no mutations.
//
// Cards (DOM order = mobile priority): Header + status card · Performance
// Snapshot · Market Focus + Your Strategies · Intelligence Row (Opportunity
// Radar · Key Events · Research Evidence). Every visual
// answers a question; technical terms are translated to human language
// (technical state kept as secondary/tooltip).
// =============================================================================

import { useEffect, useState } from "react";
import Link from "next/link";
import { useLang } from "@/components/AppShell";
import { OpenTradesPanel } from "@/components/dashboard/OpenTradesPanel";
import { WithdrawalIntelligenceSection } from "@/components/dashboard/WithdrawalIntelligenceSection";
import { PortfolioScopeSelector } from "@/components/dashboard/PortfolioScopeSelector";
import type { PortfolioSummary, UsdAggregate, AggregateState } from "@/types/portfolio";
import { localeFor, type Lang } from "@/lib/i18n";
import {
  formatCustomerAccountDisplay,
  localizeActiveBetaCopy,
  localizeBackendCustomerText,
  localizeControlledEnum,
} from "@/lib/active-beta-i18n";
import { apiFetch } from "@/lib/api";
import { realizedMoneyView } from "@/lib/realized-fx";
import { Badge } from "@/components/ui/Badge";
import { LocalizedBetaSurface } from "@/components/i18n/LocalizedBetaSurface";

// ─── Types ───
type Strategy = { id: number; name: string; symbol_universe?: string; is_active?: boolean };
type Account = { id: number; name: string; broker_name?: string; account_number?: string; is_active?: boolean };
type ObservedStats = { total_trades: number; win_rate_pct: number; max_drawdown_pct: number; net_pnl_total: number; longest_loss_streak?: number; wins?: number; losses?: number };
type BalancePoint = { balance_after_trade: number; net_pnl_money?: number };
type Perf = { mt5_balance_current?: number | null; mt5_equity_current?: number | null; currency?: string; observed_stats?: ObservedStats; balance_series?: BalancePoint[] };
type MarketStateCtx = { trend_state?: string; volatility_state?: string; volatility_expansion?: string; breakout_state?: string; risk_tone?: string | null; news_impact?: string; regime?: string; asset_class?: string };
type MarketState = { current_state: string; confidence: string; supporting_evidence: string[]; context?: MarketStateCtx };
type PrefStrategy = { name: string; family: string; suitability: string; kb_avg_quality: number | null; kb_observations: number };
type Selection = {
  ok?: boolean; market_state?: MarketState;
  preferred_families?: { family: string; label: string; suitability: string }[];
  preferred_strategies?: PrefStrategy[];
  confidence?: string; rationale?: string[]; warnings?: string[];
};
// ─── RX-2 Reliability Core — trading-health drives the header trading status.
// Operator alerts/recommendations (e.g. FORCE_FAIL_JOB) are intentionally NOT
// rendered here; future placement: Admin / Operations / Reliability screen.
type RxHealth = { ok?: boolean; state?: string; can_trade?: boolean; reasons?: string[]; computed_at?: string };

// ─── Style ───
const glass: React.CSSProperties = { borderRadius: 14, border: "1px solid rgba(74,179,255,0.12)", background: "linear-gradient(135deg, rgba(10,15,40,0.95) 0%, rgba(5,8,22,0.98) 100%)", padding: "1.1rem 1.25rem" };
const heroGlass: React.CSSProperties = { ...glass, border: "1px solid rgba(74,179,255,0.28)", background: "linear-gradient(135deg, rgba(13,20,52,0.96) 0%, rgba(6,10,26,0.98) 100%)" };
const secHeader: React.CSSProperties = { fontSize: "0.72rem", color: "#94a3b8", textTransform: "uppercase", letterSpacing: "0.05em", fontWeight: 600, marginBottom: "0.7rem" };
const muted: React.CSSProperties = { fontSize: "0.78rem", color: "#94a3b8" };
const microLabel: React.CSSProperties = { fontSize: "0.68rem", color: "#94a3b8", textTransform: "uppercase", letterSpacing: "0.04em", marginBottom: 3 };
const selStyle: React.CSSProperties = { padding: "0.4rem 0.7rem", background: "#0f172a", border: "1px solid #334155", borderRadius: 8, color: "#e5f4ff", fontSize: "0.9rem" };
const actionLink: React.CSSProperties = { fontSize: "0.8rem", border: "1px solid rgba(74,179,255,0.4)", borderRadius: 8, padding: "5px 12px", color: "#4ab3ff", textDecoration: "none", display: "inline-block" };

const COMMON = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "USDCAD", "BTCUSD", ".US30Cash"];
const LS_KEY = "guvfx.focus.symbol";

function money(lang: Lang, n: number | null | undefined, ccy = "") {
  if (n == null) return "—";
  return (n < 0 ? "-" : "") + (ccy ? ccy + " " : "$") + Math.abs(n).toLocaleString(localeFor(lang), { maximumFractionDigits: 2 });
}
function nowClock(lang: Lang, date: Date) { return date.toLocaleTimeString(localeFor(lang), { hour: "2-digit", minute: "2-digit" }); }
function greeting() { const h = new Date().getHours(); return h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening"; }
function observedPnlSummary(lang: Lang, value: string, trades?: number): string {
  if (lang === "ja") return `観測損益: ${value}${trades ? `（${trades}件の取引）` : ""}`;
  return `Observed PnL: ${value}${trades ? ` (${trades} trades)` : ""}`;
}

// ─── Honest-aggregate presentation (EN/JA) ───
// A USD aggregate that dropped EVERY eligible account must read as an explicit state, NEVER a measured "$0". The
// backend supplies a machine `state` (+ safe `reason` category); we render the human label here. The three labels
// mirror the backend contract: "Unavailable" (all excluded), "Partial — currency conversion unavailable",
// "Partial — stale or missing account data". Only `currency_unconvertible` maps to the currency label; every other
// reason (stale/missing/read_refused/mixed) is "stale or missing account data".
function aggregateStateLabel(lang: Lang, state: AggregateState | undefined, reason?: string | null): string {
  if (state === "UNAVAILABLE") return lang === "ja" ? "利用不可" : "Unavailable";
  if (state === "PARTIAL") {
    return reason === "currency_unconvertible"
      ? (lang === "ja" ? "一部 — 通貨換算が利用できません" : "Partial — currency conversion unavailable")
      : (lang === "ja" ? "一部 — 口座データが古いか取得できません" : "Partial — stale or missing account data");
  }
  return "";
}
// ─── Metrics-specific state label ───
// The realized-performance aggregate (Net PnL / Win Rate / Profit Factor / Max Drawdown / Expectancy) excludes a
// non-USD account because closed-trade P&L is NOT point-in-time convertible — unlike CURRENT equity, which IS
// converted (via the disclosed GBP→USD rate) and shown in full. So the performance strip must NOT borrow the
// equity tile's "currency conversion unavailable" wording: the rate is available and used for equity; the realized
// figures are simply not converted. Honest, specific wording (distinguishes a currency exclusion from a stale/
// missing-data partial and from a true "no eligible account" unavailable).
function metricsStateLabel(lang: Lang, state: AggregateState | undefined, reason?: string | null): string {
  if (state === "UNAVAILABLE") {
    // Denomination-neutral (ADR-0122): the excluded accounts may be a KNOWN non-USD currency with no vetted rate OR
    // an account whose currency could not be established at all — so the copy must not assert "non-USD".
    return reason === "currency_unconvertible"
      ? (lang === "ja" ? "利用不可 — 確定実績をUSDで表示できません" : "Unavailable — realized P&L can't be shown in USD")
      : (lang === "ja" ? "利用不可" : "Unavailable");
  }
  if (state === "PARTIAL") {
    return reason === "currency_unconvertible"
      ? (lang === "ja" ? "一部 — 確定実績をUSDで表示できない口座を除外" : "Partial — accounts whose realized P&L can't be shown in USD are excluded")
      : (lang === "ja" ? "一部 — 口座データが古いか取得できません" : "Partial — stale or missing account data");
  }
  return "";
}
// Tooltip detail = the state label plus the honest account split (requirement 3: included vs excluded).
function aggregateStateTitle(lang: Lang, agg: UsdAggregate): string {
  const inc = agg.included_count ?? agg.converted_count ?? 0;
  const exc = agg.excluded_count ?? (agg.unconverted?.length ?? 0);
  const label = aggregateStateLabel(lang, agg.state, agg.reason);
  const counts = lang === "ja" ? `対象 ${inc}口座 / 除外 ${exc}口座` : `${inc} included · ${exc} excluded`;
  return label ? `${label} · ${counts}` : counts;
}
// Render a USD aggregate as either its measured number (with a PARTIAL asterisk) or an explicit state label — and
// never call .toLocaleString on a null (UNAVAILABLE) total.
function usdAggregateView(lang: Lang, agg: UsdAggregate | null | undefined): { text: string; title?: string } {
  if (!agg) return { text: "—" };
  if (agg.total_usd == null || agg.state === "UNAVAILABLE") {
    return { text: aggregateStateLabel(lang, "UNAVAILABLE", agg.reason), title: aggregateStateTitle(lang, agg) };
  }
  const n = `$${agg.total_usd.toLocaleString(localeFor(lang), { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  const partial = agg.state === "PARTIAL" || agg.basis === "PARTIAL";
  return { text: partial ? `${n} *` : n, title: partial ? aggregateStateTitle(lang, agg) : undefined };
}

// ─── Phase 2: Human translation layer (market state → Market Mood) ───
type Mood = { label: string; color: string; badge: "green" | "yellow" | "red" | "blue" | "gray"; icon: string };
function marketMood(state: string | undefined, ctx?: MarketStateCtx): Mood {
  const dir = ctx?.trend_state || "";
  const up = dir.includes("up"), down = dir.includes("down");
  switch (state) {
    case "NEWS_SHOCK": return { label: "High Risk", color: "#fca5a5", badge: "red", icon: "alert-triangle" };
    case "VOLATILITY_EXPANSION": return { label: "Active · Volatile", color: "#fbbf24", badge: "yellow", icon: "activity" };
    case "VOLATILITY_CONTRACTION": return { label: "Quiet", color: "#93c5fd", badge: "blue", icon: "wave-saw-tool" };
    case "TREND_EXPANSION": return up ? { label: "Trending · Bullish", color: "#86efac", badge: "green", icon: "trending-up" }
      : down ? { label: "Trending · Bearish", color: "#fca5a5", badge: "red", icon: "trending-down" }
      : { label: "Trending", color: "#93c5fd", badge: "blue", icon: "trending-up" };
    case "TREND_EXHAUSTION": return { label: "Sideways · Momentum Fading", color: "#fbbf24", badge: "yellow", icon: "wave-sine" };
    case "RANGE_COMPRESSION": return { label: "Quiet", color: "#93c5fd", badge: "blue", icon: "arrows-minimize" };
    case "RANGE_EXPANSION": return { label: "Active", color: "#fbbf24", badge: "yellow", icon: "arrows-maximize" };
    case "RISK_ON": return { label: "Risk-On", color: "#86efac", badge: "green", icon: "mood-smile" };
    case "RISK_OFF": return { label: "Risk-Off", color: "#fca5a5", badge: "red", icon: "mood-nervous" };
    default: return { label: "Unclear", color: "#94a3b8", badge: "gray", icon: "help-circle" };
  }
}
// Short human phrase for the technical state (small metadata line)
function stateHuman(state: string): string {
  switch (state) {
    case "NEWS_SHOCK": return "news event nearby";
    case "VOLATILITY_EXPANSION": return "volatility picking up";
    case "VOLATILITY_CONTRACTION": return "volatility settling";
    case "TREND_EXPANSION": return "trend strengthening";
    case "TREND_EXHAUSTION": return "momentum fading";
    case "RANGE_COMPRESSION": return "range tightening";
    case "RANGE_EXPANSION": return "range widening";
    case "RISK_ON": return "risk appetite rising";
    case "RISK_OFF": return "risk appetite falling";
    default: return state.replace(/_/g, " ").toLowerCase();
  }
}
// Plain-English secondary detail from technical context (shown small / tooltip only)
function moodDetail(state: string | undefined, ctx?: MarketStateCtx): string {
  const parts: string[] = [];
  if (state) parts.push(state.replace(/_/g, " ").toLowerCase());
  if (ctx?.risk_tone) parts.push(ctx.risk_tone === "RISK_ON" ? "risk-on tone" : "risk-off tone");
  return parts.join(" · ");
}

// ─── Phase 5: Research confidence (observation count → human) ───
type ConfidenceLevel = "none" | "limited" | "moderate" | "stronger";
type Conf = { level: ConfidenceLevel; label: string; color: "green" | "blue" | "yellow" | "gray"; note: string };
function researchConfidence(lang: Lang, n: number | undefined | null, avgQuality?: number | null): Conf {
  const c = n || 0;
  const obs = `${c} similar historical observation${c === 1 ? "" : "s"}`;
  const q = avgQuality != null ? ` · average past quality ${avgQuality}%` : "";
  const jaEvidence = `類似する過去の観測${c}件に基づきます${avgQuality != null ? `（過去データの平均品質 ${avgQuality}%）` : ""}。`;
  if (c === 0) return {
    level: "none",
    label: lang === "ja" ? "根拠データなし" : "No evidence yet",
    color: "gray",
    note: lang === "ja" ? "類似する過去の観測データはまだありません。" : "No similar historical observations recorded for this setup yet.",
  };
  if (c <= 2) return {
    level: "limited",
    label: lang === "ja" ? "限定的な根拠" : "Limited evidence",
    color: "yellow",
    note: lang === "ja" ? `${jaEvidence} 初期的な参考情報として扱ってください。` : `Based on ${obs}${q}. Treat as early/indicative only.`,
  };
  if (c <= 9) return {
    level: "moderate",
    label: lang === "ja" ? "中程度の信頼度" : "Moderate confidence",
    color: "blue",
    note: lang === "ja" ? jaEvidence : `Based on ${obs}${q}.`,
  };
  return {
    level: "stronger",
    label: lang === "ja" ? "比較的高い信頼度" : "Stronger confidence",
    color: "green",
    note: lang === "ja" ? jaEvidence : `Based on ${obs}${q}.`,
  };
}

// ─── Symbol → relevant currencies (Key Events context) ───
function currenciesFor(sym: string): string[] {
  const s = (sym || "").toUpperCase();
  if (s.startsWith("XAU") || s.includes("GOLD")) return ["USD", "Gold / macro"];
  if (s.startsWith("BTC") || s.includes("US30") || s.includes("NAS") || s.includes("SPX")) return ["USD", "Risk sentiment"];
  const m = s.match(/^([A-Z]{3})([A-Z]{3})$/);
  if (m) return [m[1], m[2]];
  return ["USD"];
}

// ─── Layer 3: Human market identity (display only — raw symbol stays in data logic) ───
const CCY_FLAG: Record<string, string> = { USD: "🇺🇸", EUR: "🇪🇺", GBP: "🇬🇧", JPY: "🇯🇵", CAD: "🇨🇦", AUD: "🇦🇺", NZD: "🇳🇿", CHF: "🇨🇭" };
const MARKET_IDS: { test: RegExp; name: string; glyph: string; cls: "index" | "gold" | "fx" | "btc" | "eth" }[] = [
  { test: /US30/i, name: "Dow Jones", glyph: "🇺🇸", cls: "index" },
  { test: /NAS100|NDX|USTEC/i, name: "Nasdaq 100", glyph: "🇺🇸", cls: "index" },
  { test: /SPX|US500/i, name: "S&P 500", glyph: "🇺🇸", cls: "index" },
  { test: /^XAU|GOLD/i, name: "Gold", glyph: "🪙", cls: "gold" },
  { test: /^EURUSD/i, name: "Euro / US Dollar", glyph: "🇪🇺 🇺🇸", cls: "fx" },
  { test: /^GBPUSD/i, name: "British Pound / US Dollar", glyph: "🇬🇧 🇺🇸", cls: "fx" },
  { test: /^USDJPY/i, name: "US Dollar / Japanese Yen", glyph: "🇺🇸 🇯🇵", cls: "fx" },
  { test: /^USDCAD/i, name: "US Dollar / Canadian Dollar", glyph: "🇺🇸 🇨🇦", cls: "fx" },
  { test: /^AUDUSD/i, name: "Australian Dollar / US Dollar", glyph: "🇦🇺 🇺🇸", cls: "fx" },
  { test: /^NZDUSD/i, name: "New Zealand Dollar / US Dollar", glyph: "🇳🇿 🇺🇸", cls: "fx" },
  { test: /^USDCHF/i, name: "US Dollar / Swiss Franc", glyph: "🇺🇸 🇨🇭", cls: "fx" },
  { test: /^BTC/i, name: "Bitcoin / US Dollar", glyph: "₿", cls: "btc" },
  { test: /^ETH/i, name: "Ethereum / US Dollar", glyph: "Ξ", cls: "eth" },
];
const MARKET_BG: Record<string, string> = {
  index: "linear-gradient(135deg, rgba(59,130,246,0.16) 0%, rgba(127,29,29,0.12) 100%)",
  gold: "linear-gradient(135deg, rgba(212,175,55,0.18) 0%, rgba(120,80,20,0.10) 100%)",
  fx: "linear-gradient(135deg, rgba(74,179,255,0.14) 0%, rgba(15,23,42,0.35) 100%)",
  btc: "linear-gradient(135deg, rgba(247,147,26,0.15) 0%, rgba(60,35,8,0.14) 100%)",
  eth: "linear-gradient(135deg, rgba(139,92,246,0.15) 0%, rgba(30,20,60,0.18) 100%)",
};
function marketIdentity(sym: string): { name: string; glyph: string; bg: string } {
  const hit = MARKET_IDS.find((m) => m.test.test(sym));
  if (hit) return { name: hit.name, glyph: hit.glyph, bg: MARKET_BG[hit.cls] };
  const m = (sym || "").toUpperCase().match(/^([A-Z]{3})([A-Z]{3})$/);
  if (m && CCY_FLAG[m[1]] && CCY_FLAG[m[2]]) return { name: `${m[1]} / ${m[2]}`, glyph: `${CCY_FLAG[m[1]]} ${CCY_FLAG[m[2]]}`, bg: MARKET_BG.fx };
  return { name: sym, glyph: "", bg: MARKET_BG.fx };
}
function marketName(lang: Lang, sym: string): string {
  return localizeActiveBetaCopy(lang, marketIdentity(sym).name);
}

// ─── Layer 3: Simple mood (Bull / Sideways / Bear) — display mapping over existing state ───
type SimpleMoodKey = "Bull" | "Sideways" | "Bear";
type SimpleMood = { key: SimpleMoodKey; label: string; color: string; badge: "green" | "blue" | "red"; desc: string; why: string };
function simpleMood(state: string | undefined, ctx?: MarketStateCtx, lang: Lang = "en"): SimpleMood {
  const dir = ctx?.trend_state || "";
  const up = dir.includes("up"), down = dir.includes("down");
  let key: SimpleMoodKey = "Sideways";
  if ((state === "TREND_EXPANSION" && up) || state === "RISK_ON") key = "Bull";
  else if ((state === "TREND_EXPANSION" && down) || state === "RISK_OFF") key = "Bear";

  const copy = {
    Bull: {
      color: "#86efac", badge: "green" as const,
      desc: "Buyers are currently in control and trend conditions remain supportive. Price has been holding upward structure rather than giving it back.",
      why: "Market pressure is leaning upward. Momentum-based research may deserve attention, but confirmation still matters.",
    },
    Bear: {
      color: "#fca5a5", badge: "red" as const,
      desc: "Sellers are currently in control and downside pressure remains dominant. Price has been losing ground rather than recovering it.",
      why: "Market pressure is leaning downward. Defensive or downside research may deserve attention, but confirmation still matters.",
    },
    Sideways: {
      color: "#93c5fd", badge: "blue" as const,
      desc: "Buyers and sellers are balanced and price is spending more time inside established ranges than breaking away from them.",
      why: "Buyers and sellers are roughly balanced — price is not showing a clear directional bias. Confirmation matters more than direction right now.",
    },
  }[key];

  return {
    key,
    label: localizeActiveBetaCopy(lang, key),
    color: copy.color,
    badge: copy.badge,
    desc: localizeActiveBetaCopy(lang, copy.desc),
    why: localizeActiveBetaCopy(lang, copy.why),
  };
}

// ─── GuvFX Mood Icons — proprietary inline SVG set (shared ring, wave motif varies) ───
function MoodIcon({ mood, lang, size = 40 }: { mood: SimpleMoodKey; lang: Lang; size?: number }) {
  // Muted institutional palette — intentionally softer than state text colors
  const c = mood === "Bull" ? "#5fc88f" : mood === "Bear" ? "#e07a6e" : "#d4a843";
  const motif =
    mood === "Bull" ? "M10 27 C14 27, 16 21.5, 20 18.5 C24 15.5, 26 13.5, 30 12.5"
    : mood === "Bear" ? "M10 12.5 C14 12.5, 16 18, 20 21 C24 24, 26 26.5, 30 27.5"
    : "M9 20 C12 13.5, 16 13.5, 20 20 C24 26.5, 28 26.5, 31 20";
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" role="img" aria-label={localizeActiveBetaCopy(lang, `${mood} market mood`)} style={{ display: "block" }}>
      <circle cx="20" cy="20" r="17" fill="rgba(255,255,255,0.02)" stroke={c} strokeOpacity="0.4" strokeWidth="1.5" />
      <path d={motif} fill="none" stroke={c} strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

// Opportunity proxy (NOT a signal): Watching / Developing / Worth Researching
function proxy(sel: Selection): { label: string; color: "green" | "blue" | "gray" } {
  const state = sel.market_state?.current_state;
  const top = (sel.preferred_strategies || [])[0];
  if (!top || state === "NEWS_SHOCK") return { label: "Watching", color: "gray" };
  const hasEvidence = (top.kb_observations || 0) >= 3 && top.kb_avg_quality != null;
  if (top.suitability === "HIGH" && hasEvidence) return { label: "Worth researching", color: "green" };
  if (top.suitability === "HIGH" || top.suitability === "MEDIUM") return { label: "Developing", color: "blue" };
  return { label: "Watching", color: "gray" };
}

function symbolOptions(strategies: Strategy[], last: string | null): string[] {
  const assigned = new Set<string>();
  for (const s of strategies) (s.symbol_universe || "").split(/[,;\s]+/).forEach((x) => { const v = x.trim(); if (v) assigned.add(v); });
  const ordered: string[] = [];
  // Strip list-literal artifacts from symbol_universe (e.g. "['EURUSD']" → "EURUSD")
  const push = (raw: string) => { const v = raw.replace(/[[\]'"]/g, ""); if (v && !ordered.includes(v)) ordered.push(v); };
  if (last) push(last);
  [...assigned].forEach(push);
  COMMON.forEach(push);
  return ordered;
}

// ─── Small UI helpers ───
function Info({ text }: { text: string }) {
  return <i className="ti ti-info-circle" title={text} aria-label={text} role="img" style={{ fontSize: 13, color: "#64748b", cursor: "help", marginLeft: 4, verticalAlign: "middle" }} />;
}
// Visible help dot (Tabler webfont is missing site-wide, so icon-font classes render empty)
function InfoDot({ text }: { text: string }) {
  return (
    <span title={text} aria-label={text} role="img" style={{ display: "inline-flex", alignItems: "center", justifyContent: "center", width: 13, height: 13, borderRadius: 999, border: "1px solid #475569", color: "#94a3b8", fontSize: 9, fontFamily: "Georgia, serif", fontStyle: "italic", lineHeight: 1, marginLeft: 5, verticalAlign: "middle", cursor: "help", flexShrink: 0 }}>i</span>
  );
}
// Small section glyph (visible text symbol — same webfont constraint)
function SecGlyph({ sym, color }: { sym: string; color: string }) {
  return <span aria-hidden="true" style={{ color, marginRight: 5, fontSize: "0.72rem" }}>{sym}</span>;
}
function Sparkline({ values, color = "#86efac", w = 150, h = 30 }: { values: number[]; color?: string; w?: number; h?: number }) {
  if (!values || values.length < 2) return <div style={{ height: h }} aria-hidden />;
  const min = Math.min(...values), max = Math.max(...values), range = max - min || 1;
  // Inset vertically so the thicker stroke isn't clipped at extremes
  const yFor = (v: number) => 3 + (h - 6) - ((v - min) / range) * (h - 6);
  const pts = values.map((v, i) => `${(i / (values.length - 1)) * w},${yFor(v)}`).join(" ");
  return (
    <svg viewBox={`0 0 ${w} ${h}`} style={{ width: "100%", height: h, display: "block" }} preserveAspectRatio="none" role="img" aria-label="equity trend">
      <line x1="0" y1={yFor(values[0])} x2={w} y2={yFor(values[0])} stroke="rgba(148,163,184,0.25)" strokeWidth="1" strokeDasharray="4 4" vectorEffect="non-scaling-stroke" />
      <polyline points={pts} fill="none" stroke={color} strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" vectorEffect="non-scaling-stroke" />
    </svg>
  );
}
function MetricTile({ label, value, sub, subColor, info }: { label: string; value: React.ReactNode; sub?: string; subColor?: string; info?: string }) {
  return (
    <div style={{ minWidth: 0 }}>
      <div style={{ ...microLabel, fontSize: "0.64rem", marginBottom: 3, whiteSpace: "nowrap" }}>{label}{info && <Info text={info} />}</div>
      <div style={{ fontSize: "1.05rem", fontWeight: 700, color: "#f0f6ff", lineHeight: 1.2, letterSpacing: "-0.01em", whiteSpace: "nowrap" }}>{value}</div>
      {sub && <div style={{ fontSize: "0.68rem", color: subColor || "#64748b", marginTop: 2, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{sub}</div>}
    </div>
  );
}

// Stable, module-level presentational card (uses only its props + module constants), so it is not
// re-created on every render (react-hooks/static-components).
function SectionCard({ icon, title, info, children, action, style }: { icon: string; title: string; info?: string; children: React.ReactNode; action?: { href: string; label: string }; style?: React.CSSProperties }) {
  return (
    <div style={{ ...glass, ...style }}>
      <div style={{ ...secHeader, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <span><i className={`ti ti-${icon}`} aria-hidden="true" style={{ marginRight: 6 }} />{title}{info && <Info text={info} />}</span>
        {action && <Link href={action.href} style={{ fontSize: "0.7rem", color: "#4ab3ff", textTransform: "none", fontWeight: 400, textDecoration: "none" }}>{action.label} →</Link>}
      </div>
      {children}
    </div>
  );
}

const SCOPE_LS = "guvfx.dashboard.scope";
// Client-side deadline for the portfolio summary read (fans out across accounts server-side). Bounds the pending
// state so a slow/unreachable account can never leave the equity/daily/performance cards blank ("—") forever.
const SUMMARY_TIMEOUT_MS = 18_000;

export default function DashboardPage() {
  const lang = useLang();
  const [firstName, setFirstName] = useState<string | null>(null);
  // Portfolio scope: "ALL" (default, whole portfolio) or a specific owned account id (as string). Drives the whole
  // dashboard. Persisted per-browser (a convenience only; never a security boundary — the backend enforces ownership).
  // Lazy initialiser (not an effect) reads the stored scope without a synchronous setState-in-effect.
  const [scope, setScope] = useState<string>(() => {
    if (typeof window === "undefined") return "ALL";
    try { return localStorage.getItem(SCOPE_LS) || "ALL"; } catch { return "ALL"; }
  });
  const changeScope = (s: string) => {
    setScope(s);
    try { localStorage.setItem(SCOPE_LS, s); } catch { /* ignore */ }
  };
  // Portfolio summary for the current scope. The payload echoes its scope, so we only render it when it matches the
  // selected scope (a stale-scope response can never drive the header). No synchronous reset in the effect body.
  const [portfolio, setPortfolio] = useState<PortfolioSummary | null>(null);
  // Distinguish "still loading" from "load failed/timed out": both leave `portfolio` null, so without this a
  // failed/timed-out ALL summary is indistinguishable from pending and the cards sit on "—" indefinitely. We
  // record the SCOPE that failed (set only inside the async then/catch — never synchronously in the effect body,
  // which React discourages) and derive the flag by matching the current scope, so a stale error from a previous
  // scope can never show for a newly-selected one.
  const [summaryErrorScope, setSummaryErrorScope] = useState<string | null>(null);
  useEffect(() => {
    let live = true;
    const forScope = scope;
    apiFetch<PortfolioSummary>(`/api/analytics/portfolio/summary/?scope=${encodeURIComponent(scope)}`, {}, SUMMARY_TIMEOUT_MS)
      .then((p) => { if (live) { setPortfolio(p || null); setSummaryErrorScope(null); } })
      .catch(() => { if (live) { setPortfolio(null); setSummaryErrorScope(forScope); } });
    return () => { live = false; };
  }, [scope]);
  // Only trust the summary when it belongs to the current scope (guards the scope-change window).
  const portfolioForScope = portfolio && String(portfolio.scope) === String(scope) ? portfolio : null;
  const summaryError = summaryErrorScope === scope;   // the CURRENT scope's summary fetch failed/timed out
  // Truthful equity curve from the durable snapshot ledger (ALL = portfolio curve; account = that account's curve).
  // Empty/one-point ledger -> state BUILDING/SINGLE so the UI shows "history is building", never a fake trend.
  // Per-point COVERAGE provenance (ADR-0100) so a portfolio curve stitched from a VARYING account subset is not
  // misread as a smooth whole-portfolio line: ``present``/``total`` = accounts contributing to that point; a
  // ``PARTIAL`` basis means some in-scope account was stale/unconvertible at that bucket (never fabricated).
  type EquityCurve = {
    state?: string; count?: number; accounts?: number;
    points?: { equity_usd?: number; equity?: number | null; basis?: string; present?: number; total?: number }[];
  };
  const [eqCurve, setEqCurve] = useState<{ forScope: string; data: EquityCurve } | null>(null);
  useEffect(() => {
    let live = true;
    const forScope = scope;
    apiFetch<EquityCurve>(`/api/analytics/portfolio/equity-curve/?scope=${encodeURIComponent(scope)}`, {}, SUMMARY_TIMEOUT_MS)
      .then((d) => { if (live) setEqCurve({ forScope, data: d || {} }); })
      .catch(() => { if (live) setEqCurve({ forScope, data: {} }); });
    return () => { live = false; };
  }, [scope]);
  // Per-account performance (trade-history) and today's realized P/L. Each result carries the account id it
  // describes, so a scope change can never briefly show the previous account's numbers (H2): they are trusted
  // below only when acctId === the scoped primary account.
  const [perfState, setPerfState] = useState<{ acctId: number; data: Perf | null } | null>(null);
  const [dailyState, setDailyState] = useState<{ acctId: number; value: number | null } | null>(null);
  // Opportunity Radar — cross-market rows from the existing strategy-selection endpoint
  const [radarRows, setRadarRows] = useState<{ sym: string; category: string; catColor: "green" | "blue" | "gray" | "red" | "yellow"; note: string; conf: string; confLevel: number }[]>([]);

  // RX-2 trading health — authoritative trader-facing availability (header status source). Fetched ACCOUNT-scoped
  // below (keyed on the selected account), not once-on-mount: a global/no-account fetch returned UNKNOWN for a beta
  // member (IDOR scoping) and GLOBAL operator health for staff — neither reflects the selected account.
  const [tradingHealth, setTradingHealth] = useState<RxHealth | null>(null);
  const [strategies, setStrategies] = useState<Strategy[]>([]);
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [normFlag, setNormFlag] = useState<string | null>(null);
  const [syncedAt, setSyncedAt] = useState<Date | null>(null);
  const [bootLoaded, setBootLoaded] = useState(false);

  // TB-4 (Trusted Beta) — the truthful per-account status machine (Awaiting → Validating → Runtime
  // Pending → Ready → Active). Sourced from /api/onboarding/account-status/ (owner-scoped, and — unlike
  // reliability trading-health — it does NOT need a reliability snapshot, so it renders for a beta
  // account that has no runtime yet). Keyed on `accounts` so it re-fetches when the primary changes.
  type AcctStatus = { overall?: string; stages?: { key: string; label: string; state: string; detail?: string }[] };
  const [acctStatus, setAcctStatus] = useState<AcctStatus | null>(null);

  // ── Scope resolution (H2) ── A specific scope selects THAT owned account as the primary for every per-account
  // card; ALL scope keeps a default primary for the few cards that still need one, while the header, summary and
  // Performance Snapshot show the whole portfolio. Declared here so the scope-keyed effects below can depend on it.
  const scopedAcct = scope !== "ALL" ? accounts.find((a) => String(a.id) === scope) : undefined;
  const primaryAcct = scopedAcct || accounts.find((a) => a.is_active) || accounts[0];
  const isAll = scope === "ALL";

  // Setup/onboarding status follows the SELECTED account (M6), not always the boot primary.
  useEffect(() => {
    const id = primaryAcct?.id;
    if (!id) return;   // no primary yet — leave state as-is (never a synchronous setState here)
    apiFetch<AcctStatus>(`/api/onboarding/account-status/?account_id=${id}`, {})
      .then((s) => setAcctStatus(s || null)).catch(() => setAcctStatus(null));
  }, [primaryAcct?.id]);

  // RX-2 trading-health, ACCOUNT-scoped: for a specific account pass its account_id (IDOR-safe, owner-scoped);
  // for ALL scope fetch portfolio/global. Re-fetches on scope change so the header status reflects the selection.
  useEffect(() => {
    const id = isAll ? null : primaryAcct?.id;
    if (!isAll && !id) return;   // specific scope with no primary yet — leave as-is
    const path = id ? `/api/reliability/trading-health/?account_id=${id}` : "/api/reliability/trading-health/";
    apiFetch<RxHealth>(path, {}).then((h) => setTradingHealth(h || null)).catch(() => setTradingHealth(null));
  }, [primaryAcct?.id, isAll]);

  // Per-account performance + today's realized P/L for the SELECTED account (H2). Keyed on the scoped primary so a
  // scope change refetches; each result is tagged with its account id and trusted only for that account below, so a
  // non-primary selection never shows the previous account's money.
  useEffect(() => {
    const id = primaryAcct?.id;
    if (!id) return;
    apiFetch<Perf>(`/api/analytics/trade-history/?account_id=${id}`, {})
      .then((p) => { setPerfState({ acctId: id, data: p || null }); setSyncedAt(new Date()); })
      .catch(() => { setPerfState({ acctId: id, data: null }); setSyncedAt(new Date()); });
    apiFetch<{ series?: { date: string; net_pnl: number }[] }>(`/api/analytics/daily-pnl/?account_id=${id}&days=1`, {})
      .then((d) => {
        const today = new Date().toISOString().slice(0, 10);
        const row = (d?.series || []).find((s) => s.date === today);
        setDailyState({ acctId: id, value: row ? row.net_pnl : 0 });
      })
      .catch(() => setDailyState({ acctId: id, value: null }));
  }, [primaryAcct?.id]);

  const [options, setOptions] = useState<string[]>([]);
  const [symbol, setSymbol] = useState("");
  const [selection, setSelection] = useState<Selection | null>(null);
  const [selLoading, setSelLoading] = useState(false);
  const [selAt, setSelAt] = useState<Date | null>(null);
  const [prevSymbol, setPrevSymbol] = useState("");

  // Reset Market-Focus state the moment the selected market changes — done during render (React's
  // "adjust state when a prop changes" pattern) rather than synchronously inside the fetch effect, so
  // it does not trip react-hooks' set-state-in-effect rule. Behaviour is identical: the loading state
  // shows and the stale selection clears immediately, then the effect below fetches the new selection.
  if (symbol !== prevSymbol) {
    setPrevSymbol(symbol);
    if (symbol) { setSelLoading(true); setSelection(null); }
  }

  // ── Boot (fast reads) ──
  useEffect(() => {
    (async () => {
      const [strats, accts, attr] = await Promise.all([
        apiFetch<Strategy[]>("/api/strategies/strategies/", {}).catch(() => []),
        apiFetch<Account[]>("/api/trading/accounts/", {}).catch(() => []),
        apiFetch<{ ok: boolean; normalisation_attribution?: Record<string, { avg_max_drawdown: number; observation_count: number }> }>("/api/backtests/feature-attribution/?min_count=3", {}).catch(() => null),
      ]);
      setStrategies(strats || []); setAccounts(accts || []);
      // Best-effort personalization (AuthGate already validated the session)
      apiFetch<{ first_name?: string }>("/api/auth/me/", {})
        .then((me) => { if (me?.first_name?.trim()) setFirstName(me.first_name.trim()); })
        .catch(() => { /* fallback to "Trader" */ });
      if (attr?.ok) {
        const tw = attr.normalisation_attribution?.["true"], fa = attr.normalisation_attribution?.["false"];
        if (tw && fa && tw.observation_count >= 3 && tw.avg_max_drawdown >= fa.avg_max_drawdown * 2) setNormFlag(`High-notional setups have shown elevated drawdown in research (${tw.avg_max_drawdown}% vs ${fa.avg_max_drawdown}%).`);
      }
      let last: string | null = null;
      try { last = window.localStorage.getItem(LS_KEY); } catch { last = null; }
      const opts = symbolOptions(strats || [], last);
      setOptions(opts);
      setSymbol(last || opts[0] || "EURUSD");
      setBootLoaded(true);

      // Opportunity Radar — scan available research context across markets (existing endpoint, no new backend)
      opts.slice(0, 5).forEach((rs) => {
        apiFetch<Selection>(`/api/backtests/strategy-selection/?symbol=${encodeURIComponent(rs)}&timeframe=H1`, {})
          .then((res) => {
            if (!res?.ok) return;
            const st = res.market_state?.current_state;
            const rctx = res.market_state?.context;
            const sm = simpleMood(st, rctx);
            const topS = (res.preferred_strategies || [])[0];
            const p = proxy(res);
            const breakoutish = st === "VOLATILITY_EXPANSION" || st === "RANGE_EXPANSION";
            // Fixed radar vocabulary: Setup / Breakout / Watching / News Risk / Range
            let category: string, catColor: "green" | "blue" | "gray" | "red" | "yellow";
            if (st === "NEWS_SHOCK") { category = "News Risk"; catColor = "red"; }
            else if (p.label === "Worth researching") { category = "Setup"; catColor = "green"; }
            else if (breakoutish) { category = "Breakout"; catColor = "yellow"; }
            else if (sm.key === "Sideways") { category = "Range"; catColor = "blue"; }
            else { category = "Watching"; catColor = "gray"; }
            const note = st === "NEWS_SHOCK" ? "High-impact event nearby" : breakoutish ? "Volatility expanding" : sm.key !== "Sideways" ? "Trend conditions align" : "Range conditions dominant";
            const rc = researchConfidence("en", topS?.kb_observations, topS?.kb_avg_quality);
            const confWord = rc.level === "none" ? "None" : rc.label.split(" ")[0];
            const confLevel = rc.level === "stronger" ? 3 : rc.level === "moderate" ? 2 : rc.level === "limited" ? 1 : 0;
            setRadarRows((prev) => (prev.some((x) => x.sym === rs) ? prev : [...prev, { sym: rs, category, catColor, note, conf: confWord, confLevel }]));
          })
          .catch(() => { /* radar row simply absent */ });
      });

      // Per-account performance / daily P&L are fetched by the scope-keyed effect above (so they follow the
      // selected account, not just the boot primary — H2). Stamp an initial "Updated" time here.
      setSyncedAt(new Date());
    })();
  }, []);

  // ── Market Focus: fetch selection on symbol change (persist to localStorage) ──
  useEffect(() => {
    if (!symbol) return;
    try { window.localStorage.setItem(LS_KEY, symbol); } catch { /* ignore */ }
    // (loading/reset handled by the render-phase guard above when `symbol` changes)
    apiFetch<Selection>(`/api/backtests/strategy-selection/?symbol=${encodeURIComponent(symbol)}&timeframe=H1`, {})
      .then((res) => { setSelection(res?.ok ? res : null); setSelAt(new Date()); })
      .catch(() => setSelection(null))
      .finally(() => setSelLoading(false));
  }, [symbol]);

  // ── Derived: performance ──
  // Trust per-account data only when it belongs to the currently scoped account, so the scope-change window never
  // shows the previous account's money (H2). `scopedAcct`/`primaryAcct`/`isAll` are computed above the effects.
  const perf = perfState && perfState.acctId === primaryAcct?.id ? perfState.data : null;
  const dailyPnl = dailyState && dailyState.acctId === primaryAcct?.id ? dailyState.value : null;
  const stats = perf?.observed_stats;
  const series = perf?.balance_series || [];
  const equitySeries = series.map((p) => p.balance_after_trade);
  const pnls = series.map((p) => (typeof p.net_pnl_money === "number" ? p.net_pnl_money : 0));

  // Per-account (specific-scope) base figures.
  const acctNetPnl = stats?.net_pnl_total ?? null;
  const equityRef = perf?.mt5_equity_current ?? perf?.mt5_balance_current ?? null;
  // Profit factor + expectancy derived from per-trade PnL (no raw metric shown unlabelled)
  const grossWin = pnls.filter((v) => v > 0).reduce((a, b) => a + b, 0);
  const lossArr = pnls.filter((v) => v < 0);
  const grossLoss = Math.abs(lossArr.reduce((a, b) => a + b, 0));
  const acctProfitFactor = grossLoss > 0 ? grossWin / grossLoss : (grossWin > 0 ? Infinity : null);
  const avgLoss = lossArr.length ? grossLoss / lossArr.length : 0;
  const acctExpMoney = pnls.length ? pnls.reduce((a, b) => a + b, 0) / pnls.length : null;
  const acctExpR = avgLoss > 0 && acctExpMoney != null ? acctExpMoney / avgLoss : null;

  // ── ADR-0066 UI: single non-USD account realized conversion ──
  // When the summary CONVERTED this single account's realized metrics to USD (vetted governed rate), render the
  // realized money in portfolio USD (primary) with the native amount as secondary + a visible conversion disclosure.
  // The converted summary (portfolioForScope.aggregate.metrics) is the source of truth; the per-account trade-history
  // is native-only — which is why the strip previously showed native GBP with no BoE disclosure. Win rate / profit
  // factor stay dimensionless; max drawdown stays % and expectancy stays R (no conversion needed); daily P/L & equity
  // stay native (labelled). If no vetted rate, the account stays native with an explicit "conversion unavailable".
  const scopedMetrics = !isAll ? (portfolioForScope?.aggregate.metrics ?? null) : null;
  // Decide the single-account realized money view (converted USD + native secondary + disclosure, native +
  // "unavailable", or plain native) in one pure, unit-tested place (ADR-0066). ALL scope never uses this.
  const rv = isAll ? null : realizedMoneyView(scopedMetrics, acctNetPnl, perf?.currency || "");
  const realizedConverted = !!rv?.fx;
  const fxRealized = rv?.fx ?? null;
  const realizedUnavailable = !!rv?.unavailable;
  const nativeCcy = perf?.currency || "";

  // ── Performance Snapshot source (H3) ── ALL scope = the WHOLE-PORTFOLIO realized metrics (from the underlying
  // trade set, currency-honest — never the boot primary's stats mislabelled as portfolio); a specific account = that
  // account's observed trade-history. One view-model so the strip renders identically from either source.
  const aggM = isAll ? (portfolioForScope?.aggregate.metrics ?? null) : null;
  const snap = {
    loaded: isAll ? !!portfolioForScope : !!perf,
    netPnl: isAll ? (aggM?.net_pnl_total ?? null) : (rv ? rv.netPnl : acctNetPnl),
    nativeNetPnl: rv?.nativeNetPnl ?? null,                // secondary native disclosure when converted
    winRatePct: isAll ? (aggM?.win_rate_pct ?? null) : (stats?.win_rate_pct ?? null),
    wins: isAll ? (aggM?.wins ?? null) : (stats?.wins ?? null),
    losses: isAll ? (aggM?.losses ?? null) : (stats?.losses ?? null),
    totalTrades: isAll ? (aggM?.total_trades ?? null) : (stats?.total_trades ?? null),
    profitFactor: isAll ? (aggM ? (aggM.profit_factor_infinite ? Infinity : aggM.profit_factor) : null) : acctProfitFactor,
    ddPct: isAll ? null : (stats?.max_drawdown_pct ?? null),                          // % only exists per-account
    ddMoney: isAll ? (aggM?.max_drawdown_money ?? null) : null,                       // money for the portfolio
    expMoney: isAll ? (aggM?.expectancy ?? null) : acctExpMoney,
    expR: isAll ? null : acctExpR,
    currency: isAll ? "" : (rv ? rv.currency : (perf?.currency || "")),               // converted -> "" -> "$" (USD)
    equity: isAll ? (portfolioForScope?.aggregate.equity_usd.total_usd ?? null) : equityRef,
    series: isAll ? [] as number[] : equitySeries,
    // Explicit statistics state (requirement 1/2): OK / PARTIAL / UNAVAILABLE. UNAVAILABLE = every account excluded
    // -> the strip shows N/A + an "Unavailable" context line, never measured 0 trades / $0 / 0% win-rate.
    metricsState: (isAll ? (aggM?.state ?? (aggM?.basis === "PARTIAL" ? "PARTIAL" : "OK")) : "OK") as AggregateState,
    metricsReason: isAll ? (aggM?.reason ?? null) : null,
    includedCount: isAll ? (aggM?.included_count ?? null) : null,
    excludedCount: isAll ? (aggM?.excluded_count ?? null) : null,
  };

  const netPnl = snap.netPnl;
  const rising = snap.series.length > 1 ? snap.series[snap.series.length - 1] >= snap.series[0] : (netPnl != null && netPnl >= 0);
  // %-of-equity is currency-INVARIANT (a positive FX factor cancels); compute it from the native realized P/L when
  // the display is converted, because equity stays native — never mix USD net over GBP equity.
  const pnlForPct = realizedConverted ? snap.nativeNetPnl : netPnl;
  const pctOfEquity = pnlForPct != null && snap.equity ? (pnlForPct / snap.equity) * 100 : null;
  // Expectancy falls back to money ONLY for an account with no losing trades (expR is null). That money is the NATIVE
  // per-trade mean, so under conversion it must be converted to USD too — otherwise a native GBP magnitude would be
  // shown with snap.currency forced to "" (a "$" sign). Dimensionless expR (the usual case) is unaffected (ADR-0066).
  const expMoneyDisplay = realizedConverted && fxRealized?.rate != null && snap.expMoney != null
    ? snap.expMoney * fxRealized.rate
    : snap.expMoney;

  // Performance empty-state (Sponsor direction, LIVE read-only monitoring): a newly connected account with NO
  // closed trades has INSUFFICIENT history — its performance metrics must read N/A / "Insufficient data", NOT a
  // measured zero (the backend returns 0.0 for win_rate/drawdown/net_pnl when there are no round-trips). A genuine
  // measured zero is preserved once observations exist (totalTrades > 0), so "0% win rate after real trades" still
  // shows 0%. hasHistory is the single sufficiency gate.
  const hasHistory = (snap.totalTrades ?? 0) > 0;

  // ALL-scope summary read failed/timed out (never loaded for the current scope). Drives an explicit "Couldn't
  // load" across the dependent cards — including the Performance panel, which must settle to a failed state and
  // never sit indefinitely on "Loading…" (requirement: performance never remains on Loading…). A VALID partial
  // (portfolioForScope set) is NOT a failure: it renders the healthy accounts, so summaryFailed stays false.
  const summaryFailed = isAll && summaryError && !portfolioForScope;

  const trend = summaryFailed ? { label: (lang === "ja" ? "読み込めませんでした" : "Couldn't load"), color: "#fca5a5", badge: "red" as const, icon: "alert-triangle" }
    : !hasHistory ? { label: "Insufficient data", color: "#64748b", badge: "gray" as const, icon: "minus" }
    : netPnl == null ? { label: "No data", color: "#64748b", badge: "gray" as const, icon: "minus" }
    : netPnl > 0 && rising ? { label: "Improving", color: "#86efac", badge: "green" as const, icon: "trending-up" }
    : netPnl < 0 ? { label: "Needs Attention", color: "#fca5a5", badge: "red" as const, icon: "trending-down" }
    : { label: "Stable", color: "#fbbf24", badge: "yellow" as const, icon: "minus" };

  const pfLabel = !hasHistory || snap.profitFactor == null ? null : snap.profitFactor === Infinity || snap.profitFactor >= 1.3 ? { t: "Good", c: "#86efac" } : snap.profitFactor >= 1.0 ? { t: "Moderate", c: "#fbbf24" } : { t: "Low", c: "#fca5a5" };
  const ddLabel = hasHistory && snap.ddPct != null ? (snap.ddPct < 10 ? { t: "Low", c: "#86efac" } : snap.ddPct < 25 ? { t: "Moderate", c: "#fbbf24" } : { t: "High", c: "#fca5a5" }) : null;
  const expLabel = !hasHistory || snap.expMoney == null ? null : snap.expMoney >= 0 ? { t: "Positive", c: "#86efac" } : { t: "Negative", c: "#fca5a5" };
  const wrLabel = hasHistory && snap.winRatePct != null ? (snap.winRatePct >= 50 ? { c: "#86efac" } : { c: "#fbbf24" }) : null;

  // Snapshot-ledger equity curve for the current scope (trusted only when it belongs to this scope). ALL scope uses
  // the portfolio equity_usd series; account scope uses that account's equity series.
  const curve = eqCurve && eqCurve.forScope === scope ? eqCurve.data : null;
  const curveValues = (curve?.points || [])
    .map((p) => (isAll ? p.equity_usd : p.equity))
    .filter((v): v is number => typeof v === "number");
  // Coverage disclosure (ADR-0100, ALL scope): is the portfolio curve stitched from a partial account subset? If
  // any bucket is PARTIAL (or present<total), the smooth line does NOT represent the whole portfolio at every
  // point — surface the latest point's "N of M accounts" so it is read honestly rather than as a complete trend.
  const curvePts = curve?.points || [];
  const curvePartial = isAll && curvePts.some(
    (p) => p.basis === "PARTIAL" || (typeof p.present === "number" && typeof p.total === "number" && p.present < p.total));
  const lastCurvePt = curvePts.length ? curvePts[curvePts.length - 1] : null;
  const curveCoverage = (isAll && lastCurvePt && typeof lastCurvePt.present === "number" && typeof lastCurvePt.total === "number")
    ? { present: lastCurvePt.present, total: lastCurvePt.total } : null;

  // ── Derived: Market Focus ──
  const ms = selection?.market_state;
  const ctx = ms?.context;
  const smood = simpleMood(ms?.current_state, ctx, lang);
  const top = (selection?.preferred_strategies || [])[0];
  const topFamily = (selection?.preferred_families || [])[0];
  const conf = researchConfidence(lang, top?.kb_observations, top?.kb_avg_quality);
  const px = selection ? proxy(selection) : null;
  let risk = "Standard market risk applies.";
  if (ms?.current_state === "NEWS_SHOCK") risk = "A high-impact event is nearby — conditions can move quickly and setups are lower-quality right now.";
  else if ((selection?.warnings || []).length) risk = localizeBackendCustomerText(lang, selection!.warnings![0], "warning");
  else if (top && (top.kb_observations || 0) < 3) risk = "Limited historical evidence for this pairing — treat as early context only.";

  // ── Key Events (from available news context; graceful empty state) ──
  const ccys = currenciesFor(symbol);
  const newsImpact = ctx?.news_impact && ctx.news_impact !== "NONE" ? ctx.news_impact : null;
  const newsEvidence = (ms?.supporting_evidence || []).find((e) => /event|impact|news|min/i.test(e));
  const hasEvent = !!newsImpact || ms?.current_state === "NEWS_SHOCK";

  const setupComplete = strategies.length > 0 && accounts.length > 0;

  return (
    <LocalizedBetaSurface lang={lang}>
    <div style={{ maxWidth: 1180, margin: "0 auto" }}>
      {/* Header — greeting (dominant) + Account Status Summary card */}
      <div className="dashboard-header" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "1.25rem", marginBottom: "1.5rem" }}>
        <div className="dashboard-greeting-block">
          <h1 className="dashboard-greeting" style={{ fontSize: "1.9rem", margin: 0, color: "#f0f6ff", fontWeight: 650, letterSpacing: "-0.01em" }}>{lang === "ja" ? <>{localizeActiveBetaCopy(lang, greeting())}、<span className="dashboard-greeting-name">{firstName || "トレーダー"}さん 👋</span></> : `${greeting()}, ${firstName || "Trader"} 👋`}</h1>
          <p style={{ margin: "0.45rem 0 0", fontSize: "0.95rem", color: "#94a3b8", fontWeight: 400 }}>Here&apos;s your edge today.</p>
          <div style={{ marginTop: "0.7rem" }}>
            <PortfolioScopeSelector accounts={accounts} scope={scope} onChange={changeScope} lang={lang} />
          </div>
        </div>

        {/* Account Status Summary */}
        <div className="dashboard-account-summary" data-testid="account-summary" style={{ borderRadius: 14, border: "1px solid rgba(255,255,255,0.09)", background: "rgba(10,15,35,0.6)", padding: "1.15rem 0.3rem", display: "flex", alignItems: "stretch" }}>
          <div style={{ padding: "0 1.5rem", borderRight: "1px solid rgba(255,255,255,0.045)", minWidth: 180 }}>
            <div style={microLabel}><i className="ti ti-heartbeat" aria-hidden="true" style={{ marginRight: 5 }} />Trading</div>
            {(() => {
              // RX-2 trading-health is the authoritative availability source.
              // It proves trading capability, not terminal connectivity — so the
              // wording is "Able to trade", never "Connected".
              const st = tradingHealth?.ok ? (tradingHealth.state || "UNKNOWN") : "UNKNOWN";
              // LIVE read-only monitoring: a selected account whose live balance/equity READ succeeded
              // (equityRef != null) is broker-connected and being observed, even with no reliability snapshot
              // (so trading-health is UNKNOWN). Show the truthful "Monitoring only" instead of the alarming
              // "Status unavailable" — it asserts observation, NOT trade capability (execution stays separate).
              // ALL scope: once the portfolio summary has loaded (healthy accounts observed), the portfolio IS being
              // monitored — show "Monitoring only" + the account mix below, never a blanket "Status unavailable"
              // that hides healthy accounts. A failed/timed-out ALL summary shows an honest "Couldn't load".
              const monitoringOnly = (!isAll && equityRef != null) || (isAll && portfolioForScope != null);
              const view =
                st === "HEALTHY" && tradingHealth?.can_trade ? { text: "Able to trade", c: "#86efac", dot: "#34d399", known: true }
                : st === "DEGRADED" || st === "IMPAIRED" ? { text: "Attention needed", c: "#fbbf24", dot: "#fbbf24", known: true }
                : st === "DOWN" || (tradingHealth?.ok && tradingHealth?.can_trade === false) ? { text: "Unavailable", c: "#fca5a5", dot: "#f87171", known: true }
                : monitoringOnly ? { text: "Monitoring only", c: "#9fb4d6", dot: "#60a5fa", known: true }
                : summaryFailed ? { text: (lang === "ja" ? "読み込めませんでした" : "Couldn't load"), c: "#fca5a5", dot: "#f87171", known: true }
                : { text: "Status unavailable", c: "#8b9bb4", dot: "#64748b", known: false };
              return (
                <div title={(tradingHealth?.reasons || []).length ? localizeBackendCustomerText(lang, tradingHealth?.reasons?.[0], "account-detail") : undefined} style={{ display: "flex", alignItems: "center", gap: 7, fontSize: view.known ? "0.95rem" : "0.85rem", fontWeight: view.known ? 600 : 500, color: view.c }}>
                  <span aria-hidden="true" style={{ width: 8, height: 8, borderRadius: 999, flexShrink: 0, background: view.dot }} />
                  {view.text}
                </div>
              );
            })()}
            {isAll ? (
              <div style={{ fontSize: "0.73rem", color: "#8b9bb4", marginTop: 4 }}>
                {portfolioForScope ? (() => {
                  // M6: surface the state MIX across the portfolio, not just how many are trading (a stopped or
                  // preparing account must not be invisible). "not trading" = every account whose state is not TRADING.
                  const notTrading = portfolioForScope.account_count - portfolioForScope.trading_count;
                  return `${portfolioForScope.account_count} broker accounts · ${portfolioForScope.trading_count} trading${notTrading > 0 ? ` · ${notTrading} not trading` : ""}`;
                })() : "All accounts"}
              </div>
            ) : primaryAcct && (
              <div style={{ fontSize: "0.73rem", color: "#8b9bb4", marginTop: 4 }}>
                {formatCustomerAccountDisplay(lang, {
                  brokerName: primaryAcct.broker_name,
                  name: primaryAcct.name,
                  accountNumber: primaryAcct.account_number,
                })}
              </div>
            )}
            {!isAll && acctStatus && (() => {
              // TB-4: the truthful onboarding→ready state for the SELECTED account — works for a beta account with
              // no reliability snapshot (where the trading-health line above stays UNKNOWN). Hidden in ALL scope
              // (a single account's setup must not be shown as if it were the whole portfolio's — M6).
              const stages = acctStatus.stages || [];
              const pending = stages.find((s) => s.state !== "HEALTHY" && s.state !== "RUNNING");
              const label = acctStatus.overall === "HEALTHY" ? "Active" : localizeBackendCustomerText(lang, pending?.label || "Setting up", "account-stage");
              const col = acctStatus.overall === "HEALTHY" ? "#86efac" : acctStatus.overall === "FAILED" ? "#fca5a5" : "#8b9bb4";
              return <div style={{ fontSize: "0.73rem", color: col, marginTop: 2 }} title={pending?.detail ? localizeBackendCustomerText(lang, pending.detail, "account-detail") : undefined}>Setup: {label}</div>;
            })()}
          </div>
          <div style={{ padding: "0 1.5rem", borderRight: "1px solid rgba(255,255,255,0.045)", minWidth: 110 }}>
            <div style={microLabel}><i className="ti ti-wallet" aria-hidden="true" style={{ marginRight: 5 }} />Equity{isAll ? " (USD)" : ""}</div>
            {(() => {
              // ALL scope: honest USD equity — a measured number, or an explicit "Unavailable"/"Partial …" state
              // (never a measured $0 when every eligible account was excluded). Specific scope: the account's
              // NATIVE equity in its NATIVE currency (requirement 5 — never forced through USD / blanked).
              const view = isAll ? usdAggregateView(lang, portfolioForScope?.aggregate.equity_usd) : null;
              const unavailable = isAll && (portfolioForScope?.aggregate.equity_usd.state === "UNAVAILABLE"
                || portfolioForScope?.aggregate.equity_usd.total_usd == null);
              return (
                <div style={{ fontSize: unavailable ? "0.8rem" : "0.95rem", fontWeight: 600, color: unavailable ? "#9fb4d6" : "#f0f6ff" }}
                     title={isAll ? view?.title : undefined}>
                  {isAll
                    ? (portfolioForScope ? view!.text : (summaryError ? (lang === "ja" ? "読み込めませんでした" : "Couldn't load") : "—"))
                    : money(lang, equityRef, perf?.currency)}
                </div>
              );
            })()}
            {/* DARK FX disclosure (ADR-0058): shows the exact rate, its effective date and the source, or an honest
                "unavailable" — never a fabricated conversion. The `fx` block arrives only after the summary loads
                (and only when conversion is enabled for the caller). At ALL scope the slot is RESERVED (always
                rendered, fixed min-height) so the Equity cell keeps a STABLE height whether or not the block is
                present — this is what stops the account-summary row from growing/shifting when live values arrive
                or on the background refresh (dashboard P0 UX stability). In single-account scope no FX line ever
                shows, so the slot is omitted and the cell is unchanged. */}
            {isAll ? (() => {
              const fx = portfolioForScope?.fx;
              const srcLabel = fx && fx.source === "FED_H10" ? "Fed H.10" : fx?.source;
              return (
                <div data-testid="equity-fx-slot" style={{ fontSize: "0.6rem", color: "#64748b", marginTop: 3, minHeight: "0.85rem", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}
                     title={fx
                       ? (fx.available
                           ? `GBP→USD ${fx.rate} (USD per GBP) · rate ${fx.effective_date} · ${srcLabel} ${fx.source_series}`
                           : "GBP→USD conversion rate unavailable (stale or missing) — non-USD equity is not converted")
                       : undefined}>
                  {fx
                    ? (fx.available
                        ? `GBP→USD ${fx.rate} · ${fx.effective_date} · ${srcLabel}`
                        : (lang === "ja" ? "GBP→USD レート利用不可" : "GBP→USD rate unavailable"))
                    : " "}
                </div>
              );
            })() : null}
          </div>
          <div style={{ padding: "0 1.5rem", borderRight: "1px solid rgba(255,255,255,0.045)", minWidth: 120 }}>
            {(() => {
              // ALL scope: portfolio REALIZED daily P/L (USD, per-account converted — pkt-131). Specific account: per-account daily.
              const dp = isAll ? (portfolioForScope ? portfolioForScope.aggregate.daily_realized_pnl_usd : null) : dailyPnl;
              const dpState = isAll ? portfolioForScope?.aggregate.daily_realized_pnl_state : undefined;
              const dpExcluded = (isAll && portfolioForScope?.aggregate.daily_realized_pnl_excluded_detail) || [];
              const unit = isAll ? "$" : (perf?.currency ? perf.currency + " " : "$");
              // PARTIAL (pkt-131): a MEASURED figure over the convertible accounts, with some same-day activity that
              // could not be converted to USD surfaced (native amount + currency) — so a number here, even 0, is never
              // read as a complete "$0.00". UNAVAILABLE keeps the withheld-null path ("—"), never a false zero.
              const isPartial = isAll && dpState === "PARTIAL" && dpExcluded.length > 0;
              // The ALL-scope daily figure is gated on whether the DAILY aggregate itself measured one (OK/PARTIAL),
              // NOT on the lifetime `hasHistory` (metrics.total_trades) — those are different aggregates: a non-USD
              // account the daily path converts contributes to this figure yet is absent from the lifetime USD-only
              // metric, so a real measured daily figure must not be hidden as "—" behind the lifetime gate (pkt-131).
              const dailyMeasured = isAll && dp != null && (dpState === "OK" || dpState === "PARTIAL");
              const excludedSummary = dpExcluded.map((e) => {
                const amt = e.native == null ? "—"
                  : `${e.native >= 0 ? "+" : "−"}${Math.abs(e.native).toLocaleString(localeFor(lang), { minimumFractionDigits: 2, maximumFractionDigits: 2 })}${e.native_currency ? " " + e.native_currency : ""}`;
                return `#${e.account_id} ${amt}`;
              }).join(", ");
              const dpTitle = isAll && dp == null && portfolioForScope
                ? (lang === "ja"
                    ? "本日の確定損益を全口座についてUSDで表示できません（通貨換算が利用できない口座があります）"
                    : "Today's realized P/L cannot be shown in USD for every account (currency conversion unavailable)")
                : isPartial
                  ? (lang === "ja"
                      ? `一部 — USDに換算できない口座があります（除外: ${excludedSummary}）`
                      : `Partial — some accounts' same-day realized could not be converted to USD (excluded: ${excludedSummary})`)
                  : undefined;
              return (<>
                <div style={microLabel}><i className={`ti ti-trending-${dp != null && dp < 0 ? "down" : "up"}`} aria-hidden="true" style={{ marginRight: 5 }} />Daily PnL{isAll ? " (realized)" : ""}</div>
                <div style={{ fontSize: "0.95rem", fontWeight: 600, color: (!hasHistory && !dailyMeasured) || dp == null ? "#f0f6ff" : isPartial ? "#cbd5e1" : dp < 0 ? "#fca5a5" : "#86efac" }} title={dpTitle}>
                  {/* Daily PnL is REALIZED (closed-today) P/L. With zero closed round-trips AND no measured daily
                      figure there is no realized dataset, so show "—", never a measured +$0.00 presented as
                      calculated (same honesty rule as Net PnL). A genuine 0 is shown once trades close. */}
                  {(!hasHistory && !dailyMeasured)
                    ? "—"
                    : dp == null
                      ? (isAll && summaryError && !portfolioForScope ? (lang === "ja" ? "読み込めませんでした" : "Couldn't load") : "—")
                      : `${dp >= 0 ? "+" : "-"}${unit}${Math.abs(dp).toLocaleString(localeFor(lang), { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
                </div>
                {isPartial ? (
                  <div style={{ fontSize: "0.6rem", color: "#fbbf24", marginTop: 2 }} title={dpTitle}>
                    {lang === "ja" ? `一部 · ${dpExcluded.length}口座除外` : `Partial · ${dpExcluded.length} excluded`}
                  </div>
                ) : null}
              </>);
            })()}
          </div>
          <div style={{ padding: "0 1.5rem", display: "flex", flexDirection: "column", justifyContent: "space-between", minWidth: 130 }}>
            <div>
              <div style={microLabel}><i className="ti ti-clock" aria-hidden="true" style={{ marginRight: 5 }} />Updated</div>
              <div style={{ fontSize: "0.95rem", fontWeight: 600, color: "#cbd5e1" }}>{syncedAt ? `as of ${nowClock(lang, syncedAt)}` : "syncing…"}</div>
            </div>
            <Link href="/trading/terminal-access" style={{ color: "#4ab3ff", textDecoration: "none", fontSize: "0.7rem", marginTop: 6 }}>Terminal →</Link>
          </div>
        </div>
      </div>

      {/* Performance Snapshot — How am I doing? (thin single-strip command bar) */}
      <div style={{ ...glass, padding: "0.85rem 1.5rem 0.95rem", marginBottom: "0.9rem" }}>
        <div style={{ ...secHeader, display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.6rem" }}>
          <span><i className="ti ti-gauge" aria-hidden="true" style={{ marginRight: 6 }} />How am I doing?</span>
          <Link href="/trading/trade-history" style={{ fontSize: "0.7rem", color: "#4ab3ff", textTransform: "none", fontWeight: 400, textDecoration: "none" }}>Detailed performance →</Link>
        </div>
        {/* H3: label WHOSE performance this is — the whole portfolio (ALL) vs the single selected account (shown in
            the header above) — so portfolio-wide figures are never read as one account's, nor one account's as the
            portfolio's. Localised so the JA view leaks no English. */}
        <div style={{ fontSize: "0.66rem", color: snap.metricsState === "UNAVAILABLE" ? "#9fb4d6" : "#64748b", marginTop: -4, marginBottom: 8 }}>
          {isAll
            ? (() => {
                // Explicit statistics state, localised: measured ("USD, realized"), or an "Unavailable" / "Partial — …"
                // label with the included/excluded account split — never a silent measured zero.
                const stateLabel = metricsStateLabel(lang, snap.metricsState, snap.metricsReason);
                const counts = (snap.includedCount != null && snap.excludedCount != null && snap.excludedCount > 0)
                  ? (lang === "ja" ? `（対象${snap.includedCount} / 除外${snap.excludedCount}）` : ` (${snap.includedCount} included · ${snap.excludedCount} excluded)`)
                  : "";
                const base = lang === "ja"
                  ? `ポートフォリオ全体${portfolioForScope ? ` · ${portfolioForScope.account_count}口座` : ""} · USD・確定`
                  : `Whole portfolio${portfolioForScope ? ` · ${portfolioForScope.account_count} account${portfolioForScope.account_count === 1 ? "" : "s"}` : ""} · USD, realized`;
                return stateLabel ? `${base} · ${stateLabel}${counts}` : base;
              })()
            : (lang === "ja" ? "選択した口座 · 確定損益" : "Selected account · realized")}
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: "1.4rem", flexWrap: "wrap" }}>
          {/* Trend — emotional anchor (inline, still dominant) */}
          <div style={{ minWidth: 165, paddingRight: "1.4rem", borderRight: "1px solid rgba(255,255,255,0.045)" }}>
            <div style={{ ...microLabel, fontSize: "0.64rem", marginBottom: 3, whiteSpace: "nowrap" }}>Performance Trend</div>
            <div style={{ fontSize: "1.3rem", fontWeight: 700, lineHeight: 1.15, letterSpacing: "-0.01em", color: trend.color, whiteSpace: "nowrap" }}>
              <i className={`ti ti-${trend.icon}`} aria-hidden="true" style={{ marginRight: 5 }} />{trend.label}
            </div>
            <div style={{ fontSize: "0.68rem", color: "#64748b", marginTop: 2, whiteSpace: "nowrap" }}>
              {/* Single realized-performance explanation: when there are zero closed-trade round-trips the realized
                  stats have no dataset — say so once here, never a measured $0 under each metric. */}
              {summaryFailed ? (lang === "ja" ? "読み込めませんでした" : "Couldn't load")
                : !snap.loaded ? "Loading…"
                : !hasHistory ? (lang === "ja" ? "確定済み取引の履歴はまだありません" : "No closed-trade history yet")
                : netPnl != null ? observedPnlSummary(lang, money(lang, netPnl, snap.currency), snap.totalTrades ?? undefined)
                : (lang === "ja" ? "データなし" : "No data")}
            </div>
          </div>

          {/* Secondary metrics — dense strip */}
          <div style={{ flex: 1, minWidth: 300, display: "flex", alignItems: "center", gap: "1.4rem", flexWrap: "wrap" }}>
            {/* Net PnL is REALIZED closed-trade P/L. With zero round-trips it has no dataset -> "N/A", never a
                measured $0 (a genuine 0 is preserved once trades close, i.e. hasHistory). */}
            <MetricTile label="Net PnL" value={!hasHistory ? "N/A" : <span style={{ color: netPnl == null ? "#f0f6ff" : netPnl < 0 ? "#fca5a5" : "#86efac" }}>{netPnl == null ? "—" : money(lang, netPnl, snap.currency)}</span>}
              sub={!hasHistory ? undefined : (() => {
                const pct = pctOfEquity != null ? `${pctOfEquity >= 0 ? "+" : ""}${pctOfEquity.toFixed(2)}% of equity` : "";
                // When converted to USD, disclose the exact NATIVE realized amount as the secondary figure.
                const native = realizedConverted && snap.nativeNetPnl != null ? money(lang, snap.nativeNetPnl, fxRealized!.ccy) : "";
                return [native, pct].filter(Boolean).join(" · ") || undefined;
              })()} />
            <MetricTile label="Win Rate" value={!hasHistory ? "N/A" : snap.winRatePct != null ? `${snap.winRatePct}%` : "—"} sub={hasHistory && (snap.wins != null || snap.losses != null) ? `${snap.wins ?? "—"}W / ${snap.losses ?? "—"}L` : undefined} subColor={wrLabel?.c} />
            <MetricTile label="Profit Factor" info="Gross profit ÷ gross loss across observed trades. Above 1.0 means winners outweigh losers." value={!hasHistory ? "N/A" : snap.profitFactor == null ? "—" : snap.profitFactor === Infinity ? "∞" : snap.profitFactor.toFixed(2)} sub={pfLabel?.t} subColor={pfLabel?.c} />
            <MetricTile label="Max Drawdown" value={!hasHistory ? "N/A" : snap.ddPct != null ? `${snap.ddPct}%` : snap.ddMoney != null ? money(lang, snap.ddMoney, snap.currency) : "—"} sub={ddLabel?.t} subColor={ddLabel?.c} />
            <MetricTile label="Expectancy" info="Average result per trade. In R, it is the average expressed in units of your average losing trade. Not a prediction." value={!hasHistory ? "N/A" : snap.expMoney == null ? "—" : snap.expR != null ? `${snap.expR >= 0 ? "+" : ""}${snap.expR.toFixed(2)}R` : money(lang, expMoneyDisplay, snap.currency)} sub={expLabel?.t} subColor={expLabel?.c} />
          </div>

          {/* Realized FX disclosure (ADR-0066): for a SINGLE non-USD account the realized money above is CONVERTED to
              USD via the governed prior-day rate — disclose the exact rate, effective date and source from the API
              payload (never hard-coded). If no vetted rate is available, stay native with an explicit "conversion
              unavailable" line. All Accounts never reaches here (realizedConverted is false for ALL). */}
          {hasHistory && realizedConverted && fxRealized ? (
            <div data-testid="realized-fx-disclosure" style={{ width: "100%", fontSize: "0.63rem", color: "#8fa0b7", marginTop: 2 }}>
              {lang === "ja"
                ? `確定損益は ${fxRealized.source} ${fxRealized.ccy}/USD ${fxRealized.rate}（実効日 ${fxRealized.asOf}）で ${fxRealized.ccy} から換算`
                : `Converted from ${fxRealized.ccy} using ${fxRealized.source} ${fxRealized.ccy}/USD ${fxRealized.rate}, effective ${fxRealized.asOf}`}
            </div>
          ) : hasHistory && realizedUnavailable ? (
            <div data-testid="realized-fx-disclosure" style={{ width: "100%", fontSize: "0.63rem", color: "#9fb4d6", marginTop: 2 }}>
              {lang === "ja"
                ? `確定損益は ${nativeCcy} 建てで表示 — USD 換算は利用できません`
                : `Realized P/L shown in ${nativeCcy} — USD conversion unavailable`}
            </div>
          ) : null}

          {/* Equity curve — compact context (per-account observed series; the portfolio view has no single curve) */}
          <div style={{ width: 250, minWidth: 200, paddingLeft: "1.4rem", borderLeft: "1px solid rgba(255,255,255,0.045)" }}>
            <div style={{ ...microLabel, fontSize: "0.64rem", marginBottom: 2 }}
                 title={lang === "ja"
                   ? "観測された口座エクイティ（残高＋変動損益）。確定済みのトレード成績ではありません。"
                   : "Observed account equity (balance + floating P/L). Not a realized-performance trend."}>
              {lang === "ja" ? "エクイティ推移（観測）" : "Equity Curve (Observed)"}
            </div>
            <div style={{ fontSize: "0.58rem", color: "#64748b", marginBottom: 4, whiteSpace: "nowrap" }}>
              {lang === "ja" ? "残高＋変動（観測）" : "balance + floating (observed)"}
            </div>
            {curveValues.length > 1
              ? <Sparkline values={curveValues} color={trend.color} w={230} h={42} />
              : (!isAll && snap.series.length > 1)
                ? <Sparkline values={snap.series} color={trend.color} w={230} h={42} />
                : <div style={{ ...muted, fontSize: "0.68rem" }}>{lang === "ja" ? "エクイティ履歴を構築中…" : "Equity history is building…"}</div>}
            {isAll && curvePartial && curveValues.length > 1 && (
              <div data-testid="equity-curve-partial" style={{ fontSize: "0.58rem", color: "#fbbf24", marginTop: 3, whiteSpace: "nowrap" }}
                   title={lang === "ja"
                     ? "一部の口座が一部の時点で欠落しています。線は常に全口座を表すわけではありません。"
                     : "Some accounts were missing at some points — the line does not represent all accounts at every point."}>
                {lang === "ja"
                  ? (curveCoverage ? `一部カバレッジ · 最新 ${curveCoverage.present}/${curveCoverage.total} 口座` : "一部カバレッジ")
                  : (curveCoverage ? `Partial coverage · latest ${curveCoverage.present} of ${curveCoverage.total} accounts` : "Partial coverage")}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Market Focus + Your Strategies — two-card desktop row */}
      <div style={{ display: "flex", gap: "0.9rem", alignItems: "stretch", flexWrap: "wrap", marginBottom: "0.9rem" }}>
      {/* Market Focus — HERO (What deserves attention? Why? Now what?) */}
      <div style={{ ...heroGlass, flex: "1 1 560px", minWidth: 320, display: "flex", flexDirection: "column" }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 10, marginBottom: "0.8rem" }}>
          <div className="dashboard-market-controls" style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <span style={secHeader}><i className="ti ti-target" aria-hidden="true" style={{ marginRight: 6 }} />Market Focus</span>
            <select value={symbol} onChange={(e) => setSymbol(e.target.value)} style={selStyle} aria-label="Select market">
              {options.map((s) => { const id = marketIdentity(s); const name = marketName(lang, s); return <option key={s} value={s}>{`${id.glyph ? id.glyph + "  " : ""}${id.name !== s ? `${name} — ${s}` : s}`}</option>; })}
            </select>
            <span style={{ fontSize: "0.7rem", color: "#64748b" }}>Change market</span>
          </div>
          <span style={{ fontSize: "0.7rem", color: "#64748b" }}>{selLoading ? "analysing…" : selAt ? `updated as of ${nowClock(lang, selAt)}` : ""}</span>
        </div>

        {selLoading || !bootLoaded ? <div style={muted}>Analysing {marketName(lang, symbol)}…</div>
          : !selection ? <div style={muted}>Couldn&apos;t analyse {marketName(lang, symbol)} right now. Try another market.</div>
          : <div style={{ display: "flex", flexWrap: "wrap", alignItems: "stretch" }}>
              {/* Zone 1 — Market identity (compact, fully used) */}
              <div style={{ width: 150, minWidth: 140, borderRadius: 12, border: "1px solid rgba(255,255,255,0.07)", background: marketIdentity(symbol).bg, padding: "0.7rem", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", textAlign: "center", gap: 4 }}>
                {marketIdentity(symbol).glyph && <div style={{ fontSize: "1.3rem", lineHeight: 1 }} aria-hidden="true">{marketIdentity(symbol).glyph}</div>}
                <div style={{ fontSize: "0.92rem", fontWeight: 650, color: "#f0f6ff", lineHeight: 1.25 }}>{marketName(lang, symbol)}</div>
                {marketIdentity(symbol).name !== symbol && <div style={{ fontSize: "0.62rem", color: "#64748b", letterSpacing: "0.04em" }}>{symbol}</div>}
                <div style={{ marginTop: 3 }}><MoodIcon mood={smood.key} lang={lang} size={36} /></div>
                {selAt && <div style={{ fontSize: "0.6rem", color: "#64748b", marginTop: 2 }}>as of {nowClock(lang, selAt)}</div>}
              </div>
              {/* Zone 2 — Mood + Why this matters */}
              <div style={{ flex: "1 1 230px", minWidth: 210, margin: "0 0 0 1.1rem", paddingRight: "1.1rem", borderRight: "1px solid rgba(255,255,255,0.06)", display: "flex", flexDirection: "column", justifyContent: "space-between", gap: 9 }}>
                <div>
                  <div style={{ ...microLabel, display: "flex", alignItems: "center" }}><span style={{ marginRight: 5 }}><MoodIcon mood={smood.key} lang={lang} size={14} /></span>Market Mood<InfoDot text="Simple translation of current market conditions. It is not a trade instruction." /></div>
                  <div style={{ fontSize: "1.25rem", fontWeight: 700, color: smood.color, marginBottom: 2 }}>{smood.label}</div>
                  <div style={{ fontSize: "0.78rem", color: "#b7c5dd", marginBottom: 3 }}>{smood.desc}</div>
                  {ms && <div style={{ fontSize: "0.64rem", color: "#64748b" }} title={lang === "ja" ? localizeControlledEnum(lang, "marketState", ms.current_state) : moodDetail(ms.current_state, ctx)}>{lang === "ja" ? `${localizeControlledEnum(lang, "confidence", ms.confidence)}の信頼度・${localizeControlledEnum(lang, "marketState", ms.current_state)}` : `${localizeControlledEnum(lang, "confidence", ms.confidence)} confidence · ${stateHuman(ms.current_state)}`}</div>}
                </div>
                <div style={{ borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 9 }}>
                  <div style={microLabel}><i className="ti ti-checks" aria-hidden="true" style={{ marginRight: 5, color: "#94a3b8" }} />Why this matters<InfoDot text="Explains why the current market state deserves attention." /></div>
                  <div style={{ fontSize: "0.78rem", color: "#b7c5dd" }}>{smood.why}</div>
                </div>
              </div>
              {/* Zone 3 — Worth Researching + Confidence + Risk/action */}
              <div style={{ flex: "1 1 270px", minWidth: 250, paddingLeft: "1.1rem", display: "flex", flexDirection: "column", justifyContent: "space-between", gap: 9 }}>
                <div>
                  <div style={microLabel}><i className="ti ti-flask" aria-hidden="true" style={{ marginRight: 5, color: "#a78bfa" }} />Worth Researching<InfoDot text="Research direction only. Not a recommendation to trade." /></div>
                  {top ? <div style={{ fontSize: "0.84rem", color: "#e9f4ff", display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                    <span><span style={{ fontWeight: 600 }}>{localizeControlledEnum(lang, "strategyFamily", topFamily?.family || top.family)}</span><span style={{ fontSize: "0.74rem", color: "#94a3b8" }}>{lang === "ja" ? " · 注目: " : " · Focus: "}{top.name}</span></span>
                    {px && <Badge color={px.color}>{px.label}</Badge>}
                  </div> : <div style={{ ...muted, fontSize: "0.78rem" }}>No clear strategy fit in this state — watching.</div>}
                </div>
                <div style={{ borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 9 }}>
                  <div style={microLabel}><i className="ti ti-chart-bar" aria-hidden="true" style={{ marginRight: 5, color: "#a78bfa" }} />Research Confidence<InfoDot text="How much historical evidence supports this context." /></div>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                    <Badge color={conf.color}>{conf.label}</Badge>
                    <span style={{ fontSize: "0.72rem", color: "#94a3b8" }}>{conf.note}</span>
                  </div>
                </div>
                <div style={{ borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 9, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10, flexWrap: "wrap" }}>
                  <div style={{ flex: 1, minWidth: 150 }}>
                    <div style={microLabel}><i className="ti ti-alert-triangle" aria-hidden="true" style={{ marginRight: 5, color: "#fbbf24" }} />Main risk<InfoDot text="Highlights what could make this research less reliable." /></div>
                    <div style={{ fontSize: "0.76rem", color: "#b7c5dd" }}>{risk}</div>
                  </div>
                  <Link href="/analytics/strategy-lab" style={actionLink}>Research →</Link>
                </div>
              </div>
            </div>}
        <div style={{ fontSize: "0.68rem", color: "#475569", marginTop: "auto", paddingTop: "0.8rem" }}>Research context — not a trade signal, prediction, or recommendation. &quot;Worth researching&quot; means conditions align for further study, nothing more.</div>
      </div>

      {/* OPEN TRADES — replaces "Your Strategies" (monitoring only). Strategy management remains in
          Broker Accounts → Manage Strategies and in My Strategies. Live floating P/L, 30s read-only refresh,
          account-attributed, scoped by the portfolio selector. */}
      <div className="open-trades-wrap" style={{ flex: "0 1 350px", minWidth: 300, display: "flex" }}>
        <OpenTradesPanel scope={scope} lang={lang} />
      </div>
      </div>

      {/* Withdrawal Intelligence (WP6/PR2) — ONE cohesive, corporate section: compact summary + observed processing
          speed (left) and recent withdrawal history (right), with "View all" to the full /withdrawal-intelligence
          page. FOLLOWS the top-level portfolio scope selector (ALL -> owner-wide incl. unresolved; a specific account
          -> only that account's verified withdrawals, unresolved excluded). Self-hides (renders null) while the feature
          is DARK (metrics endpoint 404 until BROKER_WITHDRAWAL_UX_ENABLED is armed). Observation only; no action. */}
      <div style={{ marginBottom: "0.9rem" }}>
        <WithdrawalIntelligenceSection lang={lang} scope={scope} />
      </div>

      {/* Intelligence Row — Radar (all markets, hero) · Key Events (selected) · Research Evidence (selected) */}
      <div style={{ display: "flex", flexWrap: "wrap", gap: "0.9rem", marginBottom: "0.9rem", alignItems: "stretch" }}>

        {/* Opportunity Radar — ALL markets (UX shell; rows from existing research context only) */}
        <SectionCard icon="radar" title="Opportunity Radar" info="Opportunities and alerts across all markets. Research context only — not trade signals." style={{ flex: "2 1 420px", minWidth: 360 }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, flexWrap: "wrap", marginBottom: 6 }}>
            <span style={{ fontSize: "0.7rem", color: "#64748b" }}>Opportunities and alerts across all markets</span>
            <span style={{ display: "flex", gap: 5, flexWrap: "wrap" }}>
              {["All", "Research", "Breakouts", "Watchlist", "News Risk"].map((tb, i) => (
                <span key={tb} title={i ? "Coming soon" : undefined} style={{ fontSize: "0.64rem", padding: "2px 9px", borderRadius: 999, border: `1px solid ${i ? "rgba(255,255,255,0.07)" : "rgba(74,179,255,0.45)"}`, color: i ? "#475569" : "#4ab3ff", background: i ? "transparent" : "rgba(74,179,255,0.08)" }}>{tb}</span>
              ))}
            </span>
          </div>
          {radarRows.length ? (
            <div style={{ display: "flex", flexDirection: "column" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 10, paddingBottom: 4 }}>
                <div style={{ width: 118, minWidth: 100, fontSize: "0.58rem", color: "#64748b", textTransform: "uppercase", letterSpacing: "0.04em" }}>Market</div>
                <div style={{ minWidth: 88, fontSize: "0.58rem", color: "#64748b", textTransform: "uppercase", letterSpacing: "0.04em" }}>Category</div>
                <div style={{ flex: 1, fontSize: "0.58rem", color: "#64748b", textTransform: "uppercase", letterSpacing: "0.04em" }}>Signal context</div>
                <div style={{ minWidth: 70, textAlign: "right", fontSize: "0.58rem", color: "#64748b", textTransform: "uppercase", letterSpacing: "0.04em" }}>Confidence</div>
              </div>
              {radarRows.slice(0, 5).map((r) => (
                <div key={r.sym} style={{ display: "flex", alignItems: "center", gap: 10, padding: "0.42rem 0", borderTop: "1px solid rgba(255,255,255,0.05)" }}>
                  <div style={{ width: 118, minWidth: 100, display: "flex", alignItems: "center", gap: 6 }}>
                    {marketIdentity(r.sym).glyph && <span aria-hidden="true" style={{ fontSize: "0.82rem", lineHeight: 1 }}>{marketIdentity(r.sym).glyph}</span>}
                    <span style={{ fontSize: "0.78rem", fontWeight: 600, color: "#e9f4ff", whiteSpace: "nowrap" }}>{r.sym.replace(/^\./, "").replace(/cash$/i, "").toUpperCase()}</span>
                  </div>
                  <div style={{ minWidth: 88 }}><Badge color={r.catColor}>{r.category}</Badge></div>
                  <div style={{ flex: 1, fontSize: "0.72rem", color: "#94a3b8" }}>{r.note}</div>
                  <div style={{ minWidth: 70, textAlign: "right" }} title={`${r.conf} confidence`}>
                    <div aria-hidden="true" style={{ fontSize: "0.66rem", letterSpacing: 2, color: "#8fb7e8", lineHeight: 1.1 }}>
                      {"●".repeat(r.confLevel)}<span style={{ color: "rgba(255,255,255,0.16)" }}>{"●".repeat(3 - r.confLevel)}</span>
                    </div>
                    <div style={{ fontSize: "0.6rem", color: "#64748b", marginTop: 1 }}>{r.conf}</div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div style={{ padding: "0.8rem 0", textAlign: "center" }}>
              <div style={{ fontSize: "0.8rem", color: "#94a3b8" }}>{bootLoaded ? "Opportunity Intelligence coming soon" : "Scanning available research context…"}</div>
              <div style={{ fontSize: "0.7rem", color: "#475569", marginTop: 3 }}>No opportunities currently meet review criteria.</div>
            </div>
          )}
        </SectionCard>

        {/* Key Events — SELECTED market only */}
        <SectionCard icon="calendar-event" title={`Key Events (${marketName(lang, symbol)})`} info="External factors that may affect the selected market, from available market-context research." style={{ flex: "1 1 250px", minWidth: 250, display: "flex", flexDirection: "column" }}>
          <div style={{ ...microLabel, marginBottom: 7 }}>Relevant to: {ccys.join(" · ")}</div>
          {hasEvent
            ? <div style={{ borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 9, display: "flex", alignItems: "flex-start", gap: 10 }}>
                <Badge color={ms?.current_state === "NEWS_SHOCK" ? "red" : "yellow"}>{lang === "ja" ? `${localizeControlledEnum(lang, "confidence", newsImpact || "HIGH")}の影響` : `${newsImpact || "HIGH"} impact`}</Badge>
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: "0.82rem", color: "#e9f4ff", fontWeight: 500 }}>{ms?.current_state === "NEWS_SHOCK" ? "High-impact event nearby" : "Elevated news context"}</div>
                  {newsEvidence && <div style={{ fontSize: "0.74rem", color: "#94a3b8", marginTop: 2 }}>{localizeBackendCustomerText(lang, newsEvidence, "evidence")}</div>}
                  <div style={{ fontSize: "0.68rem", color: "#64748b", marginTop: 5 }}>Conditions can move quickly around high-impact events — research context only.</div>
                </div>
              </div>
            : <div style={{ borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 9 }}>
                <div style={muted}>No major scheduled events found for this market right now.</div>
                <div style={{ fontSize: "0.7rem", color: "#475569", marginTop: 4 }}>Based on current market-context research. Always check your economic calendar before trading.</div>
              </div>}
          <div style={{ marginTop: "auto", borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 8, display: "flex", alignItems: "center", gap: 7 }}>
            <span title="Coming soon" style={{ fontSize: "0.74rem", color: "#475569", cursor: "default" }}>View full calendar →</span>
            <span style={{ fontSize: "0.58rem", color: "#475569", border: "1px solid rgba(255,255,255,0.08)", borderRadius: 999, padding: "1px 7px" }}>Soon</span>
          </div>
        </SectionCard>

        {/* Research Evidence — SELECTED market only ("Why we like this idea") */}
        <SectionCard icon="database" title={`Research Evidence (${marketName(lang, symbol)})`} info="Why GuvFX considers the selected market worth researching." style={{ flex: "1 1 250px", minWidth: 250, display: "flex", flexDirection: "column" }}>
          {!selection ? <div style={muted}>Select a market to see its research evidence.</div>
            : <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                <div style={{ ...microLabel }}>Why we like this idea</div>
                <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                  <div style={{ fontSize: "0.78rem", color: top?.kb_observations ? "#b7c5dd" : "#64748b", display: "flex", gap: 7 }}>
                    <i className={top?.kb_observations ? "ti ti-check" : "ti ti-circle-dashed"} aria-hidden="true" style={{ color: top?.kb_observations ? "#86efac" : "#64748b", fontSize: 13, marginTop: 1 }} />
                    {top?.kb_observations ? `${top.kb_observations} similar historical condition${top.kb_observations === 1 ? "" : "s"} observed` : "Historical evidence unavailable"}
                  </div>
                  <div style={{ fontSize: "0.78rem", color: top?.kb_avg_quality != null ? "#b7c5dd" : "#64748b", display: "flex", gap: 7 }}>
                    <i className={top?.kb_avg_quality != null ? "ti ti-check" : "ti ti-circle-dashed"} aria-hidden="true" style={{ color: top?.kb_avg_quality != null ? "#86efac" : "#64748b", fontSize: 13, marginTop: 1 }} />
                    {top?.kb_avg_quality != null ? `Average historical quality ${top.kb_avg_quality}%` : "Waiting for additional observations"}
                  </div>
                  <div style={{ fontSize: "0.78rem", color: "#b7c5dd", display: "flex", gap: 7 }}>
                    <i className={(selection.warnings || []).length ? "ti ti-alert-triangle" : "ti ti-check"} aria-hidden="true" style={{ color: (selection.warnings || []).length ? "#fbbf24" : "#86efac", fontSize: 13, marginTop: 1 }} />
                    {(selection.warnings || []).length ? `${selection.warnings!.length} caution${selection.warnings!.length === 1 ? "" : "s"} noted in current research` : "No major conflicting observations"}
                  </div>
                </div>
                <div style={{ borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 8 }}>
                  <div style={microLabel}>Research Confidence</div>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                    <Badge color={conf.color}>{conf.label}</Badge>
                    <span style={{ fontSize: "0.72rem", color: "#94a3b8" }}>{conf.note}</span>
                  </div>
                </div>
              </div>}
          <div style={{ marginTop: "auto", borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 8 }}>
            <Link href={`/analytics/strategy-lab${symbol ? `?symbol=${encodeURIComponent(symbol)}&timeframe=H1` : ""}`} style={{ fontSize: "0.74rem", color: "#4ab3ff", textDecoration: "none" }}>Research this setup →</Link>
          </div>
        </SectionCard>

      </div>

      {/* Onboarding (only if incomplete) */}
      {bootLoaded && !setupComplete && (
        <div style={{ ...glass, marginTop: "0.9rem" }}>
          <div style={secHeader}><i className="ti ti-rocket" aria-hidden="true" style={{ marginRight: 6 }} />Get set up</div>
          <div style={{ display: "flex", gap: "1.25rem", flexWrap: "wrap", fontSize: "0.82rem" }}>
            <span style={{ color: strategies.length ? "#86efac" : "#94a3b8" }}>{strategies.length ? "✓" : "○"} <Link href="/strategies/create" style={{ color: "inherit", textDecoration: "none" }}>Create a strategy</Link></span>
            <span style={{ color: accounts.length ? "#86efac" : "#94a3b8" }}>{accounts.length ? "✓" : "○"} <Link href="/accounts" style={{ color: "inherit", textDecoration: "none" }}>Link an account</Link></span>
            <span style={{ color: "#94a3b8" }}>○ <Link href="/backtests" style={{ color: "inherit", textDecoration: "none" }}>Run a backtest</Link></span>
          </div>
        </div>
      )}

      <div style={{ fontSize: "0.7rem", color: "#475569", padding: "0.7rem 0" }}>Trading Intelligence — research context from historical observations and strategy criteria. Not a prediction, signal, or recommendation to trade.</div>
    </div>
    </LocalizedBetaSurface>
  );
}
