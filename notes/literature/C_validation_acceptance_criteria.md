# C. How engineering and science set acceptance thresholds for simulation validation

Literature notes for the planned paper. Compiled 2026-11-21.

**Scope.** How validation tolerances are set across fields, with emphasis on tolerances taken from the variability
between real units; what the formal V&V frameworks say; the statistics of testing against a margin that is itself
estimated; NASA-STD-7009B; a recommended decision rule; a novelty verdict.

**Reading-depth labels.** FULL TEXT = the document text was retrieved and the relevant sections read.
ABSTRACT ONLY = only the abstract or a catalogue record was read. SECONDARY = known only through another source
that describes it. Where a number or formula comes from memory and was not re-verified in this session, it is
marked *(recalled, not verified)*.

**Search limitation.** The shared web-search budget ran out before the last novelty sweeps (three queries on
vehicle and engine examples were not run). After that only direct fetches of known documents and scholarly-index
queries were used. The novelty verdict in section 8 is therefore "to our knowledge", not an exhaustive negative.

---

## 0. Short answers

1. **Formal V&V frameworks do not use unit-to-unit variability as the acceptance tolerance.** Oberkampf and
   Barone say outright that a validation metric must not embed an adequacy judgement and that lying inside the
   experimental uncertainty band is an improper adequacy criterion. Adequacy comes from the intended use.
   Variability between nominally identical units is treated as aleatory uncertainty that the model should
   *reproduce* (area metric, real-space comparison of percentiles), not as slack the model may *consume*.
2. **Several applied fields do set the tolerance from variability between real units**: crash-dummy biofidelity
   (cadaver standard deviation), bioequivalence (reference-scaled and population criteria), biosimilar analytical
   similarity (1.5 sigma of reference lots), traffic microsimulation (day-to-day variation), hydrology (variation
   between similar events), climate-code porting (ensemble spread), neuroscience (inter-subject ceiling), particle
   physics (truth-versus-truth scores). Only pharmacology has worked out the inferential statistics properly.
3. **Flight-simulator qualification uses fixed tolerances** with no published derivation; aircraft-to-aircraft
   variation appears only as a "deficiency" of recordings.
4. **The correct null hypothesis for "the simulator is acceptable" is that it is NOT acceptable** (equivalence
   or non-inferiority logic). Our current rule (fail only if the lower bound of D_sim minus D_real is above zero)
   puts the burden of proof on the critic; it passes any simulator when data are few or noisy.
5. **The closest statistical template is FDA population bioequivalence**, which compares test-versus-reference
   difference with reference-versus-reference difference as a ratio, with a pre-set limit (1.25), a variance
   floor, and a 95 % upper confidence bound that must fall below zero.
6. **NASA-STD-7009B has no whole-model "Level".** It has 5 capability factors and 6 results factors, each
   assessed 0 to 4, and it says combining them should be avoided. A single summary score existed only in the
   2008 baseline (the minimum of eight factors). "Level 2" is meaningful only as a statement about one named
   factor, for us the M&S Validation factor.
7. **Recommended rule**: a three-outcome, reference-scaled non-inferiority test on the ratio
   theta = E[D(sim, real)] / E[D(real, real')] with resampling by aircraft, a pre-registered margin, a floor and
   a cap; plus a fleet-membership rank test when at least 19 real aircraft are available. Details in section 7.

---

## 1. Formal validation frameworks and unit-to-unit variability

### 1.1 Oberkampf, Barone, Roy, Ferson (Sandia line)

- **Metric and adequacy are separate.** Oberkampf and Barone (2005 SAND report; 2006 J. Comput. Phys.) list six
  properties of a validation metric. Property 6: the metric should carry no indication of adequacy. They name
  two improper practices: value words (good, excellent), and judging results adequate because they fall inside
  the uncertainty band of the measurements. They state that "issues of adequacy or satisfaction of
  accuracy requirements should remain separate from the metric." They also record that Roache and Oberkampf
  objected to Coleman and Stern's approach precisely because it decided adequacy from observed experimental
  uncertainty. [FULL TEXT, SAND2005-4302]
- **Replication is valued for estimating the experimental mean, not for setting the tolerance.** Property 5: the
  metric should depend on the number of experimental measurements, and multiple measurements from different
  investigators and facilities are preferred to one measurement with an estimated uncertainty band. Their
  confidence-interval metric needs at least two replications. [FULL TEXT]
- **Area validation metric** (Ferson, Oberkampf and Ginzburg 2008). d(F, S_n) = integral of |F(x) - S_n(x)| dx,
  the area between the model's predicted CDF F and the empirical CDF S_n of the observations, in the units of
  the response quantity. Unit-to-unit variability is aleatory uncertainty: it sits inside both CDFs, and a
  model that predicts the right spread scores zero. A model that is too narrow or too wide is penalised.
  [Definition: FULL TEXT of the Oberkampf and Ferson 2007 slides (SAND2007-7612C) and of Ferson, Oberkampf and
  Ginzburg REC 2008 "Validation of imprecise probability models"; the CMAME 2008 paper itself: ABSTRACT ONLY]
- **u-pooling.** Each observation y_i is transformed to u_i = F_i(y_i), the model's own predicted CDF evaluated
  at the observation. If the model is right the u_i are uniform on [0, 1]. Pooling the u_i across different
  conditions or response quantities, back-transforming through a chosen CDF and computing one area gives a
  single metric from sparse data spread over many conditions. [SECONDARY for the formal statement: Ling and
  Mahadevan 2012, FULL TEXT; slides FULL TEXT for the idea]
- **No acceptance threshold is supplied.** Ferson et al. (REC 2008) state that deciding whether the model is
  adequate for an intended use is outside the scope of the metric. In Roy and Oberkampf's framework the area
  metric is used as an estimate of model-form uncertainty that is carried into predictions as an epistemic
  interval, not compared with a tolerance. [FULL TEXT of slides; Roy and Oberkampf 2011: ABSTRACT ONLY]
- **Known limits.** The area metric is non-zero for a perfect model when n is small (sampling), and it does not
  apply to a model with deterministic output (Ling and Mahadevan 2012). [FULL TEXT]

### 1.2 Sandia practice: Romero's "real space" approach

Source: Romero, "Perspectives from Applied Model Verification and Validation", SAND2016-0979PE. [FULL TEXT, slides]

- A model that is statistically consistent with the data is not necessarily accurate or adequate; accepting
  it on that basis creates what the slides call model user's risk. Matching means alone is not an effective
  test.
- Whether two overlapping distributions indicate a perfect model or a biased one depends on whether the spread
  is aleatory (a population of units tested many times) or epistemic (lack of knowledge about one unit).
- ASME V&V 20 is described as built for non-stochastic systems, V&V 10.1 for stochastic systems using the
  Ferson and Oberkampf area metric.
- A subtractive metric (difference = simulation minus experiment) mishandles unit-to-unit variability: if the
  simulated population spread equals the real one exactly, the difference distribution still has width and
  suggests model bias. Real-space comparison of percentiles and the area metric both give "no error" there.
- **Sparse replicates are handled with tolerance intervals.** With few nominally identical tests, 0.95-coverage
  / 0.90-confidence tolerance intervals are used to bound the central 95 % of the real population. This
  explicitly covers the epistemic uncertainty of estimating unit-to-unit variability from few units.
- A provisional (zero-order) adequacy indication: the model's prediction interval should bound the
  experimental uncertainty bar (the model must be at least as wide as reality, for margin analyses).
- Pre-specified accuracy requirements (the V&V 10 paradigm) are described as a difficult issue because
  acceptable error is hard to apportion top-down through a validation hierarchy.

### 1.3 ASME standards

- **V&V 20-2009** (CFD and heat transfer). Comparison error E = S - D; validation uncertainty
  u_val = sqrt(u_num^2 + u_input^2 + u_D^2); the model error is inferred to lie within E +/- k u_val. The
  standard quantifies; it does not set a pass threshold. If |E| is no larger than u_val the model error is
  below the "noise level" and cannot be resolved. [Contents page FULL TEXT (sections 5 and 6 are titled around
  u_val and E); formulas *recalled, not verified* against the standard body]. Unit-to-unit variability is not
  a separate concept; replicate scatter enters u_D.
- **V&V 10 / 10.1** (solid mechanics). Accuracy requirements are to be set in advance from intended use; the
  10.1 example uses the area metric on a stochastic population of test articles. [SECONDARY: Romero slides]
- **V&V 40-2018** (medical devices). Risk-informed: the required rigor of each "credibility factor" scales
  with model risk (decision consequence times model influence). The comparator factors include the quantity
  of test samples and the range of their characteristics; output-comparison factors include rigor and
  agreement of the comparison. No universal numeric threshold, and inter-sample variability is a measure of
  comparator quality, not the tolerance. [SECONDARY via FDA 2023 guidance "Assessing the Credibility of
  Computational Modeling and Simulation in Medical Device Submissions", FULL TEXT; the standard itself not read]

### 1.4 NASA-STD-7009B on "favorable comparison"

The Validation factor text says the comparison has to consider the difference of means and the spread about
the means, and that favourable comparison requires at a minimum some overlap of the uncertainty intervals.
Requirement [M&S 43] makes the project record its own acceptance criteria for validation. The standard sets no
tolerance. [FULL TEXT]

### 1.5 Answer to question 1

None of these frameworks uses variability between nominally identical units as the acceptance tolerance.
They use it in three ways: (a) as aleatory uncertainty the model must reproduce in distribution; (b) as a
contribution to the uncertainty of the experimental reference (u_D, confidence interval of the mean); (c) as
something to be bounded conservatively with tolerance intervals when units are few. The Sandia authors
explicitly warn that "inside the experimental scatter" is a consistency statement, not an adequacy statement.
A paper that uses real-to-real distance as the bar must therefore argue fitness for use separately (our B9
downstream-fitness test is the natural place), or it will be criticised from this literature.

---

## 2. Fields that set the tolerance from variability between real units or replicates

| Field | Tolerance formula | Units used | Decision rule | Main criticisms |
|---|---|---|---|---|
| Crash-dummy biofidelity (NHTSA BRS / BioRank) | sqrt(DCV/CCV) (2002); DCAD/CCSD (2018) | PMHS per test condition (number not verified) | score <= 2 "good"; ranking | SD from a small sample treated as known; no inference; formula revised several times |
| ISO/TS 18571, CORA | fixed corridors 5 % and 50 % of peak | none (single reference curve) | weighted score 0 to 1 | corridor widths are conventions |
| FHWA 2019 traffic calibration | representative day +/- 1.96 sigma(t) and +/- sigma(t); BDAE | days in a cluster (example: 12) | 95 % in 2-sigma band, 2/3 in 1-sigma band, error <= mean day-to-day difference | normality assumed; no minimum number of days; single run |
| Hydrology limits of acceptability | [Q_min(t), Q_max(t)] from effective observation error; quantiles of runoff coefficients of similar events | events in the record | reject model outside limits at any step | limits get relaxed after the fact; epistemic, not statistical |
| Climate code porting (CESM-ECT) | PC scores within 2 sigma of 151-member ensemble | 151 runs | fail if >= 3 PCs fail in >= 2 of 3 runs | tolerance from the model's own spread, not from reality |
| Climate vs observations | d = (b_m - b_o)/sqrt(s_m^2 + s_o^2) | 19 models, several obs. sets | two-sided test of consistency | wrong denominator changes the verdict; autocorrelation |
| FDA RSABE (highly variable drugs) | (mu_T - mu_R)^2 - theta sigma_WR^2 <= 0 | >= 24 subjects, replicate design | 95 % upper bound <= 0 and point estimate in 0.80 to 1.25 | type I error inflation near the switch; margin is random |
| FDA population bioequivalence | [(mu_T - mu_R)^2 + sigma_T^2 - sigma_R^2] / max(sigma_0^2, sigma_R^2) < theta_P | study-specific | 95 % upper bound of linearised form <= 0 | mean-variance trade-off |
| Biosimilar Tier 1 | margin = 1.5 sigma_R | reference lots | 90 % CI of mean difference inside +/- margin | sigma_R estimated from few lots but treated as fixed |
| Neuroscience noise ceiling | inter-subject consistency, upper and lower bound | subjects or animals | model "reaches ceiling" | estimators biased; "not significantly below" overclaims |
| HEP generative models | score of truth vs truth as null | repeated samples | significance < 2 "compatible" | sample-size-dependent bias |
| EEG synthesis (Klein 2024) | between-session distance, same subject | 2 sessions | descriptive | one pair; no test |
| Vehicle dynamics (Kutluay 2012) | 95 % scatter band of repeated runs + subjective allowance | repeated runs of one vehicle | response inside band | allowance is subjective; one vehicle |
| ISO 5725 | r = 2.8 s_r, R = 2.8 s_R | laboratories | two results differ by more than R => suspect | needs many labs |
| Gauge R&R | %GRR = sigma_GRR / sigma_total | parts x appraisers x trials | < 10 % good, > 30 % bad | percentages of SD do not add |

Details follow.

### 2.1 Biofidelity ranking (Rhule et al. 2002, 2009, 2013, 2018)

- **2002 formula** (abstract): for each response, DCV = cumulative variance of the dummy response about the
  mean cadaver response; CCV = cumulative variance of the mean cadaver response relative to the mean plus one
  standard deviation, that is the summed squared cadaver SD. The response comparison value is DCV/CCV; its
  square root is averaged within a test condition, multiplied by a test-condition weight (based on the number
  of human subjects behind the corridor and on relevance to the regulated crash modes), and combined into body
  region ranks and an overall rank for external and for internal biofidelity. A smaller value is better.
  [Rhule et al. 2002: ABSTRACT ONLY (PubMed 17096239); formula confirmed in Rhule 2018, FULL TEXT]
- **2018 revision** (IRCOBI IRC-18-12, FULL TEXT): sqrt(DCV/CCV) replaced by SM = DCAD/CCSD, the summed
  absolute dummy-minus-mean difference divided by the summed cadaver SD, so that the score "represents
  multiples of standard deviation". A phase score P = (dummy minimising phase shift)/(acceptable phase shift),
  where the acceptable shift is the time shift of the cadaver mean against itself that produces a difference
  equal to CCSD. Combined as sqrt(SM^2 + P^2). Test-condition weights were dropped in 2009; a 2020 update uses
  SM only after alignment. [2009 and 2013 ESV papers: SECONDARY; 2020 change: SECONDARY via ESV 23-0288]
- **Interpretation scale** (ESV paper 23-0288, FULL TEXT): BRS <= 1 excellent, 1 to 2 good, 2 to 3 marginal,
  > 3 poor. The development goal is <= 2 for each body region. The same scale is applied to finite-element
  human body models and dummy models, so this is already a *simulation* validation use.
- **What it is statistically.** A z-score-like effect size, averaged over time and channels. There is no
  confidence interval, no allowance for the uncertainty of the cadaver SD (few subjects per condition), and
  the threshold 2 is a convention. It asks "is the dummy within about 2 SD of the mean human", which is a
  typicality statement for one new unit, not an equivalence statement.
- **Relation to ours.** Same idea (tolerance = spread of real units) but centred on the *mean* real unit and
  scaled by the *SD*, where we use pairwise unit-to-unit distances. Sim-to-mean distance versus SD is the more
  efficient statistic when a mean response is well defined; pairwise distance is needed when the statistic is
  not an average-able curve.

### 2.2 ISO/TS 18571 and CORA

- ISO/DTS 18571 (final draft 2023, preview pages, FULL TEXT of clauses 1 to 6.3): overall rating
  R = 0.4 Z + 0.2 E_P + 0.2 E_M + 0.2 E_S (corridor, phase, magnitude, slope). Corridor score: 1 inside the inner
  corridor, 0 outside the outer corridor, power-law decay between. The corridor half-widths are **fixed
  fractions of the peak of the reference signal**: a_0 = 0.05 and b_0 = 0.50. The draft says the widths "can be
  adjusted" to the signal type but adopts constant widths.
- So ISO/TS 18571 is a **fixed-tolerance** method. It does not use test-to-test variability. It belongs in the
  related-work list as a curve-rating method, not as a real-to-real reference.
- The grade bands commonly quoted for R (excellent / good / fair / poor) are in clause 7, which is not in the
  preview. *Not verified.* CORA's option of corridors built from the standard deviation of several test curves
  is *recalled, not verified* (manual and Gehre et al. 2009 not reachable).

### 2.3 FHWA Traffic Analysis Toolbox Volume III, 2019 update (FHWA-HOP-18-036), chapter 5

[FULL TEXT of chapter 5 via the FHWA page. Authors Wunderlich, Vasudevan and Wang are *recalled, not verified*;
the page read did not show the author list.]

- Days are clustered into travel conditions. Within a cluster the **representative day** is the real day with
  the smallest summed normalised deviation from the cluster mean profile. The guide discourages calibrating to
  an averaged synthetic day.
- **Variation envelopes** around the representative day's profile c_r(t): about-2-sigma band c_r(t) +/- 1.96
  sigma(t) and 1-sigma band c_r(t) +/- sigma(t), where sigma(t) is the standard deviation over the days of the
  cluster in each time interval.
- **Four criteria, all to be met by one run for each measure:** I at least 95 % of simulated intervals inside
  the 2-sigma band; II at least two-thirds inside the 1-sigma band, including the critical intervals;
  III bounded dynamic absolute error: mean absolute simulation-minus-representative-day error no larger than
  the mean absolute difference between the other real days and the representative day; IV bounded dynamic
  systematic error: absolute mean signed error no larger than one-third of the criterion III threshold.
- **Criterion III is exactly our rule** (sim-to-real distance no larger than mean real-to-real distance), as a
  point comparison without a confidence statement. Criterion IV adds a separate bias limit, which is a useful
  idea: unbiasedness is demanded more strictly than total error.
- Limits: no minimum number of days is given (the example has 12); the 1.96 factor assumes normality; the
  95 %, two-thirds and one-third constants are not derived; sampling uncertainty of sigma(t) is ignored.

### 2.4 Hydrology: Beven's limits of acceptability

- Beven 2006 (J. Hydrol., "A manifesto for the equifinality thesis", FULL TEXT): a model is behavioural only
  if Q_min(X,t) < M(X,t) < Q_max(X,t) for all observations, where the range is an "effective observation
  error" that allows for measurement error and for incommensurability between what is observed and what is
  simulated. Limits are to be set before the model is run. The paper records cases where every model failed
  and limits were then widened (one cited study widened them by 50 %).
- Beven, Lane, Page and co-authors 2022, part 2 (Hydrol. Process., accepted manuscript, FULL TEXT): limits for
  a given storm are derived from the **distribution of event runoff coefficients of similar past events** (similar
  input volume and antecedent flow). This is a real-to-real variability reference: the spread between
  nominally similar real events defines what a model cannot be blamed for. A timing allowance of +/- 2 hours is
  added. Result: of 100,000 parameter sets "there are no model runs that always satisfy the limits of
  acceptability"; at 95 % compliance one run survives; at 90 % compliance 498 survive but they overpredict the
  largest peaks. The authors then accept the model only for peak prediction.
- Lessons: (i) a variability-based limit applied at every time step is very strict; (ii) relaxing by
  "percentage of time steps compliant" lets the failures concentrate where it matters most; (iii) relaxing
  limits after seeing results is common, which is why pre-registration matters.
- Beven 2019 (Proc. R. Soc. A) and part 1 of the 2022 pair were not reachable. [SECONDARY]

### 2.5 Climate

- **CESM ensemble consistency test** (Baker et al. 2015, Geosci. Model Dev., FULL TEXT). A 151-member ensemble
  of one-year runs with perturbed initial conditions defines the accepted variability. A new configuration
  (new machine, compiler or code change) is run 3 times; global means of about 120 variables are standardised
  by the ensemble mean and SD and projected on the ensemble's principal components; a PC score fails if it is
  outside 2 ensemble SDs; the configuration fails if at least 3 PCs fail in at least 2 of the 3 runs. The
  parameters were tuned by simulation to a false positive rate of 0.5 %. PCA is used so that correlated
  variables do not inflate the failure count. This is the cleanest engineering example of a pass/fail rule
  built on unit-to-unit (here run-to-run) variability with a designed error rate, but the reference population
  is the model itself.
- **Model versus observations** (Santer et al. 2008, Int. J. Climatol., FULL TEXT). The paired-trends statistic
  d = (b_m - b_o)/sqrt(s{b_m}^2 + s{b_o}^2) with standard errors adjusted for autocorrelation through an
  effective sample size. The paper shows that an earlier claim of model-observation inconsistency came from
  ignoring the sampling uncertainty of the observed trend and from dividing inter-model spread by sqrt(N).
  Lesson for us: the verdict depends on which variance is in the denominator, and autocorrelated flight data
  need effective sample sizes.
- **Statistically indistinguishable ensemble** (Annan and Hargreaves 2010). Treat reality as one more draw
  from the population the models are drawn from and check its rank among them (rank histogram). [SECONDARY]
  This is the logic of the fleet-membership test in section 7.
- Gleckler et al. 2008 (performance metrics; alternative observational data sets as a measure of observational
  uncertainty) was not read. [ABSTRACT-level SECONDARY]

### 2.6 Metrology and quality engineering

- **ISO 5725**: repeatability limit r = 2.8 s_r and reproducibility limit R = 2.8 s_R; two single results are
  expected to differ by less than the limit 95 % of the time (2.8 = 1.96 x sqrt(2)). s_R^2 = s_L^2 + s_r^2
  separates between-laboratory and within-laboratory variance, which is the variance-components view we need
  (between-aircraft versus within-aircraft). [SECONDARY, third-party explainer; standard not read; the usual
  recommendation of 8 to 15 laboratories is *recalled, not verified*]
- **Gauge R&R (AIAG MSA)**: %GRR below 10 % acceptable, 10 to 30 % conditionally acceptable, above 30 % not
  acceptable. Wheeler's criticism: ratios of standard deviations do not add, so the percentages mislead; he
  prefers the intraclass correlation. [SECONDARY, search summaries]
- Relevance: both express a measurement system's error relative to unit-to-unit variation. The intraclass
  correlation (share of variance between units) tells us whether a statistic can distinguish aircraft at all.
  If the ICC of a behavioural statistic across aircraft is near zero, the real-to-real distance is all
  noise and the bar is a noise floor, not a fleet property.

### 2.7 Bioequivalence (the best-developed case)

Source: FDA, "Statistical Approaches to Establishing Bioequivalence", guidance for industry, cover date May
2026 (retrieved from the FDA media link; that an earlier draft was dated 2022 is *recalled, not verified*).
[FULL TEXT]

- **Average bioequivalence**: two one-sided tests; 90 % confidence interval of the geometric mean ratio inside
  0.80 to 1.25. Fixed margin.
- **Reference-scaled average bioequivalence (highly variable drugs)**. H0: (mu_T - mu_R)^2 / sigma_WR^2 >= theta
  against H1: < theta, with theta = (ln Delta)^2 / sigma_W0^2, Delta = 1/0.8, sigma_W0 = 0.25. Decision: the
  95 % upper confidence bound of (mu_T - mu_R)^2 - theta sigma_WR^2 must be <= 0 (Howe's approximation), **and**
  the point estimate of the ratio must lie in 0.80 to 1.25. Used only if the estimated within-subject SD of
  the reference s_WR >= 0.294; otherwise the unscaled test. A replicate design is required (the reference is
  given twice to each subject so that sigma_WR can be estimated); at least 24 subjects.
- **Narrow therapeutic index drugs**: the same scaled test with Delta = 1/0.9 and sigma_W0 = 0.10, **plus** the
  unscaled 80 to 125 % limits, **plus** a test that the upper bound of sigma_WT/sigma_WR is below 2.5. Scaling
  here tightens the limit, and the unscaled limits act as a cap.
- **Population bioequivalence** (used for in vitro data). The guidance describes the idea as comparing the
  "difference of T and R with that of the R versus R itself". The population difference ratio is
  sqrt( E(Y_T - Y_R)^2 / E(Y_R - Y_R')^2 ) = sqrt( [(mu_T - mu_R)^2 + sigma_T^2 + sigma_R^2] / (2 sigma_R^2) ),
  with a maximum allowed value of 1.25. Criterion: [(mu_T - mu_R)^2 + sigma_T^2 - sigma_R^2] / max(sigma_0^2,
  sigma_R^2) < theta_P, with sigma_0^2 = 0.01 and theta_P = 2.089. H0 is non-equivalence. Decision: the 95 %
  upper bound of the linearised quantity must be <= 0 (Howe 1974; Ting et al. 1990).
- **This is our rule, already formalised.** E(Y_T - Y_R)^2 is the squared test-to-reference distance and
  E(Y_R - Y_R')^2 the squared reference-to-reference distance. The FDA version differs from ours in four ways
  that we should copy: (1) the null is non-equivalence; (2) the limit on the ratio is above 1 (1.25), because
  a ratio of exactly 1 can never be demonstrated; (3) a variance floor sigma_0 stops the bar collapsing when
  the reference is very tight; (4) for sensitive cases a fixed cap is applied in addition.
- **EMA** (Guideline on the investigation of bioequivalence, 2010, FULL TEXT of section 4.1.10): limits widened
  to exp(+/- 0.760 s_WR) for Cmax only, capped at 69.84 to 143.19 % (the value at 50 % CV), replicate design
  required, with a point-estimate constraint and a check that the high variability is not caused by outliers.
- **Criticisms.**
  - Davit et al. 2012 (AAPS J., FULL TEXT via PMC): Endrenyi and Tothfalusi argue the mixed procedure is
    discontinuous and that consumer risk exceeds 5 % near the switching point; the point-estimate constraint
    dominates at very high variability; without it the scaled criterion is too permissive.
  - Schütz, Labes and Wolfsegger 2022 (J. Pharm. Pharm. Sci., FULL TEXT): in all implemented scaled methods the
    type I error can be inflated (a maximum of about 9 % for the EMA method near 30 % CV is reported by Labes
    and Schütz 2016 [SECONDARY]), and because the limits depend on the estimated variability, the difference
    regarded as clinically irrelevant becomes a random variable that differs between studies of the same
    reference product. Their conclusion:
    "Only average bioequivalence with fixed - widened - limits would both maintain the consumer risk" and give
    an unambiguous margin.
  - PhRMA 2000 on population and individual bioequivalence: the aggregate criterion trades mean difference
    against variance, so a larger mean shift can be offset by a smaller test variance. [ABSTRACT ONLY]

### 2.8 Biosimilar analytical similarity (margin = 1.5 sigma of reference lots)

Chow, Song and Bai 2016 (AAPS J., FULL TEXT via PMC). FDA's Tier 1 equivalence test: H0 of non-equivalence;
similarity if the 90 % confidence interval of the mean difference lies within +/- 1.5 sigma_R, with sigma_R
estimated from reference lots. Criticisms listed by the authors:

- sigma_R-hat is a random statistic but is treated as the true value; results may not be reproducible.
- Selecting less variable reference lots makes the test more likely to fail, and the reference product can
  fail against itself; by the same logic a more variable reference makes passing easier.
- Lot-to-lot and within-lot variance are not separated.
- Proposed fixes: use a confidence bound of sigma_R instead of the point estimate; use all reference lots;
  sample lots across manufacturing time.
- Tier 2 "quality range" (reference mean +/- x SD, a sufficient share of test lots inside) assumes equal means
  and variances and can disagree with Tier 1 on the same data.

The regulatory fate of the 2017 draft guidance was not verified.

### 2.9 Noise ceilings and inter-subject references in neuroscience

- Nili et al. 2014 (PLoS Comput. Biol., FULL TEXT): the noise ceiling is the expected performance of the true
  model given between-subject variability; the upper bound compares each subject with the group mean including
  that subject (biased up), the lower bound uses leave-one-subject-out (biased down).
- Feather, Khosla, Murty and Nayebi 2025 (arXiv:2502.16238, FULL TEXT). They define the set of inter-organism
  distances {M(X_i, X_j), i != j} and the set of model-organism distances {M(X_m, X_i)} and say the model
  converges in distribution if (1) under a distribution-free two-sample test "we fail to reject H0 at the
  alpha level" and (2) a location statistic shows model distances are not systematically larger. They note the
  finite-sample test is lenient, that pooling animals is used when per-animal data are thin, and that
  Spearman-Brown corrections are needed for some metrics. **This is the most explicit statement of our rule
  in another field, and it shares our weakness**: acceptance by failure to reject. It also treats pairwise
  distances as an i.i.d. sample, which they are not (each organism appears in many pairs).
- Known problems: Storrs et al. 2020 corrected an earlier claim that a model fully explained the data: the
  ceiling was not a valid bound for fitted models, and being not significantly below the lower bound did not
  justify the claim [SECONDARY]; Maier et al.
  2026 (NeurIPS) derive closed forms for four ceiling estimators and report that they underestimate the true
  ceiling in many settings [ABSTRACT ONLY]; Schütt et al. 2023 (eLife) bootstrap over both subjects and
  conditions so that inference generalises to new subjects and new stimuli [ABSTRACT ONLY].

### 2.10 Particle physics

- Kansal et al. 2023 (arXiv:2211.10295, FULL TEXT): each metric is first computed between two independent
  samples of the true distribution, "effectively estimating the null distributions of each test statistic";
  a model score is then expressed as a significance against that null, and the authors suggest requiring
  significances below 2 before adopting a fast simulator. They show that several popular metrics are biased
  with a bias that depends on sample size, so truth-versus-truth and model-versus-truth must use the same
  sample sizes.
- CaloChallenge (Krause et al., arXiv:2410.21611v2, FULL TEXT scanned): for separation powers, classifier AUCs,
  FPD/KPD and precision-recall the authors "derive baseline scores and errors with which to compare the
  submissions" from a second, independent Geant4 sample, shown as a reference band. It is used descriptively
  (models are said to reach the level of the Geant4 reference or not), not as a formal test. They note that a noisy
  metric (KPD) would wrongly declare models indistinguishable, which the sharper metrics refute.
- Note: here the "real" reference is itself a simulator, and the two reference samples come from the same
  generator, so the bar is pure sampling noise. This is the analogue of our stricter temporal bar, not of the
  aircraft-to-aircraft bar.

### 2.11 Synthetic EEG

Klein, Guetschel, Silvestri and Tangermann 2024 (arXiv:2403.18486, FULL TEXT): "Between-session variability is
reported as a baseline", computed from the two sessions of the same subject and class; generated data are
described as better or worse than that baseline per metric. One pair of sessions per subject, no test.

### 2.12 Vehicle dynamics and biomechanics

- Kutluay 2012 (TU Darmstadt dissertation, FULL TEXT scanned): accuracy criteria are defined in two steps:
  95 % confidence intervals from the experimental scatter of repeated manoeuvres, then "subjective error
  allowances are added on top of that". A simulation whose response stays inside the experimental data zone is
  called as realistic as the experiment. The scatter is run-to-run for one vehicle, not vehicle-to-vehicle.
- Rosenberger et al. 2019 (sensor-model validation): repeatability and reproducibility of real measurements
  are named as an open problem and are neglected in their first results. [FULL TEXT scanned]
- Hicks et al. 2015 (J. Biomech. Eng., first half FULL TEXT): the authors' group aims for simulated joint
  moments and moment arms "within 2 SD" of experimental values, presented as their own working standard.

### 2.13 Test-retest and inter-rater ceilings

The classical result is Spearman's attenuation: an observed correlation cannot exceed the square root of the
product of the two reliabilities, so a model's agreement with noisy data is capped by the data's own
test-retest reliability. The noise-ceiling literature above is the modern form. No separate source was read
for this; it is textbook material. *(recalled, not verified)*

### 2.14 Aerospace

- Hemsch 2002 (AIAA 2002-0842, FULL TEXT scanned): code-to-code scatter in the Drag Prediction Workshop is
  treated as reproducibility in the measurement-science sense, with running records and scatter limits to
  flag outliers. This is variability between *simulations* used to judge simulations.
- Engine simulations: the public generic engine models reviewed (C-MAPSS40k) include engine-to-engine
  variation as an input margin, and were matched to flight-test data of one instrumented engine; no acceptance
  rule based on engine-to-engine scatter was found. [FULL TEXT scanned for the C-MAPSS40k report only]
- No aerospace example was found in which aircraft-to-aircraft variation is the acceptance tolerance for a
  simulator. See sections 3 and 8.

---

## 3. Fields that use fixed tolerances

### 3.1 FAA 14 CFR Part 60 (QPS appendices)

[FULL TEXT of the eCFR text, issue of 2026-11-10; tolerance table values from the FAA consolidated PDF of 2016]

- Each objective test in Table A2A has a fixed tolerance. Example for engines: acceleration and deceleration,
  +/- 10 % T_i or +/- 0.25 s, and +/- 10 % T_t or +/- 0.25 s, where T_i is the time from throttle movement to
  10 % response of a critical engine parameter and T_t the time to 90 %.
- Stated rationale: tolerances exist because "mathematical modeling and acquisition and development of
  reference data are often inexact". They are validation tolerances, not design tolerances. Where two values
  are given the less restrictive applies. Engineering judgement is to be applied, and a test is failed only
  when results clearly fall outside the tolerance.
- If the reference is engineering-simulator data rather than flight test, the match should be within 40 % of
  the flight-test tolerance (20 % in the EASA text), because the same models generated both.
- **Aircraft-to-aircraft variation.** Validation data normally come from the manufacturer's flight-test
  aircraft with the baseline engine and are then used for all simulators of the type. Variation of data
  between tail numbers is mentioned once, in the sound-validation guidance, as a deficiency of aeroplane
  recordings to be considered when applying tolerances. It is not quantified and not used to set a tolerance.
- No derivation of any tolerance is given in the rule.

### 3.2 EASA CS-FSTD(A) Issue 2

[FULL TEXT, Easy Access Rules edition] Same structure. Proof-of-match is defined as a document showing
agreement within defined tolerances between model responses and flight-test cases at identical conditions.
The same remark on variation between tail numbers appears in the sound-validation guidance. Engineering
judgement is to be applied to all tolerances.

### 3.3 Where the tolerances came from

Padfield, Pavel, Casolaro, Roth, Hamers and Taghizad 2004 (30th European Rotorcraft Forum; GARTEUR HC-AG12;
FULL TEXT): for the first FAA helicopter simulator draft there was "no related background document to explain
the basis or rationale for the various tolerances"; they rested on experience from helicopter and fixed-wing
programmes and were then inherited by AC 120-63 and JAR-STD 1H. The authors also report from a Level D
qualification that flight-to-flight differences and measurement errors produce a scatter that makes it hard
for even a perfect model to stay within the tolerances, and that models are tuned test by test to do so. That is an argument for scatter-aware tolerances made from inside the fixed-tolerance community.
ICAO Doc 9625 and the RAeS handbook were not read.

### 3.4 Other fixed-tolerance conventions

- ISO/TS 18571 corridor widths (section 2.2).
- Hydrology and building-energy practice use fixed goodness-of-fit thresholds (for example a minimum
  Nash-Sutcliffe efficiency); Beven 2022 shows runs with efficiencies above 0.9 failing variability-based
  limits, so fixed scores and variability-based limits can disagree strongly. [FULL TEXT for that observation]
- Engine-model accuracy standards: no openly readable standard that states an accuracy tolerance for engine
  performance models, or that discusses engine-to-engine variation as a tolerance, was found. *Not verified
  either way.*

### 3.5 Answer to question 3

Fixed tolerances are justified by experience, pilot-perceptible fidelity and negotiation, not by a documented
statistical derivation. Aircraft-to-aircraft variation is acknowledged as a nuisance in the reference data.
A reviewer from this community will ask two things of a variability-based bar: what happens when the fleet is
heterogeneous, and whether the bar relates to fitness for use.

---

## 4. Equivalence and non-inferiority testing; margins estimated from data

### 4.1 Burden of proof

- Robinson and Froese 2004 (Ecol. Model. 176:349-358) and Robinson, Duursma and Marshall 2005 (Tree Physiol.
  25:903-913): with the usual null of "no difference", a validation test is more likely to pass a model when
  the test has low power. They reverse the hypotheses: the null is that the model is unacceptable (dissimilar),
  and the data must show otherwise. [ABSTRACT ONLY plus catalogue summaries]
- This is the two one-sided tests logic (Schuirmann 1987, cited in the FDA guidance) and the general framework
  of Wellek's book. [SECONDARY]
- Ling and Mahadevan 2012 (arXiv:1206.5014, FULL TEXT): a point null in model validation is almost never true
  and will be rejected with enough data; they recommend interval hypotheses (the model is within a stated
  interval of the data) and a reliability metric r = P(-epsilon < d < epsilon), both needing a threshold that
  the decision maker supplies.
- **Our current rule** ("FAIL if the one-sided 95 % lower bound of D_sim - D_rr is above zero") is a
  superiority test for the critic. Not failing is not evidence of acceptability. With one reference pair and
  wide intervals almost any simulator passes. Feather et al. 2025 have the same structure.

### 4.2 The correct hypotheses

For each statistic s, with theta_s a measure of how much farther the simulator is from a real aircraft than
real aircraft are from each other:

- H0 (simulator not acceptable): theta_s >= margin. H1 (acceptable): theta_s < margin.
- Pass only if the one-sided 95 % **upper** confidence bound of theta_s is below the margin.
- The simulator's proponent bears the burden. The type I error is the consumer's risk (accepting a bad
  simulator) and is controlled at 5 %. Power (the producer's risk) is the proponent's problem and is bought
  with more aircraft and more flights.
- A margin of exactly "no worse than real-to-real" (ratio 1, difference 0) is untestable in this direction: a
  perfect simulator has theta exactly at the boundary and passes only 5 % of the time. Every field that does
  this formally sets the limit above parity (FDA: 1.25 on the population difference ratio; 80 to 125 % on
  means).

### 4.3 A margin that is itself estimated

- **Fixed-margin versus synthesis** (FDA 2016, "Non-Inferiority Clinical Trials to Establish Effectiveness",
  FULL TEXT). Fixed margin ("95-95"): take a conservative confidence bound of the historical quantity as a
  fixed number M1, then test the new trial against it with its own 95 % interval. Synthesis: combine both
  sources in one test statistic. The guidance shows the two differ only in the standard error: SE_H + SE_N
  for 95-95 against sqrt(SE_H^2 + SE_N^2) for synthesis, and "the first formula always gives a larger standard
  error than the second". Both depend on the **constancy assumption** (the historical effect still holds in
  the new setting); the guidance recommends discounting the margin when constancy is doubtful.
- Mapping to our case: D_rr is the "historical" quantity. Fixed margin = use a conservative (lower) confidence
  bound of D_rr as the bar. Synthesis = bootstrap numerator and denominator jointly. Constancy = the claim
  that the aircraft pairs used for the bar are exchangeable with the aircraft the simulator is compared to
  (same type, engine standard, mission mix, recorder, period).
- **Reference-scaled designs** estimate the margin (sigma_WR) inside the same study and handle it by testing a
  linearised criterion whose confidence bound includes the uncertainty of the variance (Howe). Even so the
  type I error is not exactly controlled (section 2.7).
- **Campbell and Gustafson** (arXiv:1807.03413, FULL TEXT scanned): an equivalence test does not require the
  margin to be pre-specified; what it requires is that the margin be independent of the data used in the
  test. A margin chosen after seeing, or computed from, the same data inflates what they call the pseudo type
  I error. For us: the real aircraft that define the bar and the real aircraft the simulator is compared to
  overlap, so the two are correlated; either split the fleet, or resample jointly so the correlation is in
  the interval.
- **Chow et al. 2016**: treating an estimated sigma_R as known makes the outcome depend on which reference
  lots happened to be drawn; use a confidence bound.

### 4.4 Several statistics at once

Berger and Hsu 1996 (Statistical Science) is the standard reference for the intersection-union test: when the
claim is "all of the criteria hold", each component can be tested at level alpha with no multiplicity
adjustment and the overall type I error is at most alpha. [SECONDARY] The cost is power, which falls roughly
as the product of the component powers. Conversely a claim of "the simulator fails somewhere" is a union
claim and does need a multiplicity correction.

---

## 5. Known pitfalls of variability-based thresholds

1. **A noisier or more heterogeneous reference makes passing easier.** The bar grows with reference
   variability. Evidence: Chow 2016 (less variable lots => harder to pass, and the reverse); the scaled
   bioequivalence debate and the reason for the point-estimate constraint and the EMA cap; PhRMA's
   mean-variance trade-off. Controls used elsewhere: a fixed cap in addition to the scaled limit (EMA; FDA
   narrow-therapeutic-index rule), a point-estimate constraint (FDA), a check that high variability is not
   driven by outliers (EMA), separate limits on bias (FHWA criterion IV).
2. **A very quiet reference makes passing impossible.** FDA uses a floor, max(sigma_0^2, sigma_R^2). Beven
   2022 shows a variability-based limit rejecting every one of 100,000 model runs.
3. **Thresholds from few units.** With one pair the bar has no estimable uncertainty. With K units the
   standard deviation between units is known only within wide factors (90 % interval of sigma/s: 0.65 to 2.37
   for K = 5; 0.73 to 1.65 for K = 10; 0.79 to 1.37 for K = 20; 0.83 to 1.28 for K = 30; computed from the
   chi-square distribution). Sandia's answer is tolerance intervals; Chow's is a confidence bound on sigma_R.
   The biofidelity scores ignore this entirely.
4. **Pairs are not independent.** K aircraft give K(K-1)/2 distances but only about K-1 independent pieces of
   information; each aircraft appears in K-1 pairs. Treating pairs as a sample (as in Feather et al.'s
   two-sample test) overstates precision. Resample aircraft, not pairs. The dyadic-data literature (for
   example Aronow, Samii and Assenova 2015, *recalled, not verified*) gives cluster-robust variances.
5. **Confounding of unit with time or condition.** Two aircraft also differ in dates, routes, seasons, crews,
   payloads, engine age and recorder configuration. The between-aircraft distance then mixes a true unit
   effect with a condition effect, and usually overstates the unit effect, which loosens the bar. ISO 5725's
   variance components and the biosimilar lot-to-lot versus within-lot criticism are the same issue. Controls:
   match or stratify on regime and period; estimate the within-aircraft temporal component separately (our
   stricter temporal bar); report an intraclass correlation.
6. **Estimator bias that depends on sample size.** Many distances between finite samples are biased upward
   and the bias shrinks with n (Kansal 2023). If D_rr is computed from fewer flights than D_sim, or the
   simulator supplies unlimited data, the comparison is unfair in one direction or the other. Use equal
   sample sizes per unit, or unbiased estimators, or subtract a split-half noise floor.
7. **Autocorrelation.** Within-flight samples are strongly autocorrelated; bootstrap by flight or block, and
   use effective sample sizes (Santer 2008 found a fourfold change in a standard error).
8. **Acceptance by failure to reject.** Section 4. Also Storrs 2020 on "not significantly below the ceiling".
9. **Consistent is not adequate.** Oberkampf and Barone; Romero. A simulator can sit inside fleet variability
   and still be unfit for a use that depends on a feature all real aircraft share. Fitness for use needs its
   own evidence.
10. **Multiple statistics.** Conjunctive pass rules are conservative and lose power quickly; ad hoc
    relaxations ("pass 8 of 10", "95 % of time steps") let failures concentrate where they matter (Beven
    2022). CESM-ECT handles correlation between statistics by testing principal components and tuning the
    rule to a designed false positive rate by simulation.
11. **Tuning the bar after the fact.** Widening limits when everything fails is documented in hydrology.
    Pre-registration of the margin, the reference set and the statistics is the defence.
12. **The reference may itself be a model or the same generator** (CaloChallenge, CESM-ECT). Then the bar is
    sampling noise only and says nothing about unit-to-unit differences. State which variance the bar holds.

---

## 6. NASA-STD-7009B

Source: NASA-STD-7009B, "Standard for Models and Simulations", approved 2024-03-05, superseding 7009A with
Change 1. [FULL TEXT, 88 pages, from standards.nasa.gov] Earlier versions also read: NASA-STD-7009 (2008
baseline) and NASA-STD-7009A (2016). [FULL TEXT for the passages cited]

### 6.1 How credibility is assessed in revision B

- Credibility is defined as the quality to elicit belief or trust in M&S results. The standard says neither
  M&S capability nor results credibility can be assessed directly; instead key factors are assessed.
- Revision B **splits the old single assessment in two** (document history log and Appendix E.2):
  - **M&S capability assessment**, made at the end of development, requirement [M&S 48], five factors:
    M&S Data Pedigree; M&S Verification; M&S Validation; M&S Development Technical Review; M&S Development
    Process/Product Management.
  - **M&S results assessment**, made at use, requirement [M&S 31], six factors: M&S Use Assessment; M&S Input
    Pedigree; M&S Uncertainty Characterization; M&S Results Robustness; M&S Use/Analysis Technical Review;
    M&S Use Process/Product Management.
- Each factor has level definitions; Appendix E illustrates them with ordinal labels 0 to 4, from "insufficient
  evidence" to the most rigorous evidence. The assessment is a discrete step function with no partial credit;
  where a level lists several conditions, all must be met. The labels may be adapted by a programme.
- **No roll-up.** Appendix E.2: comparison between or "combining of factor assessments and thresholds is not
  intended and should be avoided".
- **No required level.** Section 4.3.6: the standard levies no requirement on what levels to achieve, only
  that they be determined and reported. Thresholds are set by the programme per factor ([M&S 43e]) and the
  report must show achieved level against threshold for each factor ([M&S 50], [M&S 35]). Suggested displays
  are bar charts and spider plots of all factors. A risk assessment is also required ([M&S 49]).
- Appendix E is headed as guidance, but the requirements that reference its factors are "shall" statements.

### 6.2 The Validation factor (Table 9)

- Level 0: insufficient evidence.
- Level 1: conceptual validation only.
- Level 2: results compare favourably with measurements from a **representative system** (or a higher-fidelity
  M&S meeting Level 2); validation points lie within the domain of operation of the real-world system;
  favourable comparison for at least some of the important response quantities.
- Level 3: favourable comparison with measurements on the real-world system in a representative environment;
  validation points significantly span the domain; all important response quantities.
- Level 4: the real-world system in its operating environment; points completely span the domain; all response
  quantities.
- No level above 1 unless Level 1 is satisfied. "Favorable comparison" must be defined by the project's own
  recorded criteria ([M&S 43b]).

### 6.3 History, which explains the phrase "Level 2"

- 2008 baseline: eight factors, each 0 to 4, and a single summary score "determined by the minimum of the
  eight factor scores" (with weighted sub-factors). A whole-model level existed then.
- 7009A (2016): "only individual factor assessments are reported without any attempt at aggregation".
- 7009B (2024): two assessments, eleven factors, combining to be avoided.

### 6.4 How published work reports it

- Babula et al. 2009 (AIAA 2009-1011; NASA authors, FULL TEXT scanned): describes the eight-factor scale, the
  weighted sub-factor roll-up and the minimum rule, and names bar charts and radar plots as reporting formats
  for the factor scores.
- Werner, Humphreys and Mulugeta 2014 (NASA Digital Astronaut Project poster on the ARED exercise-device
  model, FULL TEXT scanned): a table of per-factor scores against per-factor thresholds, plus a weighted
  overall credibility score compared with a weighted overall threshold. That overall number is the practice
  later revisions removed.
- No published example applying revision B's eleven-factor structure was located in this session.
- NASA-HDBK-7009B (listed with a 2026 date) was not read.

### 6.5 Answer to question 6, and a conflict to report

"Level 2" for a whole model is **not meaningful under revision B** (nor under A). It is meaningful only for a
named factor. The project's standing phrase "credibility ceiling: NASA-STD-7009B Level 2 against proxy data"
should be reworded, for example:

> "On the M&S Validation factor of the NASA-STD-7009B capability assessment (Appendix E, Table 9) the evidence
> can reach at most Level 2, because the referent is a representative system (another aircraft type's recorder
> data), not the real-world system. Levels for the other ten factors are reported separately."

A paper citing 7009B should show all eleven factor levels (or say which were not assessed), state the
project-set thresholds, and state the validation acceptance criteria required by [M&S 43b]. This rewording is
a change to project wording and is flagged here for the coordinator; it is not resolved in this note.

---

## 7. Recommended decision rule

### 7.1 Notation

- K real aircraft of one type (units), each with n_f flights after regime matching.
- D_s(a, b): distance between units a and b on behavioural statistic s, computed with the same number of
  flights and the same regime mix for every pair.
- Sim: the simulator, run for the same number of flights and regime mix as a real unit, ideally as several
  simulated tails so that it has its own unit-to-unit spread.
- mu_SR = E[D_s(Sim, R)], mu_RR = E[D_s(R, R')] for distinct real aircraft R, R' from the fleet.
- theta_s = mu_SR / mu_RR (work on the log scale).

### 7.2 The rule (per statistic)

Three outcomes, with both error directions stated.

- **PASS**: the one-sided 95 % upper confidence bound of theta_s is below the margin rho_0.
  Null hypothesis H0: theta_s >= rho_0 (simulator not acceptable). Burden of proof on the simulator.
- **FAIL**: the one-sided 95 % lower confidence bound of theta_s is above 1. This is the present rule, kept as
  the fail criterion.
- **INCONCLUSIVE**: otherwise. Report the interval. Do not report inconclusive as pass.

Supporting definitions:

1. **Margin rho_0, pre-registered.** Default proposal rho_0 = 1.25, by analogy with the FDA population
   difference ratio limit [TRANSFER: FDA bioequivalence guidance; the number has no aerospace justification and
   must be labelled as a convention]. A use-based margin is preferable when available: choose rho_0 as the
   largest ratio at which the downstream-fitness test (B9) still meets its own requirement.
2. **Bar defined on the mean, estimated from all pairs, with resampling by aircraft.** mu_RR-hat is the mean
   of all K(K-1)/2 pairwise distances (a U-statistic). mu_SR-hat is the mean of the K simulator-to-aircraft
   distances. Confidence bounds come from a two-level bootstrap: resample aircraft with replacement, then
   flights within aircraft (blocks, to respect autocorrelation); recompute numerator and denominator in each
   replicate so their correlation is carried (the "synthesis" approach). Never resample pairs.
3. **Floor.** Replace mu_RR by max(mu_RR, mu_0), where mu_0 is the within-aircraft split-half distance at the
   same n_f (the noise floor). This prevents an impossibly tight bar and makes explicit when the
   aircraft-to-aircraft bar is not distinguishable from sampling noise.
4. **Cap.** In addition require mu_SR-hat <= C_s, a fixed limit set from intended use or from a pre-registered
   multiple of the temporal (same-aircraft, different-period) distance. This blocks the "heterogeneous
   reference" route to passing. It is the analogue of the FDA point-estimate constraint and the EMA cap.
5. **Bias reported separately** where the statistic has a sign (FHWA criterion IV): mean signed error no
   larger than a stated fraction of the bar.
6. **Stricter level.** The same test with mu_RR replaced by the within-aircraft temporal distance mu_TT
   (two periods of the same aircraft, averaged over aircraft). Report the variance decomposition between
   aircraft / within aircraft over time / sampling, and the intraclass correlation of each statistic.
7. **Across statistics.** For the claim "passes the battery": intersection-union, every statistic tested at
   5 % with no adjustment; state the joint power. For any claim "fails on statistic s": Holm adjustment over
   the family. Alternatively project correlated statistics on principal components and tune the joint rule
   to a designed false positive rate by simulation from real-versus-real resamples (CESM-ECT pattern).

### 7.3 A second, complementary test when K is large enough: fleet membership

Question: does the simulator look like one more aircraft of the fleet?

- Pool the simulator with the K real aircraft. For each of the K + 1 units compute its mean distance to the
  other K units, d_i.
- Under the null that the simulator is exchangeable with the real aircraft, the rank of d_Sim is uniform.
  p = (number of units with d_i >= d_Sim) / (K + 1). The simulator is flagged if p <= alpha.
- This is the "statistically indistinguishable" paradigm (Annan and Hargreaves) and, in parametric form, the
  single-case test of Crawford and Howell 1998 (t = (x_case - mean) / (s sqrt((K + 1)/K)), K - 1 degrees of
  freedom) [SECONDARY]. The parametric version is equivalent to asking whether the simulator falls inside the
  prediction interval for a new aircraft.
- It is a consistency test (acceptance by failure to reject), so it can only support a FAIL or a "not
  distinguishable with K units" statement. It must not replace the non-inferiority test.

### 7.4 How many aircraft

All numbers below are computed in this session from standard formulas [MEASURED by calculation; formulas from
Wilks-type order statistics, the non-central t and the chi-square distribution].

| Purpose | Requirement | K needed |
|---|---|---|
| Rank (fleet-membership) test can reach p <= 0.05 at all | 1/(K+1) <= 0.05 | 19 |
| Same at p <= 0.10 | 1/(K+1) <= 0.10 | 9 |
| Distribution-free upper bound covering 95 % of aircraft with 95 % confidence | 0.95^K <= 0.05 | 59 |
| Covering 90 % with 95 % confidence | 0.90^K <= 0.05 | 29 |
| Covering 90 % with 90 % confidence | | 22 |
| Covering 80 % with 90 % confidence | | 11 |
| Normal-theory one-sided 95 %/95 % tolerance factor (multiples of s; 1.645 for infinite K) | | 4.20 at K = 5; 2.91 at K = 10; 2.40 at K = 20; 2.22 at K = 30 |
| Prediction-interval (single-case) multiplier t(0.95, K-1) sqrt(1 + 1/K) | | 2.34 at K = 5; 1.92 at K = 10; 1.77 at K = 20 |
| Between-aircraft SD known within a factor (90 % interval of sigma/s) | | 0.65 to 2.37 at K = 5; 0.73 to 1.65 at K = 10; 0.79 to 1.37 at K = 20 |

For the non-inferiority test on the ratio, a planning approximation (my derivation, to be checked by
simulation before pre-registration; [ASSUMPTION]): if the standard error of log theta-hat is about c / sqrt(K),
where c is the between-aircraft coefficient of variation of the per-aircraft contribution to the log ratio,
then for a truly equivalent simulator (theta = 1), one-sided alpha = 0.05 and power 0.80,

  K ~ ( 2.49 c / ln rho_0 )^2 .

With rho_0 = 1.25: K ~ 5 for c = 0.2, K ~ 11 for c = 0.3, K ~ 31 for c = 0.5. With rho_0 = 1.5 and c = 0.5:
K ~ 9. c must be measured in a pilot on data not used for the confirmatory test.

Practical reading:

- **Fewer than about 8 aircraft**: no fleet-level inferential claim is defensible. Report mu_SR, mu_RR and the
  ratio with an aircraft-level bootstrap interval, call the result descriptive (as CaloChallenge and Klein
  do), and state that the bar's own uncertainty is large. With one pair, say so in those words.
- **About 10 to 20 aircraft**: the non-inferiority ratio test is feasible for statistics with moderate
  between-aircraft variation; the rank test works at alpha = 0.10 only.
- **20 or more**: both tests at alpha = 0.05. Distribution-free tolerance statements need about 30 to 60.
- More flights per aircraft reduce the noise floor and the sampling part of every distance, but do not
  substitute for more aircraft when the claim is about the fleet.

### 7.5 Why the mean and not a quantile or tolerance bound for the primary bar

- Mean pairwise distance (chosen): matches the question "is the simulator as close to a real aircraft as real
  aircraft are to each other, on average"; has the bioequivalence precedent; is the most stable with few
  units. Weakness: a simulator that equals the fleet average passes while being unlike any single aircraft in
  spread; counter this by simulating several tails and comparing sim-to-sim spread with real-to-real spread
  (the sigma_T versus sigma_R term in population bioequivalence).
- Upper quantile or tolerance bound of real-to-real distances: answers "is the simulator within the range of
  the fleet". It is more lenient in level (the bar is the worst plausible real pair), it is the most sensitive
  to outlying or heterogeneous aircraft, and it needs many units (table above). Use it for the secondary,
  membership-type statement only.
- Variance-component bar (between-aircraft SD from a mixed model): the right tool when the statistic is a
  scalar per flight. Then the whole problem reduces to the FDA population or reference-scaled criterion with
  closed-form (Howe) bounds, and the intraclass correlation is available directly. Prefer it to the
  distance-ratio bootstrap wherever the statistic allows.

### 7.6 Alternatives and what would change the recommendation

- **A use-derived fixed tolerance exists** (for example a detection or ranking requirement downstream): make
  that the acceptance criterion, as the V&V frameworks require, and report the real-to-real ratio as context
  (a noise ceiling). This would be the stronger paper.
- **Reference aircraft are heterogeneous** (different engine standards, ages, operators): stratify, or model
  covariates, and define the bar within strata; otherwise pitfall 1 applies.
- **Statistics dominated by sampling noise** (intraclass correlation near zero): the aircraft-to-aircraft bar
  is not meaningful; use the temporal or split-half bar and say that the statistic does not resolve aircraft.
- **Very few aircraft cannot be increased**: use the fixed-margin approach with a conservative bar (the lower
  confidence bound of mu_RR from an aircraft-level bootstrap), accept low power, and present the result at
  the descriptive level.
- **A Bayesian hierarchical model** with aircraft random effects gives the posterior probability that the
  simulator's effect lies inside the central part of the fleet distribution, and handles small K more
  honestly through the prior on the between-aircraft variance. It needs a prior that reviewers accept.
- **If simulation of the test's operating characteristics shows type I error above 5 %** near the floor or
  cap switches (as happened in bioequivalence), adjust alpha downward by simulation or drop the switch in
  favour of a fixed widened margin (the Schütz et al. conclusion).

---

## 8. Novelty verdict

**PARTLY DONE.** The principle "tolerance = variability between real units" is established in several fields;
its use as a formal acceptance test for a simulator of recorded vehicle or aircraft sensor data was not found.

Closest prior art, in order of closeness:

1. **NHTSA Biofidelity Ranking System** (Rhule et al. 2002 onward). Recorded crash-test sensor channels
   (forces, accelerations, deflections); the tolerance is the standard deviation across human subjects; applied
   to physical dummies and also to finite-element human-body and dummy **simulation** models (ESV paper
   23-0288). Differences from ours: the units are people, the reference is the mean response plus SD, the
   thresholds are conventions, and there is no inferential statement.
2. **Kutluay 2012 / Kutluay and Winner** (vehicle lateral dynamics simulation). Acceptance band from the 95 %
   scatter of repeated runs of the real vehicle plus a subjective allowance. Run-to-run, one vehicle; no
   vehicle-to-vehicle component; no test with stated error rates.
3. **FHWA 2019** criterion III. Simulation error no larger than the mean day-to-day difference of field data.
   The same inequality as ours, for traffic sensor time series, as a point comparison.
4. **FDA population bioequivalence.** The exact statistical formulation (test-to-reference versus
   reference-to-reference, non-equivalence null, upper confidence bound, floor), in a different domain.
5. **Feather et al. 2025** (NeuroAI Turing test). Formal definition with inter-organism versus model-organism
   distance sets; acceptance by failure to reject.
6. **CESM-ECT** (Baker et al. 2015). Pass/fail with a designed false positive rate, reference population from
   the model itself.
7. **Kansal 2023, CaloChallenge 2024, Klein 2024.** Real-versus-real scores as null or baseline for
   generative models; descriptive.

Not found: flight-simulator qualification, engine-model validation or synthetic flight-data papers that use
aircraft-to-aircraft (or engine-to-engine) distance as the acceptance bar. Part 60 and CS-FSTD(A) use fixed
tolerances and treat tail-to-tail variation as a data deficiency.

What appears to be new in our planned contribution, stated narrowly:

- applying the real-to-real reference to flight-recorder engine data from several aircraft of one type;
- estimating the bar from many aircraft pairs with aircraft-level resampling, rather than one pair or an SD
  treated as known;
- stating the acceptance rule as a non-inferiority test with a pre-registered margin, floor and cap, with a
  two-level bar (between aircraft and within aircraft over time).

Defensible wording:

- "We **adapt** the real-to-real reference used in biofidelity rating, bioequivalence testing and
  noise-ceiling analysis to flight-recorder data."
- "We **extend** it from a descriptive baseline to a reference-scaled non-inferiority test with
  aircraft-level resampling."
- "**To our knowledge**, this criterion has not previously been applied to simulators of aircraft engine
  sensor data." Keep "to our knowledge"; the search was broad but not exhaustive (see the search limitation at
  the top).
- Avoid: "novel validation paradigm", "first real-versus-real validation", "we introduce the real-to-real
  bar".
- Add a limitation sentence: consistency with fleet variability is not by itself adequacy for use
  (Oberkampf and Barone), and the margin rho_0 is a convention unless derived from the downstream requirement.

---

## 9. References with reading depth

Standards and guidance

- NASA. NASA-STD-7009B, Standard for Models and Simulations. Approved 2024-03-05.
  https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf FULL TEXT.
- NASA. NASA-STD-7009A (2016) and NASA-STD-7009 (2008 baseline), historical copies on standards.nasa.gov.
  FULL TEXT for the credibility-assessment and roll-up passages.
- FAA. 14 CFR Part 60, Flight Simulation Training Device Initial and Continuing Qualification and Use,
  Appendix A (eCFR issue 2026-11-10, https://www.ecfr.gov/current/title-14/part-60); FAA NSP consolidated PDF
  (2016) for Table A2A values. FULL TEXT (searched; tables read for engine tests only).
- EASA. CS-FSTD(A) Issue 2, Easy Access Rules edition. https://www.easa.europa.eu/en/downloads/116597/en
  FULL TEXT (searched).
- FDA. Statistical Approaches to Establishing Bioequivalence, Guidance for Industry, cover date May 2026.
  https://www.fda.gov/media/163638/download FULL TEXT (sections II to III and appendix references).
- FDA. Non-Inferiority Clinical Trials to Establish Effectiveness, Guidance for Industry, November 2016.
  https://www.fda.gov/media/78504/download FULL TEXT (sections on margins, fixed-margin and synthesis).
- FDA. Assessing the Credibility of Computational Modeling and Simulation in Medical Device Submissions, 2023.
  https://www.fda.gov/media/154985/download FULL TEXT (searched).
- EMA. Guideline on the Investigation of Bioequivalence, CPMP/EWP/QWP/1401/98 Rev. 1, 2010. FULL TEXT (4.1.10).
- ISO/DTS 18571 (final draft 2023), Road vehicles: objective rating metric for non-ambiguous signals. Preview
  pages from the iTeh sample. FULL TEXT of clauses up to 6.3 only; clause 7 not seen.
- FHWA. Traffic Analysis Toolbox Volume III: Guidelines for Applying Traffic Microsimulation Modeling
  Software, 2019 update, FHWA-HOP-18-036, chapter 5.
  https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter5.htm FULL TEXT of chapter 5 (through a page
  reader; equations paraphrased).
- ASME V&V 20-2009. Contents page only. https://www.asme.org/getmedia/692ee706-d396-49fd-b62c-d8e3de655a27/21356.pdf
  ABSTRACT ONLY (contents).

Validation frameworks

- Oberkampf, W. L., Barone, M. F. 2005. Measures of Agreement Between Computation and Experiment: Validation
  Metrics. SAND2005-4302. https://www.osti.gov/servlets/purl/876365 FULL TEXT. (Journal version: J. Comput.
  Phys. 217, 2006, doi:10.1016/j.jcp.2006.03.037, not read.)
- Ferson, S., Oberkampf, W. L., Ginzburg, L. 2008. Model validation and predictive capability for the thermal
  challenge problem. Comput. Methods Appl. Mech. Eng. 197:2408-2430. doi:10.1016/j.cma.2007.07.030 ABSTRACT ONLY.
- Ferson, S., Oberkampf, W. L., Ginzburg, L. 2008. Validation of imprecise probability models. REC 2008.
  https://www.rec.ce.gatech.edu/rec2008/documents/REC08_Paper_Ferson_000.pdf FULL TEXT (scanned).
- Oberkampf, W. L., Ferson, S. 2007. Model Validation under Both Aleatory and Epistemic Uncertainty.
  SAND2007-7612C. https://www.osti.gov/servlets/purl/1146321 FULL TEXT (slides).
- Roy, C. J., Oberkampf, W. L. 2011. A comprehensive framework for verification, validation, and uncertainty
  quantification in scientific computing. Comput. Methods Appl. Mech. Eng. 200:2131-2144.
  doi:10.1016/j.cma.2011.03.016 ABSTRACT ONLY.
- Romero, V. 2016. Perspectives from Applied Model Verification and Validation. SAND2016-0979PE.
  https://www.osti.gov/servlets/purl/1343249 FULL TEXT (slides).
- Ling, Y., Mahadevan, S. 2012. Quantitative model validation techniques: new insights. arXiv:1206.5014.
  FULL TEXT (scanned).
- Oberkampf, W. L., Roy, C. J. 2010. Verification and Validation in Scientific Computing. Cambridge University
  Press. Not read. SECONDARY.

Fields using real-unit variability

- Rhule, H. H., Maltese, M. R., Donnelly, B. R., Eppinger, R. H., Brunner, J. K., Bolte, J. H. 2002.
  Development of a new biofidelity ranking system for anthropomorphic test devices. Stapp Car Crash J.
  46:477-512. doi:10.4271/2002-22-0024 ABSTRACT ONLY (PubMed 17096239).
- Rhule, H., Stricklin, J., Moorhouse, K., Donnelly, B. 2018. Improvements to NHTSA's Biofidelity Ranking
  System and application to the evaluation of the THOR 5th female dummy. IRCOBI IRC-18-12.
  http://www.ircobi.org/wordpress/downloads/irc18/pdf-files/12.pdf FULL TEXT.
- Autonomous Vehicle Occupant Safety Consortium. 2023. Investigation of the biofidelity of human body models
  and ATD models in sled test conditions. ESV paper 23-0288.
  https://index.mirasmart.com/27esv/PDFfiles/27ESV-000288.pdf FULL TEXT (methods and results tables).
- Beven, K. 2006. A manifesto for the equifinality thesis. J. Hydrol. 320:18-36. Author copy at
  https://mechanism.ucsd.edu/bill/ModelsAndPrediction/papers/beven.ManifestoJH.pdf FULL TEXT (sections 7-8).
- Beven, K., Lane, S., Page, T., Hankin, B., and co-authors. 2022. On (in)validating environmental models.
  2. Implementation of a Turing-like test to modelling hydrological processes. Hydrol. Process.
  doi:10.1002/hyp.14703 (accepted manuscript, Lancaster eprints). FULL TEXT.
- Baker, A. H., et al. 2015. A new ensemble-based consistency test for the Community Earth System Model
  (pyCECT v1.0). Geosci. Model Dev. 8:2829-2840. doi:10.5194/gmd-8-2829-2015 FULL TEXT.
- Santer, B. D., et al. 2008. Consistency of modelled and observed temperature trends in the tropical
  troposphere. Int. J. Climatol. 28:1703-1722. doi:10.1002/joc.1756 FULL TEXT (sections 3-4).
- Annan, J. D., Hargreaves, J. C. 2010. Reliability of the CMIP3 ensemble. Geophys. Res. Lett. 37:L02703.
  SECONDARY.
- Davit, B. M., et al. 2012. Implementation of a reference-scaled average bioequivalence approach for highly
  variable generic drug products by the US FDA. AAPS J. 14:915-924. PMC3475857. FULL TEXT (through a page
  reader; equations were images).
- Schütz, H., Labes, D., Wolfsegger, M. J. 2022. Critical remarks on reference-scaled average bioequivalence.
  J. Pharm. Pharm. Sci. 25:285-296. FULL TEXT (scanned).
- Chow, S.-C., Song, F., Bai, H. 2016. Analytical similarity assessment in biosimilar studies. AAPS J.
  18:670-677. PMC5256601. FULL TEXT (through a page reader).
- PhRMA perspective on population and individual bioequivalence. 2000. PubMed 10868305. ABSTRACT ONLY.
- Nili, H., et al. 2014. A toolbox for representational similarity analysis. PLoS Comput. Biol. 10:e1003553.
  FULL TEXT (noise-ceiling section).
- Feather, J., Khosla, M., Murty, N. A. R., Nayebi, A. 2025. Brain-model evaluations need the NeuroAI Turing
  Test. arXiv:2502.16238. FULL TEXT (sections 3, 5-6 and appendix A).
- Storrs, K. R., Khaligh-Razavi, S.-M., Kriegeskorte, N. 2020. Noise ceiling on the crossvalidated performance
  of reweighted models of representational dissimilarity. bioRxiv 2020.03.23.003046. SECONDARY.
- Maier, A., Gruaz, L., Schrimpf, M., Brea, J. 2026. Accuracy of noise ceiling estimators for brain scores.
  NeurIPS 2026 poster page. ABSTRACT ONLY.
- Schütt, H. H., Kipnis, A. D., Diedrichsen, J., Kriegeskorte, N. 2023. Statistical inference on
  representational geometries. eLife; arXiv:2112.09200. ABSTRACT ONLY.
- Kansal, R., et al. 2023. Evaluating generative models in high energy physics. Phys. Rev. D;
  arXiv:2211.10295. FULL TEXT.
- Krause, C., et al. 2024/2025. CaloChallenge 2022: a community challenge for fast calorimeter simulation.
  arXiv:2410.21611v2. FULL TEXT (metrics and results sections searched; 190+ pages, not read end to end).
- Klein, G., Guetschel, P., Silvestri, G., Tangermann, M. 2024. Synthesizing EEG signals from event-related
  potential paradigms with conditional diffusion models. arXiv:2403.18486. FULL TEXT.
- Kutluay, E. 2012. Development and Demonstration of a Validation Methodology for Vehicle Lateral Dynamics
  Simulation Models. Dissertation, TU Darmstadt. FULL TEXT (searched; sections on accuracy criteria read).
- Rosenberger, P., et al. 2019. Towards a generally accepted validation methodology for sensor models.
  Graz Symposium Virtual Vehicle. FULL TEXT (searched).
- Hicks, J. L., Uchida, T. K., Seth, A., Rajagopal, A., Delp, S. L. 2015. Is my model good enough? J. Biomech.
  Eng. 137:020905. PMC4321112. FULL TEXT of sections 1 to 3.5 only.
- Hemsch, M. J. 2002. Statistical analysis of CFD solutions from the Drag Prediction Workshop. AIAA 2002-0842.
  NTRS 20030001035. FULL TEXT (searched).
- Padfield, G. D., Pavel, M., Casolaro, D., Roth, G., Hamers, M., Taghizad, A. 2004. Validation criteria for
  helicopter real-time simulation models: sketches from the work of GARTEUR HC-AG12. 30th European Rotorcraft
  Forum. FULL TEXT (sections 2-3).

Equivalence testing and margins

- Robinson, A. P., Froese, R. E. 2004. Model validation using equivalence tests. Ecol. Model. 176:349-358.
  doi:10.1016/j.ecolmodel.2004.01.013 ABSTRACT ONLY.
- Robinson, A. P., Duursma, R. A., Marshall, J. D. 2005. A regression-based equivalence test for model
  validation: shifting the burden of proof. Tree Physiol. 25:903-913. doi:10.1093/treephys/25.7.903
  ABSTRACT ONLY.
- Campbell, H., Gustafson, P. 2018/2021. What to make of equivalence testing with a post-specified margin?
  Meta-Psychology; arXiv:1807.03413. FULL TEXT (searched).
- Berger, R. L., Hsu, J. C. 1996. Bioequivalence trials, intersection-union tests and equivalence confidence
  sets. Statist. Sci. 11:283-319. SECONDARY.
- Wellek, S. 2010. Testing Statistical Hypotheses of Equivalence and Noninferiority, 2nd ed. SECONDARY.
- Lakens, D. 2017. Equivalence tests: a practical primer. Soc. Psychol. Personal. Sci. 8:355-362. SECONDARY.
- Crawford, J. R., Howell, D. C. 1998. Comparing an individual's test score against norms derived from small
  samples. Clin. Neuropsychol. 12:482-486. SECONDARY.

NASA credibility reporting

- Babula, M., et al. 2009. NASA Standard for Models and Simulations: Credibility Assessment Scale. AIAA
  2009-1011. NTRS 20090005963. FULL TEXT (searched).
- Werner, C. R., Humphreys, B. T., Mulugeta, L. 2014. Verification, validation and credibility assessment of a
  computational model of the Advanced Resistive Exercise Device. NTRS 20140011878. FULL TEXT (poster).

---

## 10. Could not access / not verified

Not reachable (paywall, bot block or missing file); statements about them above are from abstracts or
secondary descriptions:

- Rhule et al. 2002 full text (SAE); Rhule et al. 2009 (ESV 09-0563) and 2013 (ESV 13-0138): NHTSA server
  refused automated access. Number of cadavers per test condition not verified.
- ISO/TS 18571:2024 clause 7 (meaning of the overall rating, grade bands); ISO/TR 16250; Barbat et al. 2013
  (ESV 13-0448); Gehre, Gades and Wernicke 2009 (ESV 09-0407); the CORA user manual. Whether CORA offers
  corridors based on the standard deviation of test curves is not verified.
- Oberkampf and Roy 2010 (book); Ferson, Oberkampf and Ginzburg 2008 CMAME full text; Roy and Oberkampf 2011
  full text; Oberkampf and Trucano 2008.
- ASME V&V 10-2019, V&V 10.1-2012, V&V 20-2009 body text, V&V 40-2018. The V&V 20 formulas quoted are recalled.
- Robinson and Froese 2004 and Robinson et al. 2005 full texts; Wellek 2010; Berger and Hsu 1996; Lakens 2017;
  Schuirmann 1987; Howe 1974; Wilks 1941; Crawford and Howell 1998 (all cited from secondary descriptions or
  standard knowledge).
- Beven 2019 (Proc. R. Soc. A, doi:10.1098/rspa.2018.0862); Beven and Lane 2022 part 1 (doi:10.1002/hyp.14704).
- Gleckler, Taylor and Doutriaux 2008; Annan and Hargreaves 2010; IPCC AR6 chapter 3 evaluation practice.
- ISO 5725 parts 1, 2 and 6 (number of laboratories, critical difference); AIAG MSA manual (number of parts
  and appraisers, number of distinct categories).
- FDA 2001 bioequivalence guidance; FDA 2017 draft and 2019 guidance on biosimilar analytical assessment
  (status of the 1.5 sigma rule); Labes and Schütz 2016; Endrenyi and Tothfalusi papers.
- Hicks et al. 2015 sections after 3.5; Morrison et al. 2019 (V&V 40 example, PMC blocked).
- ICAO Doc 9625; RAeS Aeroplane Flight Simulator Evaluation Handbook; GARTEUR HC-AG12 final report; FAA NSP
  bulletin on the 20 %/40 % engineering-simulator guideline; National Research Council appendix on simulator
  validation.
- Any SAE or other standard that states an accuracy tolerance for engine performance models: none located.
- NASA-HDBK-7009B (2026); published applications of the revision B eleven-factor assessment: none located.
- Storrs et al. 2020, Maier et al. 2026 and Schütt et al. 2023 full texts.
- Riedmaier et al. 2021 (survey of validation and uncertainty methods for vehicle simulation); Donà and Ciuffo
  2022 (survey of virtual-testing validation); Polach and Evans (DynoTRAIN rail validation limits); NHTSA 2021
  vehicle dynamics validation report; Ngo et al. 2021 was read and does not use a real-to-real baseline.
- Aronow, Samii and Assenova 2015 (dyadic cluster-robust variance): cited from memory, not verified.

Not run: the final novelty searches on (a) unit-to-unit variability as validation tolerance for vehicle fleet
sensor simulators, (b) engine-to-engine scatter as an engine-model validation criterion, (c) vehicle or driver
variability as a simulator validity threshold. The shared search budget was exhausted. These should be run
before the paper claims "to our knowledge" in print.

Numbers computed in this session (not taken from a source): the Wilks sample sizes, the tolerance and
prediction-interval factors, the chi-square factors for the standard deviation, and the planning formula for K.
The planning formula is an approximation and needs a simulation check.
