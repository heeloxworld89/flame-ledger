# Gold-30 adjudication (E2)

The 30-run reference labels were drafted by AI from source text, blind to parser output, and reviewed by the author.

**Status: accepted by Rokib (via review), Sun 15 Nov 2026.** The locked file is `data/gold/gold30_blind_v1.csv` (sha256 `df9b979f…`).

**Rules** (from CHECKPOINTS H10):
- A change counts toward accuracy only with a quote found verbatim in that run's evidence; `pipeline.gold.score` checks this.
- `source_ambiguous` counts as correct only when the pipeline abstained.
- Gold is never edited. **Gold changes: 0.**

Scored fields: outcome, extinction_o2_pct, o2_start_pct and fan_setting_raw, the 4 fields pre-registered in `data/gold/SAMPLING_LOG.md` before any label existed. CHECKPOINTS' "fields 1–10" predates the sheet, which carries only these 4.

| Pipeline | k/n | micro | Wilson 95% |
|---|---|---|---|
| Rules only (blind) | 88/110 | 0.800 | 0.716–0.864 |
| Rules + AI (blind, shipped) | 99/110 | 0.900 | 0.830–0.943 |
| Rules + AI, adjudicated (gate number) | 100/110 | 0.909 | 0.841–0.950 |

| Run | Field | Gold | Pipeline | Call | Reason | Quote (source) |
|---|---|---|---|---|---|---|
| B16 | fan_setting_raw | 0.4 pot | 0.4 | comparison_rule | Same reading. SAMPLING_LOG pre-registers fan comparison as numeric-equal ('pot 6.0' = 6.0); the scorer's number parser only handled the 'pot' prefix, not the suffix. Gold unchanged. | “flame quenched after prolonged burn at 0.4 pot” (tm:A.1 row B16 Test observations) |
| M1 | outcome | no_limit_reached | extinction | pipeline_wrong | Operator ended the test by stopping the flow; no natural limit. | “put flame out by turning off flow” (tm:A.4 row M1 Test observations) |
| M1 | extinction_o2_pct | N/A | 21.9 | pipeline_wrong | Follows from the outcome. | “put flame out by turning off flow” (tm:A.4 row M1 Test observations) |
| M3 | fan_setting_raw | 5.4 | None | pipeline_wrong | Last fan reading 5.4 pairs with the last air value 18 at extinction; the rules abstained. | “Extinguished at 18 cm/s” (tm:A.4 row M3 Test observations) |
| O10 | fan_setting_raw | 122 | 81 | source_ambiguous | Two blowoff events: leading edge at fan 81, full blowoff at maximum flow (122). The pipeline asserted a value, so it counts wrong (CHECKPOINTS integrity rule). | “Leading edge (LE) blew out at fan 81, 25 s for rest of flame to blowoff at maximum flow” (tm:A.5 row O10 Test observations) |
| O12 | outcome | ignition_failure | extinction | pipeline_wrong | No sustained flame at any flow. | “No sustained flame at any flow” (tm:A.5 row O12 Test observations) |
| O12 | extinction_o2_pct | N/A | 13.5 | pipeline_wrong | Follows from the outcome. | “no ign at any flow” (psi25_csv row O12 Air display) |
| O13b | outcome | extinction | None | pipeline_wrong | The flame stayed lit at pot 0.9, then went out; the rules and the AI both abstained. Counted wrong (conservative). | “Only stayed lit at 0.9 for less than a minute” (tm:A.5 row O13b Test observations) |
| O13b | extinction_o2_pct | 14.4 | None | pipeline_wrong | Follows from the outcome. | “Only stayed lit at 0.9 for less than a minute” (tm:A.5 row O13b Test observations) |
| O22 | fan_setting_raw | 87 | 5 | source_ambiguous | Blowoff onset at pot 5 vs flame out at fan 87 (different display scales). The pipeline asserted a value, so it counts wrong. | “blowoff pot 5   out at fan 87” (psi25_csv row O22 Fan display) |
| T13 | fan_setting_raw | 1 | None | pipeline_wrong | PSI fan cell blank; the guide falls back to the air cell (5 then 1); the rules abstained. | “flame extinguished quickly after flow change” (tm:A.6 row T13 Test observations) |

Only B16 flips. It is the same reading ("0.4 pot" vs 0.4) under the pre-registered numeric-equal fan rule; the scorer's parser missed the suffix form. Both ambiguous rows (O10, O22) stay wrong, because the pipeline asserted a value.

Found during review: on O12 and M1 the AI's verified outcome (ignition failure / operator-ended) contradicted the rules' "extinction", but only the fan field was requested, so the conflict was not flagged. That is fixed after the gate, and the fix does not change the gate number above.

## Effect of merging the AI fills into the shipped records (Sun 00:20)

The scored pipeline (rules + verified AI) is now the shipped pipeline: `records.json` carries the AI-filled values, each with
its verbatim quote and rule `ai_verified_quote`. AI values fill only fields the rules left unknown. Where the AI disagrees
with a known rules outcome, the rules value stays and an `OUTCOME_CONFLICT` anomaly is raised (M1, O12: needs review,
blocks the hero). Panel A gains O17 (blowoff, leading edge, 14.3% O2) and O18 (quench, 14.5% O2). The lowest rebuilt
limit is unchanged: O4, 13.6% O2.
