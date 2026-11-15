import type { CentrifugeSign, CompensationFactorRow, CompensationFile, Receipt, SourcedValue } from "../../types/generated";
import { Panel } from "../../components/Panel";
import { rowReceipts, signReceipt, sourcedReceipt } from "../../lib/heroReceipts";

/** Display labels for the centrifuge-sign enum. Raw enum values never render (a contract test checks coverage). */
export const CENTRIFUGE_SIGN_LABEL: Record<CentrifugeSign, string> = {
  lunar_limit_below_cf_extrapolation: "Lunar-g O2 limit (centrifuge) below the compensation-factor extrapolation",
  lunar_limit_above_1g_data: "Lunar-g O2 limit (centrifuge) above the 1 g data",
  not_tested: "No centrifuge test for this material",
  unknown: "Unknown: not stated in an opened source",
};

/** One glyph per sign, always shown next to the words (never colour or glyph alone). */
const SIGN_GLYPH: Record<CentrifugeSign, string> = {
  lunar_limit_below_cf_extrapolation: "▼",
  lunar_limit_above_1g_data: "▲",
  not_tested: "–",
  unknown: "?",
};

type OnSelect = (title: string, receipts: Receipt[]) => void;

const linkBtn = "num underline decoration-dotted underline-offset-2 hover:text-[var(--color-accent)]";

/**
 * Panel C: ICES-2025-392 Table 2 compensation factors + NASA's published centrifuge signs (sign depends on material).
 * Every number and every sign opens a receipt (locator, verbatim quote, transform). The coincidence disclaimer is
 * always visible. Rod results are never carried to fabrics; nothing here is a material ruling.
 */
export function CentrifugeOverlay({ file, onSelect }: { file: CompensationFile; onSelect?: OnSelect }) {
  const cell = (row: CompensationFactorRow, field: string, v: SourcedValue, testId?: string) => {
    const text = v.value === null || v.value === undefined ? "—" : String(v.value);
    if (!onSelect) return <span data-testid={testId} className="num">{text}</span>;
    return <button type="button" data-testid={testId} className={linkBtn}
      onClick={() => onSelect(`${row.material} · ${field}`, [sourcedReceipt(`ices2025_392:${row.material}`, field, v)])}>{text}</button>;
  };
  const citation = file.rows[0]?.citation;
  return (
    <Panel testId="panel-compensation" title="C · Compensation factors and centrifuge signs" meta={file.meta}
      empty={file.rows.length === 0} emptyText="No compensation-factor rows yet."
      footer={<p data-testid="coincidence-disclaimer" className="mt-2 border-l-2 border-[var(--color-warn)] pl-2 text-xs">{file.disclaimer}</p>}>
      <p className="pb-1 text-[10px] text-[var(--color-mute)]">ICES-2025-392 Table 2, materials as printed; signs from the paper's centrifuge results. Select any value for its source.<span className="sm:hidden"> The table scrolls sideways.</span></p>
      <div className="w-full max-w-full overflow-x-auto [contain:inline-size]" tabIndex={0} aria-label="Compensation-factor table (scrolls sideways on narrow screens)">
        <table data-testid="compensation-table" className="w-full min-w-[480px] border-collapse text-left text-xs">
          <thead className="text-[10px] uppercase text-[var(--color-mute)]">
            <tr className="border-b border-[var(--color-line)]">
              <th scope="col" className="py-1 pr-2 font-normal">Material</th>
              <th scope="col" className="py-1 pr-2 text-right font-normal">ΔO2 at 35 cm/s<br />[O2 pts]</th>
              <th scope="col" className="py-1 pr-2 text-right font-normal">slope_95<br />[s/cm]</th>
              <th scope="col" className="py-1 pr-2 font-normal">Centrifuge sign</th>
              <th scope="col" className="py-1 text-right font-normal">Test pressure<br />[psia]</th>
            </tr>
          </thead>
          <tbody>
            {file.rows.map((r) => {
              const label = CENTRIFUGE_SIGN_LABEL[r.centrifuge_sign];
              return (
                <tr key={r.material} data-testid="compensation-row" className="border-b border-[var(--color-line)] align-top">
                  <th scope="row" className="py-1 pr-2 font-normal">
                    {onSelect ? <button type="button" className="text-left underline decoration-dotted underline-offset-2"
                      onClick={() => onSelect(r.material, rowReceipts(r, CENTRIFUGE_SIGN_LABEL))}>{r.material}</button> : r.material}
                    <span className="block text-[10px] text-[var(--color-mute)]">{r.sample_spec}</span>
                  </th>
                  <td className="py-1 pr-2 text-right">{cell(r, "compensation_factor_pts (at 35 cm/s)", r.compensation_factor_pts)}</td>
                  <td className="py-1 pr-2 text-right">{cell(r, "slope_95", r.slope_95)}</td>
                  <td className="min-w-[9rem] py-1 pr-2" data-testid="sign-cell">
                    {onSelect ? (
                      <button type="button" className="text-left underline decoration-dotted underline-offset-2"
                        onClick={() => onSelect(`${r.material} · centrifuge sign`, [signReceipt(r, label)])}>
                        <span aria-hidden="true" className="mr-1 num">{SIGN_GLYPH[r.centrifuge_sign]}</span>{label}</button>
                    ) : <><span aria-hidden="true" className="mr-1 num">{SIGN_GLYPH[r.centrifuge_sign]}</span>{label}</>}
                  </td>
                  <td className="py-1 text-right">{cell(r, "pressure_psia", r.pressure_psia)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <p className="mt-1 text-[10px] text-[var(--color-mute)]">
        ▼ {CENTRIFUGE_SIGN_LABEL.lunar_limit_below_cf_extrapolation} · ▲ {CENTRIFUGE_SIGN_LABEL.lunar_limit_above_1g_data} · ? {CENTRIFUGE_SIGN_LABEL.unknown}.
        The factor is printed at the paper's assumed U_b = {file.rows[0] ? cell(file.rows[0], "assumed_u_b_cm_s", file.rows[0].assumed_u_b_cm_s) : "—"} cm/s.
      </p>
      {citation && <p className="mt-1 text-[10px] text-[var(--color-mute)]">{citation}</p>}
    </Panel>
  );
}
