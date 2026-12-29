# E4-lite: case study, two generators judged by the same measures (paper plan v2, claim 4)

**Status:** plan written and committed before any E4 computation (training data preparation included).
Results go below "Results"; deviations in `DEVIATIONS.md`.

**Data role: development only, exploratory.** Calibration: Tail 687 archive 1, 687-CAL (152 flights, the
round-2 calibration set). Test: Tail 652 (110 flights). Bar: Tail 687 (all 381 eligible flights). Tail 687
archive 2 is not used.

## Question

What do the battery, a classifier and TSTR say about two different generators of engine-channel data, each
driven by the recorded inputs of real Tail 652 flights and judged against real Tail 652 flights, with the
difference between two real aircraft as the bar?

## Generators (both frozen before any E4 evaluation; no change after seeing results)

1. **G1, grey-box (round 2, frozen):** variant S, arm R2b, fleet-prior units (`S_R2b_prior`), the round-2
   decision arm. Its synthetic Tail 652 flights already exist
   (`research_sources/settling_round2_synthetic/652/S_R2b_prior/`). Used as is.
2. **G2, learned free-run model (GRU):** one recurrent network shared by the four engines.
   - Inputs per engine and step (4 Hz): lever angle of that engine, altitude, Mach and total air temperature,
     each standardised with training means and SDs.
   - Outputs: N1, N2, EGT and fuel flow of that engine, standardised; mapped back and rounded to the recorder
     step (N1 and N2 0.03125 %, EGT 0.5 °C, FF 8 units). No other texture is added.
   - Architecture: one GRU layer, 64 hidden units, linear read-out.
   - Training: simulation (free-run) error. Windows of 1,440 steps (6 min); the first 240 steps (1 min) are
     burn-in from a zero state and carry no loss; mean squared error on the standardised outputs. Adam
     (learning rate 1e-3, β 0.9 / 0.999), batch 32 windows, at most 4,000 steps, gradient-norm clip 1.0.
   - Data: 687-CAL, split by flight into 122 training and 30 validation flights (fixed seed). The weights with
     the lowest validation loss (checked every 100 steps) are kept. One training run, seed 20261122.
   - Generation: free-run over each whole Tail 652 flight from a zero state at the first sample.
   - Rationale: the same four inputs and the same calibration flights as G1, so the two differ only in model
     class.

## Evaluation (20 draws, 40 flights per set)

Per draw: a **candidate set** of 40 Tail 652 flights drawn at random; a **real reference set** of 40 other Tail 652
flights (disjoint); a **bar set** of 40 Tail 687 flights. Candidates:

- **real 652** (the real versions of the candidate flights): the level-0 check; it should not be flagged;
- **G1** and **G2** (generated versions of the same candidate flights);
- **bar** (Tail 687 against the same reference).

Measures and flag rules are those of E3 (`analysis/paper_e3/README.md`): battery parts (FAIL if the 5th
percentile over draws of D(cand, ref) − D(bar, ref) is above 0; PASS if the 95th percentile is below 0); classifier
AUC (L0/GB and L2/LR) referenced to the bar and unreferenced (above 0.65); TSTR R² referenced to the bar.
Statistics and features use the E2 builder (airborne rule v2), so G1 is re-scored under the new rule and the
cross-validated estimator, not the round-2 rule.

Also reported: the ratio D(cand, ref) / D(bar, ref) per battery part (median over draws), as the size of each
failure or margin.

## Readings (stated before running)

1. **Level-0 check:** real 652 should be flagged by no measure; if it is, the evaluation is faulty and E4 stops.
2. **Re-scoring of the round-2 result:** report whether G1 still fails every part it failed in round 2 under the
   new estimator and airborne rule.
3. **Discrimination between generators:** the measures "distinguish the generators" if, for at least one battery
   part, one generator is FAIL and the other PASS or INCONCLUSIVE. If both fail every part, that is reported as
   the result; no generator is tuned afterwards.
4. **Measure agreement:** report, per generator, whether the classifier and TSTR verdicts agree with the battery.

## Smoke first

Training: 50 steps on 4 flights; loss decreases and generation on one Tail 652 flight gives finite values in
plausible ranges. Evaluation: one draw.

## Results

Run 2026-11-22 (plan d98a50a). G1 statistics rebuilt from the round-2 synthetic files under the v2 airborne
rule (110 flights, 114 s). G2: trained on 122 687-CAL flights (30 for validation), 4,000 steps in 9.8 min; best
validation loss 0.0113 at step 3,900 (from 0.047 at step 100), still falling slowly, so not fully converged; one
run as planned. Weights: `results/gru_weights.npz`. Free-run on two Tail 652 flights: RMS error N1 0.9–1.4 %,
N2 0.8–1.1 %, EGT 16–21 °C, FF 38–66 units. Evaluation: 20 draws in 33 s. Files: `results/e4_measures.csv`,
`e4_summary.json`, `e4_tables.md`; `figures/e4_generators.png`.

**Verdict per battery part (median ratio of D(candidate, real 652) to D(Tail 687, real 652))**

| Candidate | B1 fast | B1 slow | B2 | B3 (i) | B3 (ii) | B4 | B5 (i) | B5 (ii) | AUC L0/GB | AUC L2/LR | TSTR R² median |
|---|---|---|---|---|---|---|---|---|---|---|---|
| real Tail 652 (level 0) | P | I | P | P | I | P | P | I | 0.49 | 0.48 | 0.885 |
| G1 grey-box | F (25) | I | F (1.6) | F (47) | F | F (13) | F (2.0) | F | 1.000 | 1.000 | 0.827 |
| G2 learned GRU | F (59) | I | F (26) | F (26) | F | F (53) | **P (0.16)** | I | 1.000 | 1.000 | 0.816 |
| bar (Tail 687) | — | — | — | — | — | — | — | — | 0.999 | 0.979 | 0.754 |

(B3 (ii) and B5 (ii) ratios are not meaningful because the bar value is near zero or negative.)

**Readings.**
1. Real Tail 652 is flagged by no measure: the evaluation is not faulty.
2. Re-scored under the new estimator and airborne rule, G1 still fails every part that resolves anything
   (7 of 8; B1 slow is inconclusive for every candidate). The size of the B2 (lead–lag) failure shrinks to 1.6 times
   the between-aircraft value; B3 (i) (47×) and B1 fast (25×) are now the largest.
3. **The battery distinguishes the generators**, on B5 (i) (G1 FAIL, G2 PASS) and B5 (ii) (G1 FAIL, G2
   INCONCLUSIVE). The failure profiles differ: the learned model gets the corrected-parameter laws right but its
   coupling and lead–lag are worse than the grey-box (B1 fast 59× vs 25×, B2 26× vs 1.6×, B4 53× vs 13×); the
   grey-box is closer on lead–lag and worse on dynamic response (B3 (i) 47× vs 26×).
4. **Measure agreement.** Both generators: battery flags; unreferenced classifier flags (AUC 1.000 for both, so
   it cannot tell them apart); referenced classifier and referenced TSTR flag neither, because another real
   aircraft scores AUC 0.999 and the lowest TSTR (0.754). TSTR's mean is unstable: one draw gives R² −57 for real
   data (mean −2.06), a consequence of EGT level differences between the 2003 and 2010 flights mixed in the sets.

**What this shows.** Of the three measures, only the battery separates the two generators, and it says where each
fails. Neither generator is close: their failures are 1.6 to 59 times the difference between two real aircraft.
Caveats: one learned model with fixed hyper-parameters and incomplete convergence; G1 calibrated and G2 trained
on the same 687-CAL flights; one aircraft pair; the battery has no level statistic (E3), so neither generator was
checked for level bias.
