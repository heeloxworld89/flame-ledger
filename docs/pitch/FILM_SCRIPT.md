# Film script (film A, "The gap, and it says so")

Master: `video/flame-ledger-30s.mp4`, 28.13 s (ffprobe 28.133), 1920×1080, 30 fps. Subtitles: `video/flame-ledger-30s.srt`. Stills: `video/stills/`.
Voice: ElevenLabs George (premade), eleven_multilingual_v2, speed 1.05 (AI-generated narration, disclosed in the mp4 metadata and the SI line).
The film is the live site playing itself (`?tour=demo`) through its real controls; source of truth: `scripts/narration/lines.mjs` (words),
`app/src/tour/script.ts` (picture), `app/public/tour/tour.json` (timings). Rokib picked script A; the audience panel passed the render
(judge Presentation 4; wow = the 22% vs 34% bars, named by three of four viewers).

| Start | Line | Voice (= subtitle) | Picture |
|---|---|---|---|
| 0.15 s | L1 | Moon-base air: likely thinner, but more of it oxygen. | Title card: Flame Ledger, Rokib Al Dhin Raadh · Team OXIEDO |
| 3.37 s | L2 | That makes materials much more flammable. | Brief, challenge sentence in focus; caption "More oxygen share, more flammable" |
| 6.18 s | L3 | Flame Ledger ranks NASA's fire studies against that air. | Name card + tagline; caption "Summarize, rank, interpret: for habitat engineers"; ISS cabin chip clicked |
| 9.79 s | L4 | Pick Moon-base air. Ranked first? A far smaller oxygen share. | Lunar habitat chip clicked: list reorders (600 ms minimum-jerk), top row flashes, camera pushes in; then bars "BASS-II (ISS), ranked first" 22% vs "Moon-base air" 34%, "the gap", caption "Ranked first: 22% vs 34%, by volume", note "pressures differ", 1.5 s silence |
| 15.38 s | L5 | Ask its AI: every sentence cites its source. | Interpreter: lunar question, cited answer (cached, quotes checked), citation [1] opens its receipt |
| 18.45 s | L6 | Moon-base oxygen, Moon gravity? Not in its sources, it says. | The refusal line in focus: "34% O2 and 8.2 psia in lunar gravity: Not in the PSI dataset or indexed NASA reports." |
| 22.85 s | L7 | Until tests fill that gap, see where evidence ends. | Back to the Brief; end card at the line end (name, tagline, URL, Team OXIEDO, not-affiliated line), held to the end |

Words: 61 spoken, no digits in the voice; caption and bar numbers only 22% and 34% (by volume; the refusal shot also shows the app's own "8.2 psia"). Banned and kept words are enforced by `scripts/narration/narration.test.mjs`.
