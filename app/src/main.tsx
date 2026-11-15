import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
// Self-hosted IBM Plex (no Google Fonts): sans for UI text, mono for numbers. Weights 400/500/600 only.
import "@fontsource/ibm-plex-sans/400.css";
import "@fontsource/ibm-plex-sans/500.css";
import "@fontsource/ibm-plex-sans/600.css";
import "@fontsource/ibm-plex-mono/400.css";
import "@fontsource/ibm-plex-mono/500.css";
import "@fontsource/ibm-plex-mono/600.css";
import "./index.css";
import App from "./App";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);

// Presentation film (?tour=demo): loaded only when asked for, so the normal site never ships it on first paint.
if (new URLSearchParams(location.search).has("tour")) void import("./tour/director").then((m) => m.boot());
