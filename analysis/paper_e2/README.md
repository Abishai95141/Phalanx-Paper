# E2-lite: how separable are real flights, and from what? (paper plan v2, claim 2)

**Status:** plan written and committed before any E2 computation. Results go below "Results"; deviations in
`DEVIATIONS.md`.

**Data role: development only, exploratory.** Tail 687 archive 1 (381 eligible flights, Apr–Sep 2001) and
Tail 652 archive 8 (110 eligible flights, Jun–Jul 2003 and Jan–Mar 2010). Both were used in earlier rounds.
Tail 687 archive 2 is not used, listed or read. Eligibility and dates: `analysis/settling_experiment/results/splits.csv`.

## Questions

1. Do standard classifiers separate two sets of real flights that are not a random split, whether the sets
   differ by aircraft or only by period?
2. How much of that separability comes from static sensor offsets and recorder texture, and how much survives
   when only dynamics, or only the battery's own statistics, are used?
3. Which battery statistics differ between aircraft, which between periods of one aircraft, and which neither?

## Comparisons (40 flights per class in every comparison; 5 random draws of the flights)

40 per class is the size of the smallest pool (Tail 652, 2010). Equal n removes training-size differences
between comparisons.

| Code | Class A | Class B | What differs |
|---|---|---|---|
| N687 | random half of 80 flights drawn from all of Tail 687 | the other half | nothing (pipeline null) |
| N652 | random half of 80 of the 110 Tail 652 flights | the other half | nothing (pipeline null) |
| T687 | Tail 687, Aug–Sep 2001 (179) | Tail 687, Apr–May 2001 (77) | period, 3–5 months, season |
| E652 | Tail 652, Jan–Mar 2010 (40) | Tail 652, Jun–Jul 2003 (70) | period, 6.5 years, season |
| XS | Tail 652, Jul 2003 (46) | Tail 687, Jul 2001 (125) | aircraft (and 2 years); same month |
| XW | Tail 652, Jan–Mar 2010 (40) | Tail 687, Apr–May 2001 (77) | aircraft, 9 years, season |

The key contrasts: XS (different aircraft, same month, two years apart) against T687 and E652 (same aircraft,
different periods).

## Airborne samples (change from round 2, applied to every statistic and feature here)

Airborne = all four N1 above 25 % **and** weight-on-wheels channel = 1. In this dataset the channel reads 1 in
climb, cruise and descent and 0 in taxi (checked on one flight of each tail: phases 4–6 have mean 1.0, phases
1, 2 and 7 have 0.0). The round-2 rule (N1 above 25 % only) admits taxi. The run records, for every flight, the
share of WOW = 1 samples that fall in phases 4–6, so the assumption is checked on all flights.

## Per-flight inputs

1. **Battery statistics v2:** round-2 `battery.flight_stats`, unchanged except the airborne rule above,
   for all 491 flights. Group objects and the cross-validated estimator are those of E0/E0b.
2. **Classifier features**, by family (16 channels = N1, N2, EGT, FF × 4 engines):
   - ENGOFF (16): median of each channel over samples in the first 120 s with all N1 below 10 % (at least 8
     samples; else missing).
   - LEVEL (80): 5th, 25th, 50th, 75th and 95th percentiles of each channel over airborne samples.
   - LEVEL_REL (80): LEVEL minus that flight's ENGOFF value of the same channel.
   - DYN (96): per channel over airborne samples: SD of the first difference; SD of the fast band (signal minus
     0.2 Hz low-pass); lag-1 autocorrelation of the first difference; log Welch power of the first difference
     in 0.01–0.05, 0.05–0.2 and 0.2–2 Hz on the longest airborne run (at least 10 min).
   - XCH (240): fast- and slow-band correlation matrices (the battery's B1 statistics).
   - TEX (320): recorder-step residue histograms of every channel (N1 and N2 mod 32, EGT and FF mod 8),
     normalised per channel.
   - BAT (368): the battery's per-flight statistics B1 fast and slow, B2, B3 coherence and gain, B4.

## Feature ladder

| Level | Families | Removes |
|---|---|---|
| L0 | ENGOFF + LEVEL + DYN + XCH + TEX | nothing |
| L1 | LEVEL_REL + DYN + XCH + TEX | absolute sensor offsets |
| L2 | DYN + XCH | levels and recorder texture |
| L3 | BAT | everything except the battery's own statistics |
| D-ENGOFF | ENGOFF only | diagnostic: one constant per sensor |
| D-TEX | TEX only | diagnostic: recorder texture |

## Classifiers and validation

- Logistic regression (median imputation, standardisation, L2, C = 0.1) and histogram gradient boosting (200
  iterations, defaults otherwise). Both fitted inside folds.
- **Folds:** 5 time-blocked folds. Within each class, flights are sorted by date and cut into 5 contiguous
  blocks; fold k tests block k of both classes.
- **Score:** flight-level AUC from out-of-fold probabilities. Reported as mean and range over the 5 draws.
- **Permutation test** on draw 0: class labels of whole flights permuted, whole pipeline rerun, 200
  permutations, p = (b + 1) / 201 (floor 0.005).

## Battery distances

For each comparison and each battery part (B1 fast, B1 slow, B2 mean lag, B3 (i), B3 (ii) mean log τ, B4,
B5 (i), B5 (ii)): the cross-validated squared distance between the two classes, 20 draws of 40 + 40 flights,
20 half-splits each. B5 (i) is scaled by the scatter of all 491 flights pooled, so the scale is the same in
every comparison. B6 is excluded (E0b). Null reference: the N687 and N652 draws.

## Criteria and readings (stated before running)

1. **Pipeline validity:** N687 and N652 mean AUC between 0.35 and 0.65 and permutation p above 0.05, for both
   classifiers at every level. Otherwise the pipeline leaks, and E2 stops and is reported as such.
2. **Saturation:** "classifiers separate any non-random real partition" is supported at a level if T687, E652,
   XS and XW all have mean AUC at least 0.9 there.
3. **Identity versus period:** read from L2 and L3. If XS stays at least 0.9 while T687 and E652 fall below
   0.75, aircraft identity carries the separability beyond offsets and texture. If T687 or E652 stay as high
   as XS, period alone is as separable as aircraft. Anything else is reported as mixed.
4. **Battery:** a part "differs" in a comparison if its mean distance exceeds the 95th percentile of the pooled
   null draws. Parts are classed as differing between aircraft only, between periods only, both, or neither.

## Smoke first

3 flights per tail through the statistics and features; every value finite or missing for a stated reason; the
battery statistics v1 path, run on the same flights, matches the saved round-2 files (code unchanged apart from
the mask). Then one comparison (N652), one draw, LR only, 10 permutations. Then the full run.

## Results

Run 2026-11-22 (plan c6aa52e; builder output 491 flights in 164 s; comparisons and permutations 26 min).
Files: `results/e2_auc.csv`, `e2_battery.csv`, `e2_summary.json`, `e2_criteria.json`, `e2_tables.md`,
`e2_nullcal.json`; `figures/e2_separability.png`. Deviations: D1 (plan committed after the per-flight build),
D2 (criterion 1).

**Checks on all 491 flights.** WOW = 1 samples in phases 4–6: at least 99.67 % per flight; phases 4–6 with
WOW = 1: at least 99.80 %. Under the round-2 airborne rule, taxi is 5–27 % (Tail 687, 5th–95th percentile,
median 15 %) and 4–30 % (Tail 652, median 12 %) of "airborne" samples. 3 flights have no engine-off segment.

**Criterion 1 (pipeline validity): failed as written; no leakage on the post hoc check** (DEVIATIONS D2).

**Flight-level AUC, 40 v 40, time-blocked folds; mean over 5 draws (LR / GB).**

| Comparison | L0 all | L1 offsets removed | L2 dynamics only | L3 battery statistics only | 16 engine-off values only | texture only |
|---|---|---|---|---|---|---|
| 687 random split | 0.50 / 0.50 | 0.50 / 0.48 | 0.50 / 0.48 | 0.54 / 0.52 | 0.44 / 0.47 | 0.50 / 0.53 |
| 652 random split | 0.51 / 0.48 | 0.52 / 0.48 | 0.48 / 0.48 | 0.51 / 0.52 | 0.43 / 0.48 | 0.51 / 0.50 |
| 687, Aug–Sep vs Apr–May 2001 | 0.88 / 0.92 | 0.85 / 0.89 | 0.79 / 0.84 | 0.82 / 0.86 | 0.71 / 0.69 | 0.68 / 0.70 |
| 652, 2010 vs 2003 | 0.80 / 0.94 | 0.80 / 0.73 | 0.87 / 0.75 | 0.88 / 0.88 | 0.77 / 0.61 | 0.68 / 0.66 |
| 652 Jul 2003 vs 687 Jul 2001 | 0.98 / 1.00 | 0.97 / 1.00 | 0.97 / 0.99 | 0.98 / 0.99 | 1.00 / 1.00 | 0.87 / 0.83 |
| 652 2010 vs 687 Apr–May 2001 | 0.96 / 0.98 | 0.95 / 0.98 | 0.97 / 0.99 | 0.98 / 0.99 | 1.00 / 0.98 | 0.69 / 0.66 |

Permutation p on draw 0 is 0.005 (the floor) for both aircraft comparisons at every level except texture only
(0.005–0.10), and 0.005–0.030 for the two period comparisons except E652 engine-off/GB (0.36) and texture
(0.07–0.25). Full table: `results/e2_tables.md`.

**Criterion 2 (saturation: all four non-random partitions at least 0.9):** holds only for gradient boosting on
all features (L0). Not supported at any other level or for logistic regression.

**Criterion 3 (identity versus period, read at L2 and L3): mixed, as defined.** The two aircraft stay at
0.97–0.99 with dynamics only and with the battery statistics only, while the same aircraft months or years apart
gives 0.75–0.88. Period alone is far from chance but well below the aircraft comparison; neither pre-stated
pattern (period below 0.75, or period as high as aircraft) holds.

**Criterion 4 (battery parts, mean over 20 draws against the pooled null 95th percentile).**

| Part | 687 months apart | 652 years apart | aircraft, same month | aircraft, other era | Class |
|---|---|---|---|---|---|
| B1 fast | – | differs (0.0020) | differs (0.0026) | differs (0.0018) | both; long gap ≈ aircraft |
| B1 slow | – | – | – | differs | aircraft only (weak) |
| B2 mean lag | differs (0.0014) | – | differs (0.0083) | differs (0.0102) | both; aircraft ≫ period |
| B3 (i) | differs (0.0032) | differs (0.0048) | differs (0.0065) | differs (0.0058) | both; similar sizes |
| B3 (ii) | – | – | – | – | neither (null spread too wide at n = 40) |
| B4 | – | – | differs (0.044) | differs (0.036) | aircraft only |
| B5 (i) | differs (0.021) | differs (0.004) | differs (0.137) | differs (0.061) | both; aircraft ≫ period |
| B5 (ii) | – | differs (0.029) | – | differs (0.015) | both; period ≥ aircraft |

**What this shows (one aircraft pair; exploratory).**

1. Two real aircraft are separable at AUC 0.95–1.00 by every feature set, including dynamics only and the
   battery's own statistics. Sixteen engine-off sensor readings alone give 0.98–1.00.
2. The same aircraft in another period is also separable, at 0.68–0.94 depending on features and classifier.
   A classifier therefore flags real data from another period as well as from another aircraft; on these data,
   "the classifier cannot tell it from real" is a standard that real data fail.
3. The aircraft contrast stays above the period contrast after offsets and texture are removed, so aircraft
   identity carries more than sensor offsets in this pair. Aircraft and calendar gap are still confounded (two
   years in the same-month comparison).
4. The battery separates the two references by part: B4 and B5 (i) and B2 mainly between aircraft; B5 (ii)
   mainly between periods; B1 fast and B3 (i) about equally. A single "between-aircraft" bar is therefore looser
   than the period difference for some parts and tighter for others; "the temporal bar is stricter" holds only
   for B2, B4 and B5 (i) here.
