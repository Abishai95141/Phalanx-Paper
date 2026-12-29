# E3-lite: what does each measure catch? (paper plan v2, claim 3)

**Status:** plan written and committed before any E3 computation. Results go below "Results"; deviations in
`DEVIATIONS.md`.

**Data role: development only, exploratory.** Tail 687 archive 1 (Jul–Sep 2001) and Tail 652 (Jul 2003, and the
E2 period pools), all built by `analysis/paper_e2/src/build.py` (airborne rule v2). Tail 687 archive 2 is not used.

## Question

When a candidate data set differs from real data in a known way and by a known amount, which measure flags it,
and at what size, when every measure is judged against the same kind of reference (the difference between two
real aircraft)?

## Reference and candidates

- **Pool:** Tail 687, Jul–Sep 2001 (304 flights), split once by date order into two interleaved halves
  (odd/even rank): the *reference half* and the *candidate half* (152 each). No flight is in both.
- **Real reference set R:** 40 flights drawn from the reference half.
- **Candidate set C:** 40 flights drawn from the candidate half, then:
  - **level 0:** unchanged (a perfect "simulator" of this aircraft in this period);
  - **defects D1–D6 at four levels each** (below), applied to the recorded channels before any statistic or
    feature is computed;
  - **real candidates:** Tail 687 Apr–May 2001 (same aircraft, earlier period), Tail 652 Jul 2003 (another
    aircraft, same month) and Tail 652 Jan–Mar 2010 (another aircraft, other era and season), drawn from their
    E2 pools.
- **Bar:** the "another aircraft, same month" candidate (Tail 652 Jul 2003 against R) defines the between-aircraft
  reference for every measure.
- 20 draws; each draw takes fresh C and R; the bar candidate is drawn in the same draw against the same R.

## Defects (four levels each; applied per flight to all four engines)

| Code | Defect | Levels | What a correct measure should see |
|---|---|---|---|
| D1 | Independent Gaussian noise on every engine channel, then re-rounding to the recorder step | σ = 0.5, 1, 2, 4 recorder steps | noise and coupling dilution |
| D2 | Fuel flow delayed against the other channels | 0.25, 0.5, 1, 2 s | lead–lag order |
| D3 | Extra first-order lag on EGT (slower thermocouple), then re-rounding | τ = 0.5, 1, 2, 4 s | dynamic response |
| D4 | Fast band (above 0.2 Hz) of fuel flow replaced in part by a phase-randomised copy (same spectrum, coupling broken) | fraction 0.25, 0.5, 0.75, 1 | cross-channel coupling |
| D5 | EGT rise above the flight's engine-off value scaled up, then re-rounding | +1, +2, +4, +8 % | physical law (corrected parameters) |
| D6 | Texture only: N1 and N2 re-quantised on a single lattice (uniform dither of one step before rounding) on a fraction of samples | 0.25, 0.5, 0.75, 1 | recorder texture; behaviour unchanged |

Defects are applied to the 4 Hz channels returned by `r2common.load`. Seeds: `SeedSequence(20261122, spawn_key=(defect, level, flight))`.

## Measures and how each "flags" a candidate

All three measures are judged against the bar candidate in the same draw.

1. **Battery** (B1 fast, B1 slow, B2, B3 (i), B3 (ii), B4, B5 (i), B5 (ii); cross-validated squared distance,
   E0b objects): per part, Δ = D(C, R) − D(bar, R) per draw. **FAIL** if the 5th percentile of Δ over the 20 draws
   is above 0; **PASS** if the 95th percentile is below 0; else **INCONCLUSIVE**. A candidate is flagged by the
   battery if any part FAILs.
2. **Classifier** (gradient boosting on L0 features; logistic regression on L2 features; time-blocked 5-fold;
   flight-level AUC of C against R): **referenced flag** if the 5th percentile over draws of AUC(C, R) − AUC(bar, R)
   is above 0. Also reported: the **unreferenced flag** used in practice, AUC above 0.65 (the upper end of the E2
   random-split nulls).
3. **TSTR** (round-2 B9 task: EGT of engine 1 ten seconds ahead from N1, N2, FF of all engines; ridge regression):
   R² on R of a model trained on C. **Referenced flag** if the 95th percentile over draws of
   R²(train C) − R²(train bar) is below 0, i.e. training on C is worse than training on another real aircraft.

## Outputs

- `results/e3_measures.csv` (candidate, draw, measure values), `results/e3_summary.json`, `results/e3_tables.md`.
- `figures/e3_detection.png`: per defect, each measure against level, with its bar.
- Table: the smallest level at which each measure flags each defect; the flags for level 0 and the real candidates
  (false-fail behaviour).

## Readings (stated before running)

1. **False fail:** level 0 should be flagged by no measure. A flag on level 0 is a pipeline fault, and E3 stops.
2. **Real candidates:** flags on Tail 687 Apr–May and on Tail 652 2010 are reported as the false-fail behaviour of
   each measure against real data from another period or aircraft. They are not pipeline faults.
3. **Claim 3 is supported** if the battery flags at least three of the behavioural defects D2–D5 at a level where
   neither referenced alternative (classifier, TSTR) flags them, and does not flag D6, the texture-only defect.
   It is **refuted** if a referenced alternative flags as many behavioural defects at the same or smaller levels.
   Anything else is reported as mixed.

## Smoke first

One defect level per defect on 3 flights: the perturbed channels differ from the originals only where intended
(checked numerically); then one draw of every measure on level 0 and D2 level 4. Then the full run.

## Results

(not yet run)
