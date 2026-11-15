import type { Meta } from "../types/generated";

/** Shown on every panel whose data file has meta.placeholder = true (GUARDRAILS #4/#9). */
export function PlaceholderBanner({ meta }: { meta: Meta }) {
  if (!meta.placeholder) return null;
  return (
    <div role="status" data-testid="placeholder-banner"
      className="mb-2 rounded border border-[var(--color-warn)]/50 bg-[var(--color-warn)]/10 px-2 py-1 text-xs text-[var(--color-warn)]">
      PLACEHOLDER: no data yet. {meta.placeholder_reason}
    </div>
  );
}
