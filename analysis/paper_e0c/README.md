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

Run 2026-11-22 (plan 87a9f4d). No deviations.

**Constants** (`constants.json`, 491 flights, 9.35 million airborne samples): reference points at corrected N2
78.4, 88.2 and 98.0 % and corrected N1 63.4, 83.0 and 102.6 %; a* = 0.68.

**Step 2, E0 check on the v2 statistics** (`results/e0c_*`, `figures/e0c_bias_curves.png`; 85 s). B5 (iii) is zero
under the null on both tails at every n, and stable with n (cross slope interval includes 0; temp_687 values inside
the null spread). Values at n = 55 (squared log units; RMS in brackets): same tail, 2003 vs 2010: 4.4e-4 (0.021,
about 2 %); Tail 687 vs Tail 652 with eras mixed: 2.0e-5 (0.0045), inside the null 95th percentile (3.9e-5); G1 vs
real 652: 3.0e-3 (0.055). Over all parts of this run, 10 of 120 null intervals exclude 0 (8.3 %; 5 % expected).
**Reading 1: carried.**

**Step 3, E2 comparisons (same draws as E2).** Old battery values reproduce exactly (0 mismatches). B5 (iii):
same aircraft 2010 vs 2003: 4.4e-4; two aircraft, same month: 1.7e-4; two aircraft, other era: 8.3e-5; Tail 687
months apart: 4e-6 (not different); null 95th percentile 3.0e-5. Class: **both**, with the 6.5-year period
difference larger than the aircraft difference.

**Step 4, E3 and E4 re-evaluation** (`results/e3/`, `results/e4/`, `figures/e3_detection.png`). Every previously
reported E3 cell (560 rows) and E4 cell (80 rows) reproduces exactly (`results/rerun_checks.json`).

- **E3:** B5 (iii) FAILs D5 at +4 % (about +20 °C at cruise) and +8 %, is INCONCLUSIVE at +2 % and PASSes +1 %.
  It PASSes level 0, Tail 687 Apr–May and Tail 652 2010, and every level of D1–D4 and D6. The battery's smallest
  flagged D5 level moves from "never" to +4 %. **Reading 2: closes the E3 gap**, at a threshold set by the
  between-aircraft level difference (about 1 %): a level bias is flagged once it clearly exceeds the difference
  between two real aircraft. With B5 (iii), the E3 reading 3 still holds and now covers D2–D5.
- **E4:** G1 FAILs B5 (iii) (median ratio to the bar 55); G2 is INCONCLUSIVE (ratio 1.0). **Reading 3:** neither
  generator's overall verdict changes (both already failed); B5 (iii) adds a third part on which the battery
  separates them, and confirms the E4 profile (the learned model gets levels and laws right, the grey-box does
  not).

**Battery from here on:** B1 fast, B1 slow, B2 (mean lag), B3 (i), B3 (ii) (mean log τ), B4, B5 (i), B5 (ii),
B5 (iii), cross-validated estimator, airborne rule v2.
