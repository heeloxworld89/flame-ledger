import { useState } from "react";
import type { AnswerOk, InterpreterAnswer, PresetAnswersFile, Receipt as ReceiptT } from "../../types/generated";
import { Panel } from "../../components/Panel";
import { citationGroups } from "../../lib/interpReceipts";
import { REFUSAL } from "../../lib/contract";

const MAX = 500;
type Status = { state: "idle" } | { state: "loading" } | { state: "error"; message: string };

/**
 * Interpret: grounded Claude answers. Every sentence carries citation badges, otherwise the exact refusal string.
 * Preset chips render the cached answers with no network call (the demo survives an API outage).
 * A badge opens the receipt for its citation (onSelect).
 */
export function Interpreter({ presets, endpoint = "/api/interpret", onSelect }: {
  presets: PresetAnswersFile; endpoint?: string; onSelect?: (title: string, receipts: ReceiptT[]) => void;
}) {
  const cachedAnswers = presets.answers.filter((a): a is AnswerOk => a.kind === "answer");
  const [question, setQuestion] = useState("");
  const [shown, setShown] = useState<InterpreterAnswer | null>(cachedAnswers[0] ?? presets.answers[0] ?? null);
  const [liveOff, setLiveOff] = useState(false);
  const [status, setStatus] = useState<Status>({ state: "idle" });

  async function ask() {
    const q = question.trim().slice(0, MAX);
    if (!q || status.state === "loading") return;
    setStatus({ state: "loading" });
    try {
      const r = await fetch(endpoint, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ question: q }) });
      if (r.status === 429) { setStatus({ state: "error", message: "Too many questions from this address. Try again in a minute." }); return; }
      const body = (await r.json()) as InterpreterAnswer;
      if (!body || (body.kind !== "answer" && body.kind !== "refusal")) throw new Error("bad response");
      // A service error is not a refusal: the sources were never consulted, so the refusal string would be false here.
      if (body.kind === "refusal" && body.reason_code === "api_error") {
        setLiveOff(true);
        setStatus({ state: "error", message: "Live answers are unavailable right now (service error), so this question was not answered. The preset questions above still work." });
        return;
      }
      setLiveOff(false);
      setShown(body);
      setStatus({ state: "idle" });
    } catch {
      setStatus({ state: "error", message: "Could not reach the interpreter. The cached answers still work." });
    }
  }

  return (
    <Panel testId="panel-interpreter" title="Interpreter · cited answers only" meta={presets.meta} empty={false} emptyText="">
      <div className="space-y-3">
        {cachedAnswers.length > 0 && (
          <div className="flex flex-wrap gap-1" aria-label="Preset questions">
            {cachedAnswers.map((a) => (
              <button key={a.question} data-testid="preset-chip" onClick={() => { setShown(a); setLiveOff(false); setStatus({ state: "idle" }); }}
                aria-pressed={shown?.question === a.question}
                className={`rounded border px-2 py-0.5 text-left text-xs ${shown?.question === a.question ? "border-[var(--color-accent)] text-[var(--color-accent)]" : "border-[var(--color-line)]"}`}>
                {a.question}
              </button>))}
          </div>)}

        <form className="space-y-1" onSubmit={(e) => { e.preventDefault(); void ask(); }}>
          <div className="flex gap-2">
            <input aria-label="Question" value={question} maxLength={MAX} onChange={(e) => setQuestion(e.target.value.slice(0, MAX))}
              className="min-w-0 flex-1 rounded border border-[var(--color-line)] bg-transparent px-2 py-1 text-sm" placeholder="Ask about the PSI investigations" />
            <button type="submit" disabled={status.state === "loading" || !question.trim()}
              className="rounded border border-[var(--color-accent)] px-2 text-sm text-[var(--color-accent)] disabled:opacity-50">
              {status.state === "loading" ? "Checking…" : "Ask"}
            </button>
          </div>
          <div className="num text-right text-[10px] text-[var(--color-mute)]" data-testid="char-count">{question.length}/{MAX}</div>
        </form>

        <div aria-live="polite">
          {status.state === "loading" && <p data-testid="interp-loading" className="text-xs text-[var(--color-mute)]">Checking the sources. Every sentence must quote one, verbatim.</p>}
          {status.state === "error" && <p role="alert" className="text-xs text-red-400">{status.message}</p>}
          {status.state !== "loading" && shown && <Answer a={shown} onSelect={onSelect} />}
          {status.state !== "loading" && liveOff && (
            <p className="mt-1 text-[10px] text-[var(--color-mute)]">Live answers are off right now; only the preset questions are answered.</p>)}
        </div>
      </div>
    </Panel>
  );
}

function Answer({ a, onSelect }: { a: InterpreterAnswer; onSelect?: (title: string, receipts: ReceiptT[]) => void }) {
  if (a.kind === "refusal") {
    return (
      <div data-testid="answer-refusal" className="text-sm">
        <div className="text-xs text-[var(--color-mute)]">{a.question}{a.cached && <> · <span data-testid="cached-label">cached</span></>}</div>
        <p>{a.text}</p>
      </div>
    );
  }
  const g = citationGroups(a);
  return (
    <div data-testid="answer-ok" className="text-sm">
      <div className="mb-1 text-xs text-[var(--color-mute)]">{a.question}{a.cached && <> · <span data-testid="cached-label">cached</span></>}</div>
      <p>
        {a.sentences.map((s, i) => (
          <span key={i}>{s.text}{" "}
            {g.marks(s.citation_ids).map((id) => {
              const c = a.citations.find((x) => x.id === id);
              return (
                <button key={id} data-testid="citation-badge" data-id={id} title={c ? `${c.title}: “${c.cited_text ?? ""}”` : id}
                  onClick={() => onSelect?.(c?.title ?? id, g.receipts(id))}
                  className="num align-super text-[10px] text-[var(--color-accent)] hover:underline">[{g.num(id)}]</button>);
            })}{" "}
          </span>))}
      </p>
      {(a.not_in_sources ?? []).length > 0 && (
        <ul data-testid="not-in-sources" className="mt-1 space-y-0.5 text-sm">
          {a.not_in_sources!.map((x) => <li key={x}><span className="text-[var(--color-mute)]">{x[0].toUpperCase() + x.slice(1)}:</span> {REFUSAL}</li>)}
        </ul>)}
      <ol className="mt-2 space-y-0.5 text-[10px] text-[var(--color-mute)]">
        {g.groups.map(({ base, citations: cs }, i) => (
          <li key={base}><span className="num">[{i + 1}]</span> {cs[0].title} · <span className="num break-all">{cs[0].source_id}{cs[0].locator ? ` · ${cs[0].locator}` : ""}</span>{cs.length > 1 ? ` · ${cs.length} quotes` : ""}</li>))}
      </ol>
      <div className="mt-1 text-[10px] text-[var(--color-mute)]">model: {a.model}</div>
    </div>
  );
}
