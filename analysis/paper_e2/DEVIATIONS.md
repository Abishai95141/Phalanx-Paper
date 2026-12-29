# E2-lite deviations

## D1. Plan committed after the per-flight build, before any comparison (2026-11-22)

- **Planned:** README committed before any E2 computation.
- **What happened:** the smoke test (6 flights, v1 and v2) and the full per-flight build (491 flights:
  statistics and features, 164 s) ran before the README was committed. The commit followed immediately after.
- **What had been seen at commit time:** the smoke checks only (v1 matches round-2 on 27 keys for 6 flights;
  WOW check; feature shapes and missing counts; printed values for one flight). No comparison, classifier, AUC
  or battery distance had been computed. The per-flight files of the full build were not opened.
- **Effect:** none on the design, which was fully written before the build. Recorded because the plan said
  otherwise.

## D2. Criterion 1 (pipeline validity) failed as written; post hoc calibration check (2026-11-22)

- **Planned:** N687 and N652 mean AUC in [0.35, 0.65] and draw-0 permutation p above 0.05 for both classifiers at
  every level; otherwise "the pipeline leaks, and E2 stops".
- **Result as written:** every mean AUC is in range (0.43–0.54), but 4 of 24 draw-0 cells have p ≤ 0.05:
  N687 L0/GB 0.030, N687 L1/GB 0.050, N687 D-TEX/GB 0.010, N652 D-TEX/LR 0.045. As written, E2 stops.
- **Why the rule was not applied:** in a random split the class labels are exchangeable, so each permutation
  p-value is exactly uniform when nothing leaks. The 24 cells share one draw and overlapping features, so a single
  unlucky draw moves several cells together. To tell leakage from chance, the same permutation test was run on
  draws 1–4 (`src/e2_nullcal.py`, written after seeing the draw-0 result, 200 permutations per cell).
- **Post hoc result** (`results/e2_nullcal.json`): over 120 random-split cells, 4 have p ≤ 0.05 (3.3 %; expected
  5 %; one-sided binomial p = 0.86), and all 4 are the draw-0 cells above. Mean random-split AUC 0.495 against a
  permutation-null mean of 0.488. No evidence of leakage.
- **Both ways:** under the rule as written, E2 stops and nothing below is reported. Under the calibration check,
  the pipeline is valid and the results below stand. The paper must state both.
