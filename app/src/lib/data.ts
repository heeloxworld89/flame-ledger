import { useEffect, useState } from "react";

export type Loadable<T> =
  | { state: "loading" }
  | { state: "error"; error: string }
  | { state: "ready"; data: T };

/** Fetch one static JSON file from /data/. No runtime validation here; vitest validates the files with ajv. */
export function useData<T>(file: string): Loadable<T> {
  const [value, setValue] = useState<Loadable<T>>({ state: "loading" });
  useEffect(() => {
    let alive = true;
    fetch(`${import.meta.env.BASE_URL}data/${file}`)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${file}: HTTP ${r.status}`))))
      .then((data: T) => alive && setValue({ state: "ready", data }))
      .catch((e: unknown) => alive && setValue({ state: "error", error: String(e) }));
    return () => {
      alive = false;
    };
  }, [file]);
  return value;
}
