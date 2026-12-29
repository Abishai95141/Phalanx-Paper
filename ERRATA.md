# Errata

## TSTR was computed in single precision

Found on 29 December 2026, after the paper was written. The files in `paper/` are unchanged.

**What went wrong.** TSTR trains a small regression on one set of flights and tests it on another. The inputs were stored
in single precision, so the regression was also solved in single precision. For some draws the equations are too
ill-conditioned for that, and R² came out far too low: −8.70 instead of 0.67 in one draw, −278 instead of 0.73 in another.

**How it was fixed.** The same draws and data, in double precision
([code](analysis/paper_e3/src/tstr_double.py), [all 640 values](analysis/paper_e3/results/tstr_double_precision.csv)). A second
method, solving from per-flight sums, agrees to 1.2 × 10⁻⁸. Of the 640 values, 91 change by more than 0.01.

**What is not affected.** The battery, the classifiers and every verdict based on them.

### What changes in the paper

| Where | The paper says | Corrected |
|---|---|---|
| Abstract | Referenced classifier and TSTR scores “flag nothing” | Referenced classifiers flag nothing. TSTR flags one of 24 defect sets: the EGT gain of +8 % |
| Sect. 5.3 | “The referenced classifiers and TSTR flag nothing at all” | The same: TSTR flags the EGT gain of +8 %, which is below the bar in 20 of 20 draws |
| Sect. 5.3 | Bar TSTR R² 0.012, unchanged flights 0.785 | 0.705 and 0.786 |
| Sect. 5.3 | “No candidate can do worse than the bar” | True for the classifiers, not for TSTR |
| Sect. 5.3 | TSTR “is not monotonic in noise” (0.48 at one step, 0.78 at four) | 0.80 and 0.84. TSTR does not penalise noise at all |
| Fig. 3 | No flags in the column “TSTR, ref.” | One flag, at D5 +8 % |
| Sect. 5.4 | Median TSTR 0.885, 0.827, 0.816, 0.754 (real, G1, G2, bar) | 0.888, 0.827, 0.832, 0.786. No verdict changes |
| Sect. 6 | “The bar aircraft scored below every defect” | It scores above the EGT gain of +8 % |

**What it means.** The case against the classifier as an acceptance test stands. The case against TSTR is weaker than
stated but holds: against the bar it catches only the strongest temperature gain and misses every fault in timing, coupling
and noise. The battery catches 17 of the 24 sets, that one included.

The project report and slides in `review1/` were made before the correction and repeat the old TSTR values.

## Smaller points

- **Abstract, “flags everything, real flights included”.** Without a bar, the classifier flags all 24 defect sets and real
  flights from another period or aircraft. It does not flag same-period flights of the reference aircraft (AUC 0.52).
- **Reference to Weiss et al., “Uncertainty quantification…” (2022).** The bibliography lists three authors. The published
  article has five: M. Weiss, S. Staudacher, J. Mathes, D. Becchio and C. Keller.
