# 05 · Kill round: Space Apps judge scores

The space-apps-judge agent returned this as its reply (it has read-only tools). The criteria are the verbatim ones in `03_landscape.md` §1.3. The judge scored as if it had already seen MicroFire Atlas, Emberfall, FlameAtlas, z1xO and SPICA.

| Leader | Impact | Creativity | Validity | Relevance | Presentation | Sum |
|---|---|---|---|---|---|---|
| L1: BASS-II log map + compensation-factor bridge + provenance | 4 | 4 | 3 | 4 | 3 | **18** |
| L2: contradiction + coverage ledger | 3 | 3 | 3 | 4 | 4 | 17 |
| L5: FLEX "extinguished ≠ safe" | 3 | 2 | 4 | 4 | 3 | 16 |
| L3: alarm vs harm | 4 | 4 | 2 | 2 | 4 | 16 |
| L4: atmosphere-transfer checker | 3 | 4 | 2 | 2 | 3 | 14 |

## L1 in detail

**Strongest criterion: Creativity.** No rival mentions compensation factors, and turning free-text logs into data is a real AI job.

**Weakest criteria: Presentation and Validity.** A three-facility, two-branch map does not read in 30 seconds.

**How it loses:**
- If the map looks like a scatter plot, it reads as a copy of FlameAtlas, which already ships "a logistic quenching boundary fitted to 47 SIBAL µg tests".
- If the compensation factor (ΔO2 at 35 cm/s, 95% CI) shares an axis with the µg low-flow shift, a Glenn judge will spot the mixed quantities.

**Target award:** Best Use of Science.

### Gate 1 risk

L1 is strong on *interprets* but covers *summarizes / ranks* only through a generic shell. A mission-preset ranking strip must be visible in the first 15 seconds.

### Moving Presentation from 3 to 4

1. **One hero screen.** The 30-second script:
   - 0–4 s: "129 ISS flame logs. Never machine-read."
   - 4–14 s: the dots build the U-curve.
   - 14–24 s: material + atmosphere → the evidence stack, with sources and branch labels.
   - 24–30 s: "Extraction accuracy: N/M hand-checked."
2. **Cut** the 3D flame, the chat demo and the shell tour from the video.
3. **Put the ranking strip above the map.**

### Moving Validity from 3 to 4

- Hand-label about 30 log lines and report the extraction accuracy.
- Bracket each point by start and end O2 (drawdown).
- Check consistency against the 13.6% minimum in NTRS 20160012691.
- Show the compensation factors in a **separate panel**, never on the same axis.

### Overclaims to avoid

- **"First open flammability map."** FlameAtlas contests this. Narrow it to "first test-level parse of the BASS-II logs", and only after checking its repo.
- **"Shows where NASA's approach breaks."** Only 6 materials have compensation factors, the quantities differ, and the LUCI results are in slides only.
- **The name "Goldilocks".** It implies a lunar-g peak, which ICES-2025-392 contradicts for high-pyrolysis-temperature materials.
- **Any solid-fuel statement at 34% O2.** The PSI maximum for solids is 22.2%.

## The other leaders

- **L2.** Strongest is Presentation; weakest is Creativity (Emberfall reports 58 contradictions). Target award: Best Storytelling.
- **L5.** Strongest is Validity; weakest is Creativity (30 of 70 rivals do FLEX). Trap: the "CO" column is probably CO2 [U].
- **L3.** Strongest is Impact (the Saffire VI alarm at 981 s). Weakest are Validity and Relevance: one NTRS anecdote, and PSI is not at the core.
- **L4.** Kill it as a standalone: it reads as certification, and access to the 6016C text is unverified.

## Ranking

**L1 > L2 > L5 > L3 > L4.** The judge's highest-leverage check: parse 20 BASS-II rows. If they don't form coherent (O2, u, outcome) points, L1 is dead and L2 moves up.
