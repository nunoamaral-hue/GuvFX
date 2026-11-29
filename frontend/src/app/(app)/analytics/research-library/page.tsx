"use client";

import { useCallback, useEffect, useState, type CSSProperties } from "react";
import { apiFetch } from "@/lib/api";
import { useLang } from "@/components/AppShell";

// ─────────────────────────────────────────────────────────────────
// Research Library
//
// Two entry points: add a source you already have, and find sources online
// for a research question (replaceable fixture adapter in this build). A
// supported claim becomes an editable, cited Strategy Lab hypothesis — or a
// blocked one when required inputs are missing. Retrieved text is research
// material only and never directs the system.
// ─────────────────────────────────────────────────────────────────

type DiscoverResult = {
  title: string;
  kind: string;
  author_or_publisher: string;
  url: string;
  publication_date: string;
  access_level: string;
  permitted_use: string;
  snippet: string;
  selection_reason: string;
  supports: string;
  contradicts: string;
  citation: Record<string, unknown>;
  page_refs: string;
};

type DiscoverResponse = {
  query_id: number;
  adapter: string;
  result_count: number;
  results: DiscoverResult[];
  saved_source_ids: number[];
};

type SourceDict = {
  id: number;
  kind: string;
  title: string;
  author_or_publisher: string;
  permitted_use: string;
  access_level: string;
  is_citation_only: boolean;
  citation: Record<string, unknown>;
};

type Hypothesis = {
  id: number;
  status: string;
  claim: string;
  hypothesis_text: string;
  rule: { template?: string; parameters?: Record<string, number> };
  baseline: string;
  required_data: string[];
  available_data: string[];
  gaps: string[];
  citation: Record<string, unknown>;
  spec_payload: Record<string, unknown>;
};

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
const btn: CSSProperties = { ...field, width: "auto", cursor: "pointer", color: "#4ab3ff", fontWeight: 600 };
const secHeader: CSSProperties = {
  fontSize: "0.82rem", textTransform: "uppercase", letterSpacing: "0.05em",
  color: "#8aa0bd", fontWeight: 600, marginBottom: "0.7rem",
};

function accessColor(a: string): string {
  if (a === "full_text") return "#86efac";
  if (a === "snippet") return "#fbbf24";
  return "#94a3b8";
}

export default function ResearchLibraryPage() {
  const lang = useLang();
  const bi = (en: string, ja: string) => (lang === "ja" ? ja : en);

  const [question, setQuestion] = useState("");
  const [discover, setDiscover] = useState<DiscoverResponse | null>(null);
  const [sources, setSources] = useState<SourceDict[]>([]);
  const [hypothesis, setHypothesis] = useState<Hypothesis | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState("");
  const [mode, setMode] = useState<"fixture" | "live">("fixture");

  // Propose form
  const [claim, setClaim] = useState("");
  const [symbol, setSymbol] = useState("EURUSD");
  const [timeframe, setTimeframe] = useState("M1");
  const [sourceId, setSourceId] = useState<number | "">("");
  const [pendingCitation, setPendingCitation] = useState<Record<string, unknown>>({});
  const [pendingTitle, setPendingTitle] = useState("");
  // Separately-verified citation: a live-search citation is display-only and its
  // provider fields are not persisted unless the user confirms them against the
  // canonical source here (sent as verified:true).
  const [verTitle, setVerTitle] = useState("");
  const [verUrl, setVerUrl] = useState("");
  const [verAuthor, setVerAuthor] = useState("");
  const [verChecked, setVerChecked] = useState(false);

  // Add-source form
  const [newKind, setNewKind] = useState("paper");
  const [newTitle, setNewTitle] = useState("");
  const [newAuthor, setNewAuthor] = useState("");
  const [newUrl, setNewUrl] = useState("");
  const [newPermitted, setNewPermitted] = useState("citation_only");
  const [newAccess, setNewAccess] = useState("metadata_only");

  const loadSources = useCallback(async () => {
    try {
      setSources(await apiFetch<SourceDict[]>("/api/library/sources/"));
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }, []);

  useEffect(() => {
    loadSources();
    try {
      const q = new URLSearchParams(window.location.search).get("q");
      if (q) {
        setQuestion(q);
        setClaim(q);
      }
    } catch {
      /* ignore */
    }
  }, [loadSources]);

  async function runDiscover() {
    setBusy("discover");
    setError(null);
    try {
      const resp = await apiFetch<DiscoverResponse>("/api/library/discover/", {
        method: "POST",
        body: JSON.stringify({ question, adapter_name: mode }),
      });
      setDiscover(resp);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy("");
    }
  }

  async function addSource() {
    setBusy("add");
    setError(null);
    try {
      await apiFetch("/api/library/sources/", {
        method: "POST",
        body: JSON.stringify({
          kind: newKind, title: newTitle, author_or_publisher: newAuthor,
          source_url: newUrl, permitted_use: newPermitted, access_level: newAccess,
        }),
      });
      setNewTitle("");
      setNewAuthor("");
      setNewUrl("");
      await loadSources();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy("");
    }
  }

  async function propose() {
    setBusy("propose");
    setError(null);
    try {
      const body: Record<string, unknown> = { claim, symbol, timeframe };
      if (sourceId !== "") {
        body.source_id = sourceId;
      } else if (verChecked && verTitle.trim()) {
        // Separately-verified canonical citation: persist it via the SEPARATE
        // manual source path (add a source the user attests to), then cite it.
        // The inline path is display-only — the backend strips provider fields
        // from an inline citation when storage rights are off.
        const src = await apiFetch<SourceDict>("/api/library/sources/", {
          method: "POST",
          body: JSON.stringify({
            kind: "url",
            title: verTitle.trim(),
            author_or_publisher: verAuthor.trim(),
            source_url: verUrl.trim(),
            permitted_use: "citation_only",
            access_level: "metadata_only",
            citation: {
              title: verTitle.trim(),
              url: verUrl.trim(),
              authors: verAuthor.trim() ? [verAuthor.trim()] : [],
            },
          }),
        });
        body.source_id = src.id;
        await loadSources();
      } else if (Object.keys(pendingCitation).length > 0) {
        // Un-verified live citation stays display-only; the backend strips its
        // provider-derived fields (title/url/source/snippet) before saving.
        body.citation = pendingCitation;
        body.source_title = pendingTitle;
      }
      const h = await apiFetch<Hypothesis>("/api/library/propose/", {
        method: "POST",
        body: JSON.stringify(body),
      });
      setHypothesis(h);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy("");
    }
  }

  return (
    <div style={{ maxWidth: 1100, margin: "0 auto" }}>
      <h1 style={{ fontSize: "2rem", marginBottom: "0.25rem" }}>{bi("Research Library", "リサーチライブラリ")}</h1>
      <p style={{ fontSize: "0.85rem", color: "#b7c5dd", marginBottom: "1.1rem" }}>
        {bi(
          "Sources and cited hypotheses feed Strategy Lab. Fixture search in this build; retrieved text is research material only.",
          "ソースと引用付き仮説が戦略ラボに供給されます。このビルドではフィクスチャ検索で、取得テキストは研究資料としてのみ扱います。"
        )}
      </p>

      {error && (
        <div style={{ ...box, borderColor: "rgba(248,113,113,0.35)", color: "#f87171", fontSize: "0.82rem" }}>{error}</div>
      )}

      {/* Entry point 2 — find sources online */}
      <div style={box}>
        <div style={secHeader}>{bi("Find sources for a question", "質問のソースを検索")}</div>
        <div style={{ display: "flex", gap: "0.6rem", alignItems: "flex-end", flexWrap: "wrap" }}>
          <div style={{ flex: 1, minWidth: 260 }}>
            <label style={label}>{bi("Research question", "リサーチの質問")}</label>
            <input style={field} value={question} onChange={(e) => setQuestion(e.target.value)}
              placeholder={bi("e.g. Does EURUSD mean-revert intraday?", "例: EURUSDは日中に平均回帰する？")} />
          </div>
          <div>
            <label style={label}>{bi("Source", "ソース")}</label>
            <select style={{ ...field, width: "auto" }} value={mode} onChange={(e) => setMode(e.target.value as "fixture" | "live")}>
              <option value="fixture">{bi("Fixture", "フィクスチャ")}</option>
              <option value="live">{bi("Live web", "ライブWeb")}</option>
            </select>
          </div>
          <button style={btn} onClick={runDiscover} disabled={busy === "discover" || !question}>
            {busy === "discover" ? bi("Searching…", "検索中…") : bi("Search", "検索")}
          </button>
        </div>

        {discover && (
          <div style={{ marginTop: "0.9rem" }}>
            <div style={{ fontSize: "0.74rem", color: "#64748b", marginBottom: "0.5rem" }}>
              {bi("Adapter", "アダプター")}: {discover.adapter} · {discover.result_count} {bi("results", "件")}
            </div>
            {discover.results.map((r, i) => (
              <div key={i} style={{ ...box, marginBottom: "0.7rem", background: "rgba(15,23,42,0.35)" }}>
                <div style={{ display: "flex", justifyContent: "space-between", gap: 8, flexWrap: "wrap" }}>
                  <div style={{ fontSize: "0.9rem", color: "#e5f4ff", fontWeight: 600 }}>{r.title}</div>
                  <span style={{ fontSize: "0.68rem", color: accessColor(r.access_level), border: `1px solid ${accessColor(r.access_level)}`, borderRadius: 999, padding: "1px 8px", height: "fit-content" }}>
                    {r.access_level}
                  </span>
                </div>
                <div style={{ fontSize: "0.74rem", color: "#8aa0bd", margin: "2px 0" }}>
                  {r.kind} · {r.author_or_publisher} · {r.publication_date} · {bi("use", "利用")}: {r.permitted_use}
                </div>
                {r.selection_reason && <div style={{ fontSize: "0.78rem", color: "#cbd5e1" }}><b>{bi("Why", "理由")}:</b> {r.selection_reason}</div>}
                {r.supports && <div style={{ fontSize: "0.78rem", color: "#86efac" }}><b>{bi("Supports", "支持")}:</b> {r.supports}</div>}
                {r.contradicts && <div style={{ fontSize: "0.78rem", color: "#fbbf24" }}><b>{bi("Contradicts", "反証")}:</b> {r.contradicts}</div>}
                {r.snippet && <div style={{ fontSize: "0.74rem", color: "#94a3b8", marginTop: 3 }}>{r.snippet}</div>}
                <button style={{ ...field, width: "auto", cursor: "pointer", marginTop: 6 }}
                  onClick={() => {
                    setClaim(r.supports || r.snippet || r.title);
                    setPendingCitation(r.citation || {});
                    setPendingTitle(r.title);
                    setSourceId("");
                    // Pre-fill the verify fields from the result so the user can
                    // confirm them against the canonical source; unchecked by default.
                    setVerTitle(r.title);
                    setVerUrl(r.url || "");
                    setVerAuthor(r.author_or_publisher || "");
                    setVerChecked(false);
                    window.scrollTo({ top: 0, behavior: "smooth" });
                  }}>
                  {bi("Turn into a hypothesis ↑", "仮説にする ↑")}
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Turn a claim into a cited hypothesis */}
      <div style={box}>
        <div style={secHeader}>{bi("Propose a cited hypothesis", "引用付き仮説を提案")}</div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: "0.6rem" }}>
          <div style={{ gridColumn: "1 / -1" }}>
            <label style={label}>{bi("Supported claim", "支持される主張")}</label>
            <textarea style={{ ...field, minHeight: 48 }} value={claim} onChange={(e) => setClaim(e.target.value)} />
          </div>
          <div><label style={label}>{bi("Symbol", "銘柄")}</label><input style={field} value={symbol} onChange={(e) => setSymbol(e.target.value)} /></div>
          <div><label style={label}>{bi("Timeframe", "時間軸")}</label><input style={field} value={timeframe} onChange={(e) => setTimeframe(e.target.value)} /></div>
          <div>
            <label style={label}>{bi("Cite source", "引用ソース")}</label>
            <select style={field} value={sourceId} onChange={(e) => setSourceId(e.target.value ? Number(e.target.value) : "")}>
              <option value="">{bi("(none)", "(なし)")}</option>
              {sources.map((s) => <option key={s.id} value={s.id}>{s.title.slice(0, 40)}</option>)}
            </select>
          </div>
        </div>

        {/* Separately-verified citation (shown when no saved source is cited). A
            live-search result is display-only: its provider fields are not saved
            unless the user confirms them here against the canonical source. */}
        {sourceId === "" && (
          <div style={{ marginTop: "0.7rem", padding: "0.7rem 0.8rem", border: "1px dashed rgba(255,255,255,0.14)", borderRadius: 8 }}>
            <div style={{ fontSize: "0.74rem", color: "#94a3b8", marginBottom: "0.5rem" }}>
              {bi(
                "Verify the citation against the canonical source. Live web results are shown for reference only; confirming here saves the citation as one of your sources (the manual path) and cites it.",
                "引用を正規のソースと照合してください。ライブWeb結果は参考表示のみです。ここで確認すると、引用はあなたのソース（手動パス）として保存され、引用されます。"
              )}
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: "0.6rem" }}>
              <div style={{ gridColumn: "1 / -1" }}>
                <label style={label}>{bi("Citation title", "引用タイトル")}</label>
                <input style={field} value={verTitle} onChange={(e) => setVerTitle(e.target.value)} />
              </div>
              <div><label style={label}>URL</label><input style={field} value={verUrl} onChange={(e) => setVerUrl(e.target.value)} /></div>
              <div><label style={label}>{bi("Author / publisher", "著者/発行者")}</label><input style={field} value={verAuthor} onChange={(e) => setVerAuthor(e.target.value)} /></div>
            </div>
            <label style={{ display: "flex", alignItems: "center", gap: 8, marginTop: "0.6rem", fontSize: "0.78rem", color: "#cbd5e1", cursor: "pointer" }}>
              <input type="checkbox" checked={verChecked} onChange={(e) => setVerChecked(e.target.checked)} />
              {bi("I verified this citation from the canonical source", "この引用を正規のソースで確認しました")}
            </label>
            {pendingCitation.provenance === "live_search" && !(verChecked && verTitle.trim()) && (
              <div style={{ fontSize: "0.72rem", color: "#fbbf24", marginTop: 5 }}>
                {bi(
                  "This live result will be carried as a pending, unverified citation — its provider title/URL will not be stored.",
                  "このライブ結果は未確認の保留引用として引き継がれ、プロバイダーのタイトル/URLは保存されません。"
                )}
              </div>
            )}
          </div>
        )}

        <button style={{ ...btn, marginTop: "0.7rem" }} onClick={propose} disabled={busy === "propose" || !claim}>
          {busy === "propose" ? bi("Proposing…", "提案中…") : bi("Propose →", "提案 →")}
        </button>

        {hypothesis && (
          <div style={{ ...box, marginTop: "0.8rem", marginBottom: 0 }}>
            <div style={{ marginBottom: "0.5rem" }}>
              <span style={{
                fontSize: "0.78rem", fontWeight: 700,
                color: hypothesis.status === "ready_for_spec" ? "#86efac" : "#fbbf24",
                border: `1px solid ${hypothesis.status === "ready_for_spec" ? "#86efac" : "#fbbf24"}`,
                borderRadius: 999, padding: "2px 10px",
              }}>
                {hypothesis.status === "ready_for_spec" ? bi("Ready for Strategy Lab", "戦略ラボ準備完了") : bi("Blocked — missing inputs", "ブロック — 入力不足")}
              </span>
            </div>
            <div style={{ fontSize: "0.82rem", color: "#cbd5e1", marginBottom: "0.5rem" }}>{hypothesis.hypothesis_text}</div>
            <div style={{ fontSize: "0.76rem", color: "#9fb2cc" }}>
              {bi("Rule", "ルール")}: {hypothesis.rule?.template} · {bi("baseline", "ベースライン")}: {hypothesis.baseline}
            </div>
            <div style={{ fontSize: "0.76rem", color: "#9fb2cc", marginTop: 3 }}>
              {bi("Required", "必要データ")}: {hypothesis.required_data.join(", ")}
            </div>
            {hypothesis.gaps.length > 0 && (
              <div style={{ fontSize: "0.78rem", color: "#fbbf24", marginTop: 3 }}>
                {bi("Missing", "不足")}: {hypothesis.gaps.join(", ")}
              </div>
            )}
            {Object.keys(hypothesis.citation || {}).length > 0 && (
              <div style={{ fontSize: "0.72rem", color: "#64748b", marginTop: 5 }}>
                {bi("Citation carried through", "引用を引き継ぎ")}: {String((hypothesis.citation as { title?: string }).title ?? "")}
              </div>
            )}
            {hypothesis.status === "ready_for_spec" && (
              <pre style={{ fontSize: "0.68rem", color: "#8aa0bd", background: "#0b1220", padding: "0.6rem", borderRadius: 6, marginTop: "0.6rem", overflowX: "auto" }}>
{JSON.stringify(hypothesis.spec_payload, null, 2)}
              </pre>
            )}
          </div>
        )}
      </div>

      {/* Entry point 1 — add a source I already have */}
      <div style={box}>
        <div style={secHeader}>{bi("Add a source I have", "手元のソースを追加")}</div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: "0.6rem" }}>
          <div style={{ gridColumn: "1 / -1" }}><label style={label}>{bi("Title", "タイトル")}</label><input style={field} value={newTitle} onChange={(e) => setNewTitle(e.target.value)} /></div>
          <div><label style={label}>{bi("Author / publisher", "著者/発行者")}</label><input style={field} value={newAuthor} onChange={(e) => setNewAuthor(e.target.value)} /></div>
          <div><label style={label}>URL</label><input style={field} value={newUrl} onChange={(e) => setNewUrl(e.target.value)} /></div>
          <div>
            <label style={label}>{bi("Kind", "種類")}</label>
            <select style={field} value={newKind} onChange={(e) => setNewKind(e.target.value)}>
              <option value="paper">paper</option><option value="official_statistics">official_statistics</option>
              <option value="broker_doc">broker_doc</option><option value="book">book</option>
              <option value="pdf">pdf</option><option value="url">url</option><option value="other">other</option>
            </select>
          </div>
          <div>
            <label style={label}>{bi("Permitted use", "利用許可")}</label>
            <select style={field} value={newPermitted} onChange={(e) => setNewPermitted(e.target.value)}>
              <option value="store_full_text">store_full_text</option>
              <option value="citation_only">citation_only</option>
              <option value="unknown">unknown</option>
            </select>
          </div>
          <div>
            <label style={label}>{bi("Access level", "アクセスレベル")}</label>
            <select style={field} value={newAccess} onChange={(e) => setNewAccess(e.target.value)}>
              <option value="full_text">full_text</option><option value="snippet">snippet</option><option value="metadata_only">metadata_only</option>
            </select>
          </div>
        </div>
        <button style={{ ...btn, marginTop: "0.7rem" }} onClick={addSource} disabled={busy === "add" || !newTitle}>
          {busy === "add" ? bi("Saving…", "保存中…") : bi("Add source", "ソースを追加")}
        </button>
      </div>

      {/* My sources */}
      <div style={box}>
        <div style={secHeader}>{bi("My sources", "マイソース")} ({sources.length})</div>
        {sources.length === 0 && <div style={{ fontSize: "0.78rem", color: "#64748b" }}>{bi("No sources yet.", "まだソースがありません。")}</div>}
        {sources.map((s) => (
          <div key={s.id} style={{ fontSize: "0.8rem", color: "#cbd5e1", padding: "4px 0", borderTop: "1px solid rgba(255,255,255,0.05)" }}>
            <b>{s.title}</b> <span style={{ color: "#64748b" }}>· {s.kind} · {s.permitted_use}{s.is_citation_only ? bi(" · citation-only", " · 引用のみ") : ""}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
