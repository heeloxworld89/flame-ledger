/// <reference types="vitest/config" />
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// Static SPA. Data comes from public/data/*.json (written by `python3 -m pipeline.run`).
// /api/* is served by the Vercel function in ../api (use `vercel dev` to run both locally).
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: { fs: { allow: [".."] } },
  // The only large chunk is Plotly (basic bundle, ~385 KB gz), lazy-loaded on the hero. Expected.
  build: { chunkSizeWarningLimit: 1300 },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    include: ["src/**/*.test.{ts,tsx}"],
  },
});
