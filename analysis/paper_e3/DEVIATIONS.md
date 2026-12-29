# E3-lite deviations

## D1. D6 dither width (found in the smoke test, before the full build; 2026-11-22)

- **Planned:** "uniform dither of one step before rounding" (half-width 0.5 recorder steps).
- **Found:** every recorded N1, N2, EGT and FF value lies exactly on the recorder lattice (share 1.000 on 3 of 3
  smoke flights), so a ±0.5-step dither rounds back to the same value: the planned D6 changes 0 % of samples.
- **Used instead:** half-width 0.64 recorder steps (half the N1/N2 native step of 1.28 recorder steps, round-1
  native-step result). At level 4 this moves 21.8–21.9 % of N1 and N2 samples by one recorder step.
- **Consequence for the reading:** D6 is no longer texture-only. It adds ±1-step changes to about a fifth of
  affected samples, roughly the noise of D1 at its lowest level (σ = 0.5 steps). The README reading
  "does not flag D6" is therefore judged against D1 level 1: if the battery flags D6 level 4 it should also flag
  D1 level 1, and the comparison is reported.

## Smoke results (for the record)

On 3 Tail 652 flights at level 4: D1 changes about 90 % of samples of every family; D2 shifts FF exactly 8 samples;
D3 changes only EGT; D4 changes only FF (slow-band RMS change 1.8–3.7 against a fast-band SD of 4.5–11.8, because
the 0.2 Hz low-pass is not ideal); D5 raises median EGT by 38.5–40.5 °C and changes only EGT; D6 changes only N1 and N2.

## D2. TSTR was solved in single precision (found on 2026-12-29, after the paper was written)

- **Found:** while checking that the results can be reproduced from per-flight sums. The TSTR rows are stored as
  float32, so scikit-learn solved the ridge system in float32. For some draws the system is too ill-conditioned for
  that (rcond about 3e-8), and R² comes out far too low: −8.70 instead of 0.67, −278 instead of 0.73.
- **Affects:** the TSTR values of E3 and E4 only. The battery distances and the classifiers use double precision.
- **Correction:** same draws, rows and model with the arrays cast to float64 (`src/tstr_double.py`,
  `results/tstr_double_precision.csv`). A second method, solving from per-flight sums, agrees to 1.2e-8 on all 640
  values. 91 of the 640 published values change by more than 0.01.
- **As published:** bar mean R² 0.012, unchanged flights 0.785; referenced TSTR flags none of the 24 defect sets.
- **Corrected:** bar mean R² 0.705, unchanged flights 0.786; referenced TSTR flags one of the 24, the EGT gain of
  +8 %, which lies below the bar in 20 of 20 draws. No other E3 verdict changes, and no E4 verdict changes (medians:
  real 0.888, G1 0.827, G2 0.832, bar 0.786).
- **Consequence for the reading:** reading 3 of the plan still holds. The battery flags D2, D3 and D4 where neither
  referenced alternative does, and flags D5 from +4 %, a smaller level than TSTR's +8 %. The remark that TSTR is not
  monotonic in noise was an effect of the error.
