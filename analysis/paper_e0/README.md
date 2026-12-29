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

Run 2026-11-21 (commit of plan and code: 1ca6273, before the run). Wall time 118 s on 8 processes.
Files: `results/e0_draws.csv`, `results/e0_summary.json`, `results/e0_criteria.json`, `results/e0_tables.md`,
`figures/e0_bias_curves.png`. Deviations in interpreting criteria 1, 2 and 4: `DEVIATIONS.md`.

**Reproduction.** The old estimator on all 110 + 110 flights equals `holdout_652/battery.json` `D_tail` for all
nine parts (exact, tolerance 1e-12).

**Old estimator: most of the old between-aircraft bar is sampling floor.** At n = 55 per set, the same-tail
random-split value (null_652) as a share of the cross-tail value: B1 fast 40 %, B1 slow 50 %, B2 26 %, B3 (i)
51 %, B3 (ii) 75 %, B4 60 %, B5 (i) 7 %, B5 (ii) 96 %, B6 56 %. Every old curve rises as n falls (panel row 1).

**New estimator under the null.** Means over draws sit at zero within noise on both tails at every n: 5 of 108
intervals exclude 0, against 5.4 expected at 95 % (DEVIATIONS D1).

**New estimator, values at n = 55 (squared units; RMS in brackets).**

| Part | cross (687 vs 652) | era_652 (2010 vs 2003, n = 40) | temp_687 (Jul–Sep vs Apr–Jun 2001) | sim_652 | sim / cross | n-stable | resolves the two aircraft |
|---|---|---|---|---|---|---|---|
| B1 fast | 0.0034 (0.058) | 0.0065 (0.081) | 0.0009 (0.031) | 0.053 (0.23) | 16 | yes | yes |
| B1 slow | 0.00017 (0.013) | ≈ 0 | 0.00057 (0.024) | 0.00050 (0.022) | 3 | yes | no |
| B2 | 0.012 (0.11) | ≈ 0 | ≈ 0 | 0.098 (0.31) | 8 | **no** (cross rises 0.003 → 0.019 from n = 10 to 110) | yes at n = 55 |
| B3 (i) | 0.0058 (0.076) | 0.0021 (0.046) | 0.0018 (0.043) | 0.175 (0.42) | 30 | yes | yes |
| B3 (ii) | 0.0024 (0.048) | ≈ 0 | ≈ 0 | 0.88 (0.94) | — | **no** (sim falls 1.9 → 0.9) | no |
| B4 | 0.027 (0.16) | ≈ 0 | 0.0016 (0.040) | 0.83 (0.91) | 30 | yes (within noise) | yes |
| B5 (i) | 0.245 (0.49) | 0.0030 (0.055) | 0.0037 (0.061) | 0.47 (0.69) | 1.9 | yes | yes |
| B5 (ii) | ≈ 0 | 0.028 (0.17) | 0.0022 (0.047) | 0.037 (0.19) | — | cross yes; era and sim no | no |
| B6 | 1.7 (1.3) | 2.1 (1.5) | 5.6 (2.4) | 16 (4.0) | 10 | **no** (cross falls 4.9 → 1.6) | no |

"≈ 0" = inside the null spread. Criteria table and all n values: `results/e0_tables.md`.

**What this shows (development data, two aircraft, one synthetic arm).**

1. The cross-validated estimator removes the sampling floor: under the null it is zero in expectation, and for
   B1 fast, B1 slow, B3 (i), B4 and B5 (i) its value does not depend on n within the noise.
2. Three parts are not usable as defined: B2 (lags on a 0.25 s grid; the median of a lattice variable moves with
   n), B3 (ii) (medians of step time constants) and B6 (cells with near-zero reference IQR dominate). Each needs a
   redesigned per-flight statistic, which requires the raw flights; it cannot be fixed from saved statistics.
3. Which reference is larger depends on the statistic. For B5 (i), B4 and B3 (i) the difference between the two
   aircraft is far larger than within Tail 652 across 2003 and 2010. For B1 fast and B5 (ii) the within-tail
   2003-versus-2010 difference is larger than the between-aircraft difference. In this pair, era (with season)
   matters as much as aircraft for some statistics. This is one pair and confounded with season; it is pilot
   evidence for the E2 design, not a finding.
4. The grey-box model's failure survives the estimator change: on every usable part the synthetic-to-real value
   is 1.9 to 30 times the between-aircraft value in squared units.
5. Criterion 4 was not met inside the grid: the draw-to-draw spread of the cross value at n = 55 is 16 % (B1
   fast), 11 % (B5 (i)), 31 % (B3 (i)) and 37 % (B4) of its mean. So n₀ is not set here (DEVIATIONS D3).

**Carried into E2:** B1 fast, B1 slow, B3 (i), B4, B5 (i) with the cross-validated estimator. B5 (ii) is carried
as a statistic that, in this pair, separates periods rather than aircraft. B2, B3 (ii) and B6 are redesigned
from raw flights in E1/E2 (sub-grid lag estimate; step-response fit pooled per flight; per-phase scale with a
floor), and must pass this same E0 check before they enter a confirmatory battery.

---

## E0b: redesigned group objects for B2, B3 (ii) and B6 (plan written after E0, before running E0b)

**Why.** E0 found these three parts n-dependent. In each case the cause is the group summary, not the
per-flight value: medians of a 0.25 s lattice (B2), medians of pooled step time constants with few steps per
cell (B3 (ii)), and scaling by within-flight IQRs that can be near zero (B6). E0b changes only the group
summary and the scale, using the same saved per-flight statistics. It is a development iteration on the same
known data, defined after seeing E0, and is labelled so.

**Redesigned group objects** (the other six parts are unchanged from E0):

- **B2:** mean over flights of the per-flight lag of each (engine, pair) cell (20 components), in seconds.
- **B3 (ii):** for each (response, direction) cell, the mean of log time constant over all steps of the
  group's flights (6 components); a cell needs at least 3 steps.
- **B6:** for each (phase, channel, statistic) cell, the mean over flights of the per-flight value, divided by
  the between-flight SD of that per-flight value in the full reference tail (110 flights), floored at one
  recorder step of the channel (N1 and N2 0.03125 %, EGT 0.5 °C, FF 8 units). Cells with fewer than 10
  reference flights are dropped.

Means replace medians so that the cross-validated product is exactly unbiased for the squared difference of
population means.

**Plug-in column in E0b:** mean absolute difference of the redesigned objects (for reference only).

**Comparisons, n grid, draws, splits, seed (20261122) and criteria 1–4:** as in E0, with the readings of
DEVIATIONS D1–D3 applied from the start (pooled count for criterion 1; slope interval and size against null
spread when the value is near zero for criterion 2; criterion 4 reported, n₀ not set).

**Outcome rule:** a redesigned part that meets criteria 1 and 2 on `cross`, `era_652` and `temp_687` replaces
its E0 version in the E2 battery. One that does not is dropped from the confirmatory battery and reported.

**Outputs:** `results/e0b_*` and `figures/e0b_bias_curves.png`.

### E0b results (run 2026-11-22, seed 20261122; plan commit 6324a56)

Files: `results/e0b_{draws.csv,summary.json,criteria.json,tables.md}`, `figures/e0b_bias_curves.png`. The six
unchanged parts were re-drawn with the new seed and agree with E0. The original E0 output is unchanged by the code
edit (smoke rerun byte-identical). Null check, pooled: 5 of 108 intervals exclude 0 (5.4 expected).

| Part (redesigned) | null (652 / 687) | cross by n = 10 → 110 | slope 1/n [95 %] on cross | era_652 / temp_687 | sim_652 | Outcome |
|---|---|---|---|---|---|---|
| B2, mean lag | ≈ 0 | 0.0025 → 0.0019 (RMS 0.043 s) | 0.006 [−0.003, 0.016] | 0.0008 / ≈ 0 | 0.069 (RMS 0.26 s), flat | **Carried.** Stable; resolves the two aircraft (0.0018 vs null p95 0.0009 at n = 55) |
| B3 (ii), mean log τ | ≈ 0 | 0.018 → 0.008, inside null spread | 0.07 [−0.07, 0.22] | ≈ 0 / ≈ 0 | 1.2–1.8 | **Carried** as stable but not resolving the two aircraft |
| B6, mean / reference SD | ≈ 0 | 0.415 → 0.340 | 0.90 [0.05, 1.9] (change 24 %) | 0.16 / 0.11 | 29, flat | **Dropped** from the battery (n-dependent on cross and temp_687); reported |

**Battery for E2-lite and E3-lite:** B1 fast, B1 slow, B2 (mean lag), B3 (i), B3 (ii) (mean log τ), B4, B5 (i),
B5 (ii), all with the cross-validated estimator. B6 is reported, not used.
