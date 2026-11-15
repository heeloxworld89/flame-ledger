# Winner patterns: 30-second demos and project pages of Space Apps global winners

Researched 2026-11-15. Sources: NASA's 2025 winners announcement (nasa.gov, "NASA Announces 2025 International Space Apps Challenge Global Winners"), each team's spaceappschallenge.org Project tab (the server-rendered page data), and the demo files those tabs link to.

**How the demos were "watched".** No transcripts could be fetched: YouTube's caption and transcript endpoints returned empty or HTTP 400, and there is no speech-to-text tool on this machine. What I did instead:
- **YouTube:** read the 1-frame-per-second storyboard images (actual frames from the video) plus the title and description.
- **Google Drive video:** downloaded it and pulled 1 frame per second with ffmpeg.
- **Slides:** rendered every page.

So **every visual beat below was seen. Audio was not heard** unless captions are burned into the frames (PureFlow only). Times are ±1 s.

**Not opened:**
- The 2024 and 2023 winners' project data. The 2024 pages load it client-side, and a direct query to the site's API was blocked, so I stopped there.
- The SpaceGenes+ demo (its Drive link returns 404).
- The HerCode Space demo (YouTube says "LOGIN_REQUIRED").

All six projects below are 2025 global winners.

---

## 1. Resonant Exoplanets ("Resonant Worlds Explorer"), 2025, Best Use of Data
- **Page:** https://www.spaceappschallenge.org/2025/find-a-team/resonant-exoplanets/?tab=project
- **Demo:** https://www.youtube.com/watch?v=5fBB5YJpfwU (30 s). The video description reads "Global 1st Place (Best Use of Data)", added after the award.
- **Live:** https://resonant-planet.vercel.app (returns HTTP 200 today).
- **First 3 s:** one team member talking to camera in a home room (audio not heard). At 2 s it cuts to a Milky Way still.
- **Beats:**
  - 0–2 s: face to camera.
  - 2–9 s: Milky Way stock image.
  - 9–24 s: a scroll through a multi-page, paper-style PDF (dense two-column text and tables).
  - 25 s: landing page, "Discover exoplanets and biosignatures with exact computation".
  - 26–29 s: the live "Transit Detection" UI with a run in progress.
  - 30 s: back to the face, with the GitHub and Vercel URLs overlaid.
- **Words per second:** no transcript, so unknown.
- **Product shown:** live UI, but only for about 5 s. Half the video is the paper.
- **Last line:** audio not heard. The last frame shows the two URLs.
- **What made it work (my judgement):**
  - The paper scroll signals depth in seconds: "we wrote it up properly".
  - The page summary names a hard technical claim (exact arithmetic instead of floating point) and a concrete science target ("O₂ + CH₄ coexistence").

## 2. PureFlow ("Habitat Designer"), 2025, Best Mission Concept
- **Page:** https://www.spaceappschallenge.org/2025/find-a-team/pureflow2/?tab=project
- **Demo:** https://youtu.be/hHUpo7bTVuc (29 s).
- **First 3 s:** browser on a landing page reading "Design Your Space Habitat" with a "Start Designing" button. The burned-in caption starts "Hi, we're PureFlow. To solve the…"
- **Beats:**
  - 0–2 s: landing page, team name.
  - 3–5 s: "NASA Mission Designer" form (crew size, duration, Moon or Mars).
  - 6–16 s: drag-and-drop 3D modules on Mars terrain ("Drag and drop modules and our system gives you instant feedback").
  - 17–21 s: a "Mission Technical Analysis" modal with solar-threat and risk panels ("using concepts from NASA's donkey data to assess risks"; the captions turned DONKI into "donkey").
  - 22–29 s: a cinematic render of a lunar base, ending on "our next giant leap."
- **Words per second:** about 68 caption words in 29 s, so about 2.3 words per second. This is a floor, because sampling at 1 frame per second can miss caption words.
- **Product shown:** about 20 of 29 s are the live UI, a screen recording of real interactions. Then a rendered beauty shot.
- **Last line (caption):** "…helping us plan and inspire our next giant leap."
- **What made it work (my judgement):**
  - The script is one sentence per beat, and each sentence matches what is on screen at that moment.
  - The page headline "Would Your Habitat Survive a Solar Storm... Today?" turns a layout tool into a survival test.

## 3. Queñaris (team Watana Project / QUEÑARIS), 2025, Local Impact
- **Page:** https://www.spaceappschallenge.org/2025/find-a-team/watana-project/?tab=project
- **Demo:** https://youtu.be/QvbLhHqKULc (30 s).
- **Live:** https://quenaris.vercel.app
- **First 3 s:** a title card with:
  - the Space Apps logo and challenge name;
  - the product name and one line, "Platform for the smart reforestation of queñua forests";
  - a laptop mockup playing the live site;
  - the URL.
- **Beats:**
  - 0–4 s: title.
  - 5–11 s: Problem: "In Arequipa, losing queñua trees causes springs to drop from 14 liters per second to zero in just a few days", over four photos.
  - 12–20 s: Solution and technology (microorganisms, NASA satellite data, drones, AI), each shown as a screen inside the laptop.
  - 21–27 s: "We already have 5,000 seedlings ready and local support…"
  - 28–31 s: team photos plus "Bringing back the tree of the Andes".
- **Words per second:** no transcript, so unknown. There are about 15 to 25 on-screen words per slide.
- **Product shown:** slides with screen captures inside a laptop mockup, and the URL on every slide.
- **Last frame:** the team plus "Bringing back the tree of the Andes".
- **What made it work (my judgement):**
  - One brutal, specific number makes the stakes concrete (14 L/s to zero).
  - The "already have 5,000 seedlings" beat proves the project goes beyond software into real-world action.

## 4. Astro Sweepers, 2025, Galactic Impact
- **Page:** https://www.spaceappschallenge.org/2025/find-a-team/astro-sweepers-we-catch-what-space-leaves-behind/?tab=project
- **Demo:** https://drive.google.com/file/d/1L3cIR8WZdzdp7eUY3leIToGTbnMiBT4N/view (a 30.5 s MP4 with an audio track I did not transcribe).
- **First 3 s:**
  - 0 s: title slide "Astro Sweepers: Orbital Debris Intelligence Platform".
  - 1 s: team slide with cartoon avatars and roles.
  - 2 s: "The LEO Crisis" with three big numbers (21,800 / 4x / 95).
- **Beats:**
  - 0–7 s: about one slide per second (crisis, solution, a results chart, a forecast, business model, vision).
  - 8–20 s: scroll through their live site. Hero: "Space Needs A Credit Score." Then features, pricing, a cost chart, team, contact.
  - 21–30 s: a "Strong Financial Performance" slide held for about 9 s.
- **Words per second:** no transcript, so unknown.
- **Product shown:** slides plus a marketing-site scroll. The scoring tool itself is barely shown.
- **Last frame:** the financial-performance slide.
- **What made it work (my judgement):**
  - "Space Needs A Credit Score." is a five-word analogy anyone gets.
  - The page names the real NASA workflow it automates (DAS, ODAR/EOMP).
  - Counterpoint: the 1 s cuts are too fast to read.

## 5. Twisters ("SkySense"), 2025, Best Use of Technology
- **Page:** https://www.spaceappschallenge.org/2025/find-a-team/twisters/?tab=project
- **Demo:** https://drive.google.com/file/d/1LDaKDOHBKm3PxC03xcEJGfdybsVEwOTf/view, a 6-page PDF titled "Twisters_Global Stage.pdf". It is not a video, and it may be a later version than the one first judged.
- **Live:** https://skysense.surf/
- **Opening (page 1):** the challenge's own question in giant type, "WILL IT RAIN ON MY PARADE?", with the team names and a logo.
- **Pages:**
  1. Title.
  2. Problem, told as a chat-bubble user story ("I found an app that totally saved my outdoor event!").
  3. "Meet SkySense", with four features.
  4. "How does SkySense work? It's better if we show you", with a real UI screenshot (risk gauges).
  5. What makes it different (Google, Gemini and NASA APIs; an assistant).
  6. "Adventures start here. Outsmart weather. Explore with SkySense", plus a QR code.
- **Words per second:** not applicable (slides).
- **Product shown:** one real UI screenshot.
- **Last line:** "Explore with SkySense", with a QR code.
- **What made it work (my judgement):**
  - It opens on the user's question, not the tech.
  - The problem is told as a tiny human story before any feature.

## 6. SpaceGenes+, 2025, Best Use of Science (the closest analog: a solo, science-dashboard entry)
- **Page:** https://www.spaceappschallenge.org/2025/find-a-team/spacegenes/?tab=project
- **Demo:** Drive link, **not opened** (404).
- **Live:** https://spacegenes-plus.framer.website/ (sections: About, Our Users, How It Works, Example Use Cases, Conclusion; a CTA, "Explore Dashboard").
- **Title:** "SpaceGenes+: A Synergy Dashboard for Molecular Space Health".
- **Summary (150 words):**
  - It names the exact dataset ("OSD-288", murine spleen), three named genes (TP53, ATM, GADD45A) and one effect (non-additive radiation × microgravity).
  - It names the users: researchers, drug developers and mission planners.
  - It names the gap: "most space omics tools treat stressors in isolation".
- **What made it work (my judgement):** a very narrow scope (one dataset, one interaction effect), stated with scientific precision. Narrow and true won the science award.

---

## Patterns (transferable)

1. **Exactly 30 s, never over.** Every video I could measure ran 29 to 30.5 s. Judges get a fixed slot, and winners fill it. (Resonant, PureFlow, Queñaris, Astro Sweepers)
2. **Name plus one-line "what it is" by about 3 s,** on screen, not only spoken: "Design Your Space Habitat" plus "Hi, we're PureFlow"; "Platform for the smart reforestation of queñua forests". (PureFlow, Queñaris, Astro Sweepers; Resonant opens on a face instead)
3. **One concrete stakes number, early.** "14 liters per second to zero"; "21,800 / 4x / 95". One number lands; a slide of them doesn't. (Queñaris, Astro Sweepers)
4. **Show the real product doing a real thing.** PureFlow spends about 2/3 of its runtime in live UI with real interactions. Resonant ends on a run in progress. Mockup-only demos (Astro Sweepers' site scroll) show the least product. (PureFlow, Resonant, Twisters p.4, "It's better if we show you")
5. **One sentence per beat, locked to the picture, captioned.** PureFlow's burned-in captions change with each action at about 2.3 words per second, so the video works muted. Proofread the captions: DONKI became "donkey". (PureFlow)
6. **A five-word hook line or analogy carries the pitch:** "Space Needs A Credit Score."; "Would Your Habitat Survive a Solar Storm... Today?"; "Bringing back the tree of the Andes"; "Outsmart weather." (Astro Sweepers, PureFlow, Queñaris, Twisters)
7. **Open on the human question, then the tool.** "WILL IT RAIN ON MY PARADE?" plus a chat-bubble user story comes before any feature. (Twisters, Queñaris)
8. **Signal rigor in one glance, then move on.** Resonant flashes its whole write-up. SpaceGenes+ names a dataset ID and gene names. Specific nouns read as credibility. (Resonant, SpaceGenes+)
9. **End on where to go:** the URL or QR code is on screen in the final frame or throughout. (Resonant URL overlay, Queñaris URL on every slide, Twisters QR, SpaceGenes+ "Explore Dashboard")
10. **A page summary of about 120 to 180 words follows one formula:** what it is → exact NASA data or tool (OSD-288, DONKI, DAS/SPARK, JWST, NASA POWER) → what it finds or does → who uses it → the gap it closes. All six summaries run 123 to 181 words. (all six)
11. **Narrow and precise beats broad and vague for the science award.** SpaceGenes+ won with one dataset and one interaction effect. (SpaceGenes+)
12. **Counter-pattern, avoid this:** about 1 s per slide (Astro Sweepers 0–7 s) and a 9 s static slide at the end both waste the slot. Hold each beat 3 to 6 s and keep the final frame purposeful. (Astro Sweepers)

The live links still resolved a year later (HTTP 200 on all six): winners deploy somewhere durable (Vercel, Netlify, GitHub Pages, Framer).

## 2026 judging criteria (official wording)

Source: the 2026 Judging & Awards Guide, https://www.spaceappschallenge.org/resources/judging-awards-guide/ (dated Nov 13, 2026). The full verbatim extract is in `docs/pitch/JUDGING_GUIDE_2026.md`.

- **Five criteria, each scored 1–5, with no weights:** Impact, Creativity, Validity, Relevance and Presentation. The guide adds: "remember to pay equal attention to the final criterion: presentation."
- **Presentation:** "clearly conveying the challenge, their proposed solution, and its significance … Judges evaluate the demo and full project to compute this score."
- **Relevance:** "meaningfully integrates NASA data, utilizing it as a core component of the proposed solution rather than a superficial addition."
- **Validity:** "grounded in scientific principles … the usability and user-friendliness of the project influence its practicality and accessibility."
- **Demo:** "a 30-second or less video presentation". The link must be public, with no password, permission or registration.
- **SI:** the in-project indicators (watermarks, descriptive text, metadata) are visible to judges; the answer to the SI form question is not.

**What this means for us**
- Hold the film at 28.5 s or less, with English subtitles burned in.
- The project name and what it does must be on screen by about 3 s.
- Spend about two-thirds of the film on the real product being used.
- Say plainly that the core of the product is NASA data (Relevance).
- Translate every technical term in the same breath (Presentation, "no context").
