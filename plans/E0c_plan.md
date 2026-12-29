# E0c: a level statistic for the battery (B5 (iii), corrected-parameter levels)

**Status:** plan written and committed before any E0c computation (constants included). Results below
"Results"; deviations in `DEVIATIONS.md`.

**Why.** E3 showed the battery is blind to a uniform EGT gain of up to +8 % of the rise above engine-off (about
+40 °C): B6, its only level statistic, was dropped in E0b, and B5 (i) and B5 (ii) do not respond to a uniform gain.

**Data role: development only, exploratory.** Same flights as E2–E4. No raw flight data is read: the statistic is
computed from the per-flight B5 moments already saved by the E2, E3 and E4 builds (airborne rule v2).

## Definition

Per flight, round-2 `battery.b5_moments` saves sufficient statistics (sums over airborne samples, every 4th
sample, all four engines pooled) of two regressions:

- corrected fuel flow FF / (δ √θ) / 1000 on a cubic in x = (N2 / √θ − 85) / 10;
- corrected EGT, T θ^(−a) / 1000 (T in kelvin), on a quadratic in xq = (N1 / √θ − 70) / 20, for every a on the
  0.00–1.20 grid.

**B5 (iii)** for a group of flights: sum the moments over the group, fit both regressions, and evaluate:

- block FF: log of fitted corrected fuel flow at x = m − s, m, m + s;
- block EGT: log of fitted corrected EGT at xq = mq − sq, mq, mq + sq, with a fixed exponent a*.

Fixed constants, computed once from all 491 real flights pooled and saved in `constants.json` before any
comparison: m and s (mean and SD of x over pooled airborne samples, from the moments), mq and sq (same for xq), and
a* (the B5 (ii) exponent fitted on the pooled moments). Distance: the cross-validated squared distance of E0, sum of
the two block means (as B3 (i)). Logs make a difference of 0.01 about a 1 % level difference.

## Steps

1. **Constants** from the 491 real flights (`research_sources/paper_e2/stats`).
2. **E0 check on the v2 statistics:** the E0 harness (`analysis/paper_e0/src/e0.py`, variant v2, new seed
   20261123) on the E2-built statistics of Tail 652, 687-TEST and the G1 synthetic flights (E4 build), with
   B5 (iii) added. Same comparisons, n grid, draws and criteria as E0, read as in E0 DEVIATIONS D1–D3. This also
   repeats the E0b check on statistics built with the new airborne rule.
3. **E2 battery comparisons** for B5 (iii) only, on the same draws as E2.
4. **E3 and E4 re-evaluation** with B5 (iii) appended as the last battery part. Appending last leaves the random
   streams of every earlier part unchanged; every previously reported column must reproduce exactly, and this is
   checked.

## Readings (stated before running)

1. **Carried** into the battery if it meets E0 criteria 1 and 2 (pooled reading), as in E0b.
2. **Closes the E3 gap** if, in E3, B5 (iii) FAILs D5 at some level and does not FAIL level 0. Reported in either
   case: the smallest D5 level flagged; its verdicts on the other defects; on Tail 687 Apr–May, Tail 652 2010 and
   level 0; and its E2 class (aircraft, period, both or neither).
3. **E4:** its verdicts for G1 and G2, and whether either generator's overall battery verdict changes.

## Results

(not yet run)
