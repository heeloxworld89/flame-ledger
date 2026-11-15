import type { Receipt as ReceiptT } from "../../types/generated";
import { HONEST_LIMITS } from "../../lib/receipts";

/**
 * One click on any value -> its source: raw cell / TM row / calibration cells, verbatim quote, transform, anomalies,
 * and the honest-limits list. Accepts one receipt or a bundle (a Panel A point has several values).
 */
export function Receipt({ receipt, receipts, title, onClose, limits = HONEST_LIMITS }: {
  receipt?: ReceiptT | null; receipts?: ReceiptT[]; title?: string; onClose?: () => void; limits?: string[];
}) {
  const list = receipts ?? (receipt ? [receipt] : []);
  return (
    <aside data-testid="panel-receipt" aria-label="Receipt"
      className="rounded-md border border-[var(--color-line)] bg-[var(--color-panel)] p-3 text-sm lg:sticky lg:top-3 lg:max-h-[calc(100vh-1.5rem)] lg:overflow-y-auto">
      <div className="mb-2 flex items-center justify-between">
        <h2 className="text-sm font-semibold tracking-wide text-[var(--color-mute)] uppercase">Receipt{title ? ` · ${title}` : ""}</h2>
        {list.length > 0 && onClose && <button onClick={onClose} className="text-xs text-[var(--color-mute)]">close</button>}
      </div>
      {list.length === 0 ? (
        <p className="text-[var(--color-mute)]">Select any value to see where it came from.</p>
      ) : (
        <div className="space-y-3">
          {list.map((r, k) => (
            <section key={k} className="border-t border-[var(--color-line)] pt-2 first:border-0 first:pt-0">
              <div className="num text-xs"><span className="text-[var(--color-mute)]">{r.field}</span> = {String(r.value)} {r.unit ?? ""}
                {r.confidence && <span className="text-[var(--color-mute)]"> · confidence {r.confidence}</span>}</div>
              <ul className="mt-1 space-y-1">
                {r.prov.map((p, i) => (
                  <li key={i} className="text-xs">
                    <span className="num break-all text-[var(--color-mute)]">{p.source_id} · {p.locator}</span>
                    <button className="ml-1 text-[10px] text-[var(--color-mute)] underline"
                      onClick={() => { try { void navigator.clipboard?.writeText(`${p.source_file} :: ${p.locator}`); } catch { /* clipboard blocked */ } }}>copy</button>
                    <br />“{p.quote}”
                  </li>
                ))}
              </ul>
              {r.transform && <div className="num mt-1 break-all text-[10px] text-[var(--color-mute)]">transform: {r.transform}</div>}
              {r.anomalies.length > 0 && (
                <ul className="mt-1 space-y-0.5 text-[10px]">
                  {r.anomalies.map((a) => (
                    <li key={a.anomaly_id}><span className="text-[var(--color-warn)]">{a.reason_code}</span> · {a.reason} · raw “{a.raw}” → {a.resolution}</li>
                  ))}
                </ul>
              )}
            </section>
          ))}
          <section className="border-t border-[var(--color-line)] pt-2">
            <div className="text-[10px] font-semibold uppercase text-[var(--color-mute)]">What these numbers do not tell you</div>
            <ul className="mt-1 list-disc pl-4 text-[10px] text-[var(--color-mute)]">{limits.map((h) => <li key={h}>{h}</li>)}</ul>
          </section>
        </div>
      )}
    </aside>
  );
}
