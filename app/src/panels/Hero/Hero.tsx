import type { CompensationFile, Receipt, SensitivityFile, UCurveFile } from "../../types/generated";
import { LeftUCurve } from "./LeftUCurve";
import { RightSensitivity } from "./RightSensitivity";
import { CentrifugeOverlay } from "./CentrifugeOverlay";

/** The hero: three panels side by side, never merged (DECISION.md). */
export function Hero({ ucurve, sensitivity, compensation, onSelect, onReceipts }: {
  ucurve: UCurveFile; sensitivity: SensitivityFile; compensation: CompensationFile; onSelect?: (pointId: string) => void;
  /** Panels B and C hand over ready-made receipts (title + items). */
  onReceipts?: (title: string, receipts: Receipt[]) => void;
}) {
  return (
    <div data-testid="hero" className="grid gap-3 xl:grid-cols-2">
      <div className="xl:col-span-2"><LeftUCurve file={ucurve} onSelect={onSelect} /></div>
      <div className="min-w-0"><RightSensitivity file={sensitivity} onSelect={onReceipts} /></div>
      <div className="min-w-0"><CentrifugeOverlay file={compensation} onSelect={onReceipts} /></div>
    </div>
  );
}
