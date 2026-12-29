# E0 deviations

All written after the run on 2026-11-21. None changes the code, the data or a computed number; each concerns how
a pre-stated criterion is read. Results under both readings are given.

## D1. Criterion 1 (null unbiasedness) ignores multiplicity

- **As written:** for each statistic, the 95 % interval of the mean includes 0 at every n on both null
  comparisons (12 intervals per statistic).
- **Problem:** with 12 intervals, a statistic with exactly zero expectation fails with probability about 46 %. In
  a random split, the four quarter-sets are exchangeable, so the expectation of the cross-validated estimator is
  exactly zero for any group function.
- **Result as written:** fails for B1 slow (652), B2 (687), B3 (i) (687), B3 (ii) (652), B5 (i) (652); passes for
  B1 fast, B4, B5 (ii), B6.
- **Result pooled:** 5 of 108 intervals exclude 0, against 5.4 expected. No evidence of bias.
- **Used:** the pooled reading. No statistic is dropped on criterion 1.

## D2. Criterion 2 (n-stability): relative change is unstable when the value is near zero

- **As written:** pass if the slope interval includes 0, or the fitted change is below 10 % of the value at the
  largest n.
- **Problem:** when the value at the largest n is inside the null spread (B1 slow era_652; B5 (ii) cross; B3 (ii)
  cross, era_652, temp_687), the relative change is undefined in practice (896 %, 684 %, …).
- **Result as written:** see `results/e0_tables.md`.
- **Used:** in those cells, stability is judged by the slope interval and by the size of the fitted change
  against the null spread. Only B2, B3 (ii) and B6 are classed as n-dependent; for B2 and B6 the slope interval on
  `cross` excludes 0 by a wide margin, and for B3 (ii) the `sim_652` slope does.
- **Also:** for `sim_652`, B1 fast (slope −0.094 [−0.171, −0.019]) and B5 (i) (0.51 [0.15, 0.85]) fail the
  slope rule as written, with fitted changes of 14 % and 9 %. They are classed as stable on the `cross`,
  `era_652` and `temp_687` comparisons that define the bars. Recorded; not used to drop them.

## D3. Criterion 4 (n₀): finite-pool draws

- **As written:** smallest grid n at which the draw SD of the `cross` value is at most 25 % of its mean, for every
  statistic meeting 1–3.
- **Problem:** at n = 55 the 50 draws are taken from 110-flight pools, so successive draws share about half their
  flights and the draw SD understates the sampling SD; at n = 110 it is zero by construction. The criterion cannot
  be evaluated honestly near the pool size.
- **Result:** not met inside the grid for B3 (i) (31 % at n = 55) and B4 (37 %); met for B1 fast (16 %) and
  B5 (i) (11 %).
- **Used:** n₀ is not set in E0. It is set in the E2 pilot from aircraft with more flights, where draws can be
  taken without heavy overlap.
