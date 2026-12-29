# E0: estimator pilot on saved battery statistics (paper plan, experiment E0)

**Status:** plan written and committed before any E0 computation. Results are added below the line
"Results" after the run, with deviations in `DEVIATIONS.md`.

**Role of the data: development only.** Every flight used here (Tail 652, 110 flights; Tail 687-TEST, 110
flights; the synthetic arm S_R2b_prior of the 652 flights) was already used in the round-2 holdout and is
known. Nothing here is confirmatory. Tail 687 archive 2 is not used and not read.

Plan: `docs/paper/PAPER_PLAN.md` §5 E0. Audit of the old estimator: `docs/paper/audit_existing_experiments.md`
§2.3.

## Question

Can each battery statistic (B1–B6) be given a distance estimator whose expected value does not depend on the
number of flights, and which is zero in expectation when both sets of flights come from one population?

## Inputs

- Per-flight statistics saved by round 2: `research_sources/settling_round2_synthetic/652/_stats/`
  (git-ignored; backup `runs/paper/backup/settling_round2_652_stats.tar`, sha256 b7c5692c…).
- Flight lists: `analysis/settling_experiment_round2/results/holdout_652/list_{holdout,partner}.txt`.
- Statistic and group functions: `analysis/settling_experiment_round2/src/battery.py` and
  `battery_eval.py`, imported unchanged.

No raw flight data is read.

## Estimators compared

1. **Old (plug-in)**: `battery_eval.stat_value`, unchanged: mean absolute difference between group objects
   (medians across flights; pooled-step median time constants; pooled-moment B5 fits; B6 per-phase medians
   over the reference IQR).
2. **New (cross-validated squared)**: for sets A and B of n flights each, split each set at random into two
   halves (A1, A2; B1, B2), compute the same group objects on each half, and take the mean over components of
   (G(A1) − G(B1)) · (G(A2) − G(B2)), averaged over R random splits. The two factors are independent, so the
   expected value is the squared difference of the population objects (exactly for means; approximately for
   medians and fitted values). It can be negative. For display, sqrt(max(0, ·)) after averaging.
   - Components and scaling follow the old definition: B3 (i) is the sum of the gain block and the coherence
     block; B5 (i) is scaled by the reference group's scatter and B6 by the reference group's per-phase IQR,
     both computed once on the full reference tail (110 flights) so that the scale does not vary with n.
   - B2 and B5 (ii) use objects on a 0.25 s and a 0.01 grid; the grids are kept.

The two estimators measure different things (mean absolute versus root mean square difference). E0 judges each
on its own behaviour against n, not one against the other.

## Comparisons (all unpaired, disjoint flights within a comparison)

| Name | A | B (reference) | Max n per set |
|---|---|---|---|
| null_652 | random half of Tail 652 | other half of Tail 652 | 55 |
| null_687 | random half of 687-TEST | other half | 55 |
| temp_687 | 687-TEST flights before its median date | after | 55 |
| era_652 | Tail 652, 2010 flights | Tail 652, 2003 flights | 40 |
| cross | 687-TEST | Tail 652 | 110 |
| sim_652 | S_R2b_prior synthetic of one set of 652 flights | real 652, a disjoint set | 55 |

## Sample sizes and repetitions

- n per set: 10, 14, 20, 28, 40, 55, and 110 for `cross` only. The grid spans a factor of 5.5 (11 for cross).
- 50 random draws of the flight sets per (comparison, n); 20 random half-splits per draw for the new estimator.
- Justification: 50 draws give the mean distance at each n to within about ±0.28 draw-SD (95 %), enough to see a
  slope comparable to the draw-to-draw spread; 20 splits make the split noise small against draw noise. No
  power target applies: this is a development pilot.
- Seeds: `numpy.random.SeedSequence(20261121)`, spawned per (comparison, n). Draws are saved.

## Outputs

- `results/e0_draws.csv`: one row per (comparison, n, draw, statistic) with both estimators.
- `results/e0_summary.json` and `results/e0_tables.md`: per (comparison, statistic, estimator): mean and SD
  over draws at each n; least-squares slope of the mean against 1/n with a draw-bootstrap 95 % interval;
  ratio of the mean at the smallest to the largest n.
- `figures/e0_bias_curves.png`: distance against 1/n, both estimators, all comparisons, one panel per statistic.

## Criteria (stated before running)

For each statistic s:

1. **Null unbiasedness (new estimator):** on null_652 and null_687, the 95 % interval of the mean over draws
   includes 0 at every n. The old estimator is expected to fail this by construction (it cannot be negative).
2. **n-stability:** on `cross`, `era_652`, `temp_687` and `sim_652`, the 95 % interval of the 1/n slope of the
   new estimator includes 0, or the fitted change from the smallest to the largest n is below 10 % of the value
   at the largest n.
3. **Resolution:** at the largest common n (55; 40 for era_652), the new-estimator `cross` mean exceeds the
   95th percentile of the null_652 and null_687 draws. If not, s does not resolve these two aircraft at that n.
4. **Proposed n₀:** the smallest grid n at which, for every statistic meeting 1–3, the draw SD of the `cross`
   value is at most 25 % of its mean.

Outcome rules: a statistic meeting 1 and 2 is carried into the E2 battery with the new estimator. A statistic
failing 2 is carried only as "excess over the null floor at fixed n", or dropped, and the reason is recorded.
A statistic failing 3 is reported as "does not resolve these two aircraft at n", which is a finding for H2,
not a reason to drop it.

## Smoke first

One comparison (`cross`), n = 10, 3 draws, 3 splits; check that every statistic returns a finite value and
that the old estimator on the full 110 + 110 flights reproduces `holdout_652/battery.json` `D_tail` exactly.
Then the full run.

## Results

(not yet run)
