// FLIP reorder for short ranked lists: when the order changes, each row slides from its old place to its new one
// (600 ms, minimum-jerk), new rows fade in, and the new top row gets a brief highlight. Off under reduced motion.
// Animation ids start with "fl-" so the film director can drive them from its own clock during frame capture.
import { useLayoutEffect, useRef, type RefObject } from "react";

export const FLIP_MS = 600;

/** Minimum-jerk position profile s(t) = 10t³ − 15t⁴ + 6t⁵ (0 → 1, zero velocity and acceleration at both ends). */
export const minJerk = (t: number) => t * t * t * (10 - 15 * t + 6 * t * t);

/** Keyframes for a vertical slide from `dy` px to 0 along the minimum-jerk profile. */
export function slideFrames(dy: number, steps = 16): Keyframe[] {
  return Array.from({ length: steps + 1 }, (_, i) => {
    const t = i / steps;
    return { offset: t, transform: `translateY(${(dy * (1 - minJerk(t))).toFixed(2)}px)` };
  });
}

/** Animate the children of `ref` (each with data-flip-key) whenever `orderKey` changes. */
export function useFlipList(ref: RefObject<HTMLElement | null>, orderKey: string) {
  const prev = useRef<Map<string, number> | null>(null);
  const prevTop = useRef<string | null>(null);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    const items = [...el.children].filter((c): c is HTMLElement => c instanceof HTMLElement && !!c.dataset.flipKey);
    const next = new Map(items.map((it) => [it.dataset.flipKey!, it.offsetTop]));
    const reduce = typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
    const canAnimate = !reduce && typeof items[0]?.animate === "function";
    if (prev.current && canAnimate) {
      for (const it of items) {
        const before = prev.current.get(it.dataset.flipKey!);
        if (before == null) {
          it.animate([{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: FLIP_MS, easing: "ease-out", id: "fl-in" });
        } else if (Math.abs(before - it.offsetTop) > 0.5) {
          it.animate(slideFrames(before - it.offsetTop), { duration: FLIP_MS, easing: "linear", id: "fl-slide" });
        }
      }
      const top = items[0];
      if (top && top.dataset.flipKey !== prevTop.current) {
        top.animate([
          { boxShadow: "0 0 0 0 rgba(245,165,36,0)", backgroundColor: "rgba(245,165,36,0)" },
          { boxShadow: "0 0 0 2px rgba(245,165,36,.95)", backgroundColor: "rgba(245,165,36,.16)", offset: 0.35 },
          { boxShadow: "0 0 0 0 rgba(245,165,36,0)", backgroundColor: "rgba(245,165,36,0)" },
        ], { duration: 1600, delay: FLIP_MS - 150, easing: "ease-in-out", id: "fl-top" });
      }
    }
    prev.current = next;
    prevTop.current = items[0]?.dataset.flipKey ?? null;
  }, [ref, orderKey]);
}
