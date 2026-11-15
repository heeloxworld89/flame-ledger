import type { ReactNode } from "react";
import type { Loadable } from "../lib/data";
import type { Meta } from "../types/generated";
import { PlaceholderBanner } from "./PlaceholderBanner";

/** Frame for every panel: title, placeholder banner, empty state, and an always-visible footer (captions,
 * disclaimers: they must show even when the panel has no data). */
export function Panel({ title, meta, empty, emptyText, children, footer, testId }: {
  title: string; meta: Meta; empty: boolean; emptyText: string; children?: ReactNode; footer?: ReactNode; testId: string;
}) {
  return (
    <section data-testid={testId} aria-label={title}
      className="rounded-md border border-[var(--color-line)] bg-[var(--color-panel)] p-3">
      <h2 className="mb-2 text-sm font-semibold tracking-wide text-[var(--color-mute)] uppercase">{title}</h2>
      <PlaceholderBanner meta={meta} />
      {empty ? <p className="text-sm text-[var(--color-mute)]">{emptyText}</p> : children}
      {footer}
    </section>
  );
}

/** Loading / error states for a fetched file. */
export function WithData<T>({ value, children }: { value: Loadable<T>; children: (data: T) => ReactNode }) {
  if (value.state === "loading") return <p className="p-3 text-sm text-[var(--color-mute)]">Loading…</p>;
  if (value.state === "error") return <p role="alert" className="p-3 text-sm text-red-400">Could not load data: {value.error}</p>;
  return <>{children(value.data)}</>;
}
