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

(not yet run)
