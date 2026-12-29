# E. Identity confounding and the statistics of "no farther than real-to-real"

Literature notes for the planned paper. Area: the statistics and machine-learning literature behind
(i) the real-versus-real classifier experiment and (ii) the test "distance(simulated, real) is no larger
than distance(real aircraft A, real aircraft B)".

Date of review: 2026-11-21.

## 0. How to read these notes

**Reading-depth labels** (given for every source in the reference list, section 10):

- `FULL TEXT`: the whole HTML full text was read through the fetch tool.
- `FULL TEXT (PARTIAL)`: the HTML full text was fetched, but the tool read only the first 100,000 characters (usually the main text without late appendices).
- `ABSTRACT ONLY`: only the abstract or the publisher/record page was read.
- `SECONDARY MENTION`: the content is known only from another source or from a search-result snippet.
- `RECORD ONLY`: only the bibliographic record was checked (Crossref); the content attributed to it is textbook knowledge and is flagged where used.

**Caveats that apply to the whole file:**

- Full texts were read through an automated fetch-and-extract tool, not by eye from the PDF. Every direct quote below was relayed by that tool. Re-check each quote and each number against the publisher PDF before it goes into the paper.
- PDFs could not be read (the tool returned binary). arXiv papers were read through the ar5iv HTML rendering, PubMed Central papers through PMC or Europe PMC.
- The web-search budget for the session ran out part-way through questions 2, 4 and 6. The items affected are listed in section 11.
- Statements marked **[own reasoning]** or **[own calculation]** are mine, not from a source. They are design arithmetic and should be treated as `[ASSUMPTION]` until checked on pilot data.
- No dataset or software was downloaded. No web-archive service was used. No project, owner, repository or competition name was put in a query.

**The single most important finding.** None of the standard tools is valid at the level the paper needs
without modification. Classifier two-sample tests, kernel relative-similarity tests and distribution-distance
estimators all assume independent, identically distributed samples. Here the unit of replication is the
aircraft, and there are two of them analysed. I found no published kernel or classifier two-sample test
built for clustered samples; the literature handles the problem by changing the unit (permute and
cross-validate whole clusters, or treat each cluster's distribution as one "random object").

---

## 1. Classifier two-sample tests

### 1.1 What the tests are

- **Friedman (2003/2004).** Train a classifier on the pooled, labelled samples, score the observations, and apply a univariate two-sample test to the scores. The null distribution comes from permuting the sample labels. I could confirm only the abstract and a secondary description; the PDF was not machine-readable. The PHYSTAT 2003 venue is not confirmed by the OSTI record, which lists a SLAC technical report dated January 2004.
- **Lopez-Paz and Oquab (2017).** The classifier two-sample test (C2ST): label the two samples 0 and 1, shuffle, split into disjoint train and test sets, train on the train set, and use test-set accuracy as the statistic.
  - Stated assumption: each sample is a set of i.i.d. examples.
  - Null distribution: test-set correct-classification indicators are treated as independent Bernoulli(1/2) variables, so `n_te × accuracy ~ Binomial(n_te, 1/2)`, approximated by `N(1/2, 1/(4 n_te))`.
  - Power (their Theorem 1): approximately `Φ((ε √n_te − Φ⁻¹(1−α)/2) / √(1/4 − ε²))` for true accuracy `1/2 + ε`.
  - Dependent data, time series and clustered samples are not discussed anywhere in the paper.
  - The paper's selling point is interpretability: the classifier's features and per-example scores show where the samples differ.
  - Minor inconsistency noted by the extraction: the alternative-hypothesis variance is written with `n` where `n_te` is meant.
- **Kim, Ramdas, Singh and Wasserman (2021, Annals of Statistics).** Theory for accuracy as a test statistic.
  - Samples are independent random vectors within each class.
  - The asymptotic (Gaussian) test has no finite-sample guarantee. Permutation tests give exact type-I error control for every sample size.
  - Two permutation schemes: "half-permutation" (train once on one half, permute labels only in the held-out half, no retraining) and "full permutation" (permute everything and retrain for each permutation). The second may be more powerful.
  - Accuracy is a low-power statistic: the LDA-accuracy test has asymptotic relative efficiency `1/√π ≈ 0.564` against Hotelling's test.
- **Rosenblatt, Benjamini, Gilron, Mukamel and Goeman (2021, Biostatistics).** Accuracy tests were never the most powerful option in their simulations; regularised location tests did better. Accuracy is discrete, which makes permutation tests conservative at small n. Label-switching permutation is valid under independent sampling.
- **Hediger, Michel and Näf (2022).** Random-forest tests. A binomial/normal null is used only for a held-out test set. The out-of-bag statistic needs a permutation null because its terms are dependent. Samples are assumed i.i.d.
- **Liu et al. (2020, ICML) and Kübler et al. (2022, NeurIPS).** A C2ST is an MMD test with a kernel built from the classifier. Thresholding the classifier output to a 0/1 decision discards confidence and raises variance, so the mean of the classifier output ("witness") on held-out data is a better statistic than accuracy. Both use: split, train once, permute the held-out witness values, p-value `(b+1)/(m+1)`. Both assume i.i.d. samples; neither treats dependent data.
- **Gagnon-Bartsch and Shem-Tov (2019, AOAS).** The classification permutation test: retrain the classifier on every permutation, and it is exactly valid in finite samples for any classifier. The permutation scheme must follow the assumed assignment mechanism; for a blocked design, labels are permuted only within blocks. They do not discuss cluster-level assignment explicitly.
- **Ojala and Garriga (2010, JMLR).** Two permutation tests for classifiers: permute labels (is there class structure?) and permute features within class (does the classifier use feature dependence?). Abstract only.

### 1.2 What goes wrong with clustered or dependent samples

The binomial and label-permutation nulls both rest on exchangeability of the units that are permuted.
Windows from one flight, and flights from one aircraft, are not exchangeable with windows or flights from elsewhere.

- **Permutation validity is a group-invariance property.** Hemerik and Goeman: the test is valid when the joint distribution of the data is invariant, under the null, to the set of transformations used, and that set must be a group. Using a set of permutations that is not a group can make the test anti-conservative or conservative.
- **Ignoring dependence invalidates the test.** Winkler et al. (2015) define exchangeability blocks: observations may be shuffled within a block, or whole blocks may be shuffled as units. Their simulations show that free permutation of dependent data gives inflated error rates ("ignoring the dependence resulted in inflated error rates, rendering the test invalid"). Restricting permutations costs a small, consistent amount of power and shrinks the set of available permutations.
- **Serial dependence in decoding.** Schreiber and Krekelberg (2013): shuffling single labels across a temporally correlated recording overstates significance; shuffle whole blocks and use leave-block-out cross-validation. Binomial and t-tests are wrong for single-recording significance.
- **Binomial error bars are a best case.** Varoquaux (2018): cross-validated accuracy has about ±10 percentage points of error at n = 100 and ±3 at n = 1000; the binomial model underestimates this; fold-wise standard errors are optimistic because folds are not independent; correlated samples reduce the degrees of freedom.
- **Permute the whole pipeline.** Valente et al. (2021): the only valid permutation strategy is to recompute the entire cross-validated error on each permuted data set (abstract only).
- **Pseudoreplication is the old name for this.** Hurlbert (1984) and Lazic (2010) (records only): treating sub-samples of one experimental unit as independent replicates.
- **Software default is not what we need.** scikit-learn's `permutation_test_score` with `groups` permutes labels among samples that share a group identifier. That is within-block permutation. When the label is constant within a group (every window of a flight has the same aircraft label), the valid scheme is whole-block permutation, which that option does not do.
- **Dependent-data kernel tests exist for time series only.** Chwialkowski, Sejdinovic and Gretton (2014) give a wild bootstrap for MMD and HSIC under temporal dependence (abstract only). It handles mixing within a sample, not a two-level cluster structure.

**Gap, stated explicitly.** An extended search for kernel or classifier two-sample tests for clustered or
hierarchical samples returned nothing that establishes validity of a cluster-level permutation for MMD or C2ST.
The answer in adjacent literatures is to change the unit:

- cluster-level permutation and blocked cross-validation (Winkler; Roberts et al. 2017, abstract only; Kapoor and Narayanan: "The train-test split should account for the dependencies in the data.");
- treat each cluster's distribution as one observation in a metric space and test at that level (Dubey and Müller 2019, section 3.3 below; PERMANOVA, Anderson 2001).

### 1.3 The correct cross-validation and p-value when the aircraft is the unit

**[own reasoning, built on the sources above]** The answer depends on the estimand. Three are relevant.

| Estimand | Exchangeable unit under H0 | Cross-validation | Permutation | Smallest attainable p |
|---|---|---|---|---|
| E1: these two aircraft, same periods: do their flights differ? | flight (if flights within an aircraft are exchangeable) | folds made of whole flights | permute the aircraft label of whole flights | `1/(m+1)` with m random permutations |
| E2: these two aircraft, new period | contiguous block of flights | forward-chaining or leave-period-out, with a gap between train and test blocks | permute whole time blocks, or use a block/wild bootstrap | set by the number of blocks |
| E3: aircraft in general (or simulated tails versus real aircraft in general) | aircraft | leave-one-aircraft-out (and leave-one-simulated-tail-out) | permute the class label of whole aircraft | `1/C(K+M, M)` for K real and M simulated units; with K = 2 real aircraft labelled against each other there are 2 labelings, which are equivalent, so p = 1 |

Consequences:

- With two aircraft, only E1 and E2 are testable. The p-value is conditional on those two aircraft and says nothing about aircraft in general.
- A window-level binomial p-value is invalid under every estimand.
- For E3 the one-sided smallest p-values are **[own calculation]**: 3 versus 3 units, 0.05; 4 versus 4, 0.014; 5 versus 5, 0.004. A single simulated summary against K real aircraft gives `1/(K+1)`: 0.091 for K = 10, 0.050 for K = 19, 0.028 for K = 35.
- The p-value is `(b+1)/(m+1)`, never `b/m` (Phipson and Smyth 2010; Hemerik and Goeman).
- Accuracy and AUC near 1.0 will hit the permutation floor. The p-value then carries no information; the effect size, its attribution and the controls carry all of it.

---

## 2. Identity and grouping leakage

### 2.1 Record-wise versus subject-wise validation

- **Saeb et al. (2017, GigaScience).** Record-wise cross-validation puts records of one subject in both train and test sets; subject-wise does not.
  - Activity-recognition data, 30 subjects: subject-wise error fell from 27% (2 subjects) to 9% (30 subjects); record-wise error was already 2% with two subjects and did not change.
  - Literature review: 28 of 62 papers used record-wise validation. Median reported error 5.6% (record-wise) against 13.0% (subject-wise), P < 0.01.
  - Mechanism: "Subject identification, which we know to be relatively easy, thus replaces disease recognition".
- **Little et al. (2017, GigaScience), the published disagreement.**
  - Little: with i.i.d. data that are merely clustered by subject, record-wise validation is valid and subject-wise validation can fail through covariate shift and underfitting. The real problem is confounded prediction, which should be found and fixed at source.
  - Varoquaux: the scheme must match the dependence structure and the use case; changing the scheme "can measure the impact of a confound but not fix it".
  - Saeb et al. reply: subject-wise is not fully conservative but is the meaningful metric for use on new subjects.
  - Relevance: this is the best citation for the point that grouped folds reveal a confound and do not remove it.
- **Chaibub Neto et al. (2017 preprint; 2019, npj Digital Medicine).** A permutation method that measures identity confounding.
  - Shuffle the class label subject-wise (each subject keeps one label across all records), keep the record-wise split, retrain, and record the AUC. If the null distribution is centred well above 0.5, the classifier is recognising subjects.
  - Voice data, 22 subjects: the subject-wise-shuffled null was centred at AUC 0.95 and the observed AUC (0.952 in the preprint) sat in the middle of it. The classifier identified people, not disease.
  - The method assumes one label per subject; restricted permutations for other designs are left as future work.
  - Conclusion: "record-wise data splits should be avoided".
- **Kapoor and Narayanan (2023, Patterns).** Leakage taxonomy; non-independence between train and test is type L3.2 and temporal leakage is L3.1. Their survey found 20 papers in 17 fields documenting errors that affect 329 papers. Kapoor et al. (2024, Science Advances), the REFORMS checklist, item 6b: splits must account for dependencies and duplicates.
- **Hammerla and Plötz (2015, UbiComp).** Adjacent sliding windows are not independent; random cross-validation is biased for segmented time series (abstract only).
- **Brookshire et al. (2024, Frontiers in Neuroscience).** EEG deep learning: accuracy 99.8% with segment-based holdout against 53.0% with subject-based holdout on an Alzheimer's data set. Only 17 of 63 reviewed studies unambiguously avoided the leak.
- **Li et al. (2020, IEEE TPAMI).** The closest analogue to "identity confounded with calendar period".
  - In a block design each class was recorded in one contiguous block. The classifier learned slow, block-level signal rather than the class ("surreptitious training on the test set").
  - Controls that exposed it: (i) random labels assigned per block were classified almost perfectly (99.8% in one configuration); (ii) a design that interleaved classes fell to chance (2.1% to 3.4% against 93.7%); (iii) high-pass filtering cut accuracy from about 93% to about 32%.
- **Finn et al. (2015, Nature Neuroscience).** Individuals are identifiable from functional connectivity across sessions on different days (about 93% to 94% for whole-brain connectivity in 126 subjects). Secondary mention only.

### 2.2 Batch, site and dataset effects

- **Leek et al. (2010, Nature Reviews Genetics).**
  - Batch effects are sub-groups of measurements that behave differently for reasons unrelated to the scientific variable; processing date is the usual surrogate.
  - Across nine data sets, 32.1% to 99.5% of features were associated with processing date.
  - Documented cases where the variable of interest was confounded with processing date and the conclusions were wrong or unusable (bladder cancer, population expression differences, ovarian cancer proteomics).
  - Remedies work best when batch is not strongly confounded with the variable of interest; when it is, the two cannot be told apart. The first remedy is design: spread groups across batches and record batch.
- **Johnson, Li and Rabinovic (2007, Biostatistics).** ComBat: empirical-Bayes removal of additive and multiplicative batch effects (record only; the model is described from Fortin et al.).
- **Fortin et al. (2018, NeuroImage).** ComBat for imaging sites, model `y = α + Xβ + γ_site + δ_site · ε`. Site could be predicted with 76.6% accuracy from raw data and 36.3% after ComBat, against chance of 36.9%. Removing site effects without modelling a covariate that is unbalanced across sites removed real covariate signal.
- **Glocker et al. (2019).** Two scanners, 592 subjects. After state-of-the-art preprocessing the scanner was still classified with 80% to 99% accuracy depending on the pipeline (chance 50%). Their conclusion: "multi-site data harmonization remains an open challenge". A deliberately confounded split (one sex from each site) inflated sex-classification accuracy to 95% to 99%.
- **Nygaard, Rødland and Hovig (2016, Biostatistics).** Removing batch effects while preserving group differences in an unbalanced design, then analysing the adjusted data as if it were raw, inflates test statistics. In one reanalysis 2011 genes were significant after ComBat against 11 when batch was modelled in the analysis. More samples do not fix it.
- **Soneson, Gerster and Delorenzi (2014, PLoS ONE).** With full confounding of batch and class, cross-validation reported a misclassification rate of 0 while external performance was about 50%. Batch removal did not eliminate the bias and, under complete confounding, over-corrected. Batch correction "should not be trusted blindly".
- **Zech et al. (2018, PLoS Medicine).** A network identified the hospital system of a chest radiograph with 99.95% accuracy. Hospital alone predicted the label (AUC 0.861) because prevalence differed. Internal performance exceeded external performance.
- **Liu and He (2024).** A network told three large image collections apart with 84.7% accuracy (chance 33.3%). The control: a "pseudo-dataset" task that splits one collection at random stayed at chance on held-out data. This is the template for the same-source control in recommendation (a).
- **Recht et al. (2019, ICML).** A careful re-collection of a test set changed accuracy by 11% to 14% for reasons attributed to small differences in data collection, not to adaptive overfitting.

### 2.3 Nominally identical hardware is identifiable

Best citations for "individual units of the same model can be told apart from their sensor output":

- **Accelerometers and gyroscopes.**
  - Bojinov et al. (2014): per-axis accelerometer offset and gain, estimated with the device at rest using gravity as the reference, form a fingerprint. Speaker and microphone responses of 16 phones of one model were distinguishable; such responses "are not identical even if they are of the same model". Remedies proposed: calibrate at manufacture, or add a per-session random offset. The paper's device counts are inconsistent between abstract and body.
  - Dey et al. (2014, NDSS), AccelPrint: accelerometers respond differently to the same stimulus; 107 chips and devices in the authors' slides (abstract and secondary numbers only).
  - Das, Borisov and Caesar (2015 preprint; NDSS 2016): 93 phones identified with F-score about 96% from accelerometer and gyroscope features. **Calibration (removing offset and gain) cut the accelerometer F-score by almost 30% and did not remove identifiability**; spectral features still separated devices.
  - Zhang, Beresford and Sheret (2019, IEEE S&P), SensorID: factory calibration parameters can be inferred from sensor output and are close to globally unique (secondary mention).
- **Cameras.** Lukáš, Fridrich and Goljan (2006): each sensor has a pattern-noise fingerprint estimated by averaging denoising residuals (secondary mention; whether same-model cameras were tested in that paper was not confirmed).
- **Radio transmitters.**
  - Brik et al. (2008, MobiCom): transmitters are identified from modulation-domain imperfections (record and abstract only; the accuracy figures were not confirmed).
  - Hanna, Karunaratne and Cabric (2022), WiSig: 174 transmitters, 41 receivers, four capture days. Same-day accuracy above 99%; training on one receiver and testing on another dropped from 99% to under 33%; cross-day accuracy dropped; multi-day training and equalisation narrowed but did not close the gap. They cite earlier work (Al-Shawabka et al. 2020) for a drop from 85% to 9% when the channel changes.
  - Alhazbi et al. (2023 preprint): accuracy falls when training and test data come from different days, and power-cycling the device is part of the cause (abstract only).
- **Aircraft fleets.** Gorinevsky, Matthews and Martin (2012) fit a multi-level regression to about half a million airline flights with terms for flight-to-flight and aircraft-to-aircraft variation, and report sensor biases and drifts among the findings (abstract only). Chu, Gorinevsky and Boyd (2011) fit mixed-effects models to fleet data to separate an anomalous unit from an anomalous flight (abstract only). These are the nearest aviation precedent for per-tail effects; I could not read their model sections.

**Reading of this literature for our case.**

- A per-unit static offset is the expected first-order fingerprint. A flight-level AUC near 1.0 between two aircraft of one type is what this literature predicts, not an anomaly.
- The radio and EEG results show that a "device" classifier can be mostly a "day" classifier. Identity and time have to be separated by design.
- Removing the offset is necessary and not sufficient (Das et al.; Glocker et al.).

### 2.4 Standard remedies and their limits

| Remedy | Source | Limit |
|---|---|---|
| Grouped (subject-wise, block-wise) folds | Saeb; Roberts; Kapoor | Reveals a confound, does not remove it (Varoquaux in Little et al.) |
| Group-level label permutation to size the identity effect | Neto 2017, 2019 | Needs one label per group; inference is at group level |
| Remove per-unit location and scale (calibration, ComBat) | Bojinov; Das; Johnson; Fortin | Residual fingerprint remains; removes real signal if unit is confounded with a covariate; inflates later tests if the adjustment is ignored (Nygaard); cannot rescue full confounding (Soneson; Leek) |
| Train across many units, days, receivers | Hanna et al. | Improvement saturates; needs many units |
| Design: balance unit against time | Leek; Soneson | Must be done at data selection, before analysis |
| Negative controls | Lipsitch et al. 2010 (abstract only); Liu and He; Li et al. | A null control result does not prove absence of bias |

---

## 3. Tests of relative similarity

### 3.1 What exists

- **Bounliphone et al. (2016, ICLR).** Three samples: target X, candidates Y and Z.
  - Hypotheses as formalised in their Problem 1: `H0: MMD(Px, Py) ≤ MMD(Px, Pz)` against `H1: MMD(Px, Py) > MMD(Px, Pz)`. The introduction words the direction differently from Problem 1; use the Problem 1 form.
  - The two unbiased `MMD²_u` estimates are jointly asymptotically normal and correlated because they share X. The statistic is their difference, studentised with the estimated covariance.
  - Assumptions: each sample i.i.d.; the three samples independent; `Px ≠ Py` and `Px ≠ Pz` (otherwise the U-statistic is degenerate and the normal limit fails).
  - Calibration at equal distances was checked by simulation only. Cost is quadratic.
- **Jitkrittum et al. (2018, NeurIPS).** Linear-time relative tests (Rel-UME, Rel-FSSD) with the same null direction, the same i.i.d. and distinctness assumptions, and optimised test locations that show where one model fits better. They note that an ordinary two-sample test would reject every imperfect model, which is why a relative test is the informative one.
- **Lim et al. (2019, NeurIPS).** Many candidates: choose the best, then test each other candidate against it, either with post-selection inference or with sample splitting and a false-discovery correction. Picking the closest candidate without correction produces false positives.
- **Meehan, Chaudhuri and Dasgupta (2020, AISTATS).** A three-sample test: are generated samples closer to the training set than held-out real samples are? Mann–Whitney U on nearest-neighbour distances; three independent samples.
- **Gerber et al. (2023).** Likelihood-free hypothesis testing with simulated samples from two classes and real samples; the statistic is a difference of MMDs; the result is a trade-off between the number of simulated and real samples. All samples i.i.d.
- **Equivalence and closeness tests for one pair of distributions (recent preprints).**
  - Liu and Gandy (2026): `H0: MMD ≥ θ` against `H1: MMD < θ`. The normal-approximation test controls type-I error poorly; a bootstrap version is proposed; at `P = Q` the variance vanishes and the normal approximation breaks down. The margin θ is chosen by the analyst (they suggest the smallest effect detectable with stated power, or a regulatory bound).
  - Zhou et al. (2025/2026): `H0: d(P, Q) ≤ ε` with ε taken from a reference pair of distributions whose closeness is acceptable, estimated from a large reference sample. This is the closest published statement of our idea. It tests in the opposite direction (rejects when the pair is farther than the reference), requires i.i.d. samples, and treats ε as known.
- **Tests at the level of units (random objects).** Dubey and Müller (2019, Biometrika): each observation is a random object in a metric space, for example one subject's distribution with the Wasserstein metric or one subject's correlation matrix with the Frobenius metric. Groups of objects are compared by Fréchet means and variances, with a chi-square limit. Objects are i.i.d. within groups. PERMANOVA (Anderson 2001) is the permutation counterpart on a distance matrix, where the choice of exchangeable units for nested designs is the critical step (secondary mention).

### 3.2 Are they directly usable for "simulated-to-real is no farther than real-to-real"?

No, for four separate reasons. **[own reasoning from the sources]**

1. **Direction of the null.** The relative tests put "candidate Y is no farther than candidate Z" in the null. Failing to reject is reported as inconclusive in Bounliphone et al. They can demonstrate that the simulator is farther. To demonstrate "no farther", the null must be "farther", and then:
2. **The boundary.** A simulator that is a perfect draw from the population of aircraft has `d(sim, real) = d(real, real)` exactly. That is the boundary of the null, where the rejection rate equals α. "No farther" with zero margin cannot be demonstrated for a perfect simulator. A margin is required (section 6).
3. **Independence.** All of these tests take i.i.d. sample points and independent samples. Windows are not i.i.d. within flights; flights are not i.i.d. across aircraft. Applied to flights of three fixed sets (simulated, aircraft A, aircraft B), a relative MMD test is valid only conditional on those two aircraft, with flights as sample points and flights assumed exchangeable within aircraft.
4. **One reference pair.** The reference distance `d(A, B)` is one draw from the distribution of between-aircraft distances. The tests treat the reference distribution as fixed, not as a sample of one from a population of references.

The usable structure is the unit-level one in section 3.1 (random objects, PERMANOVA) combined with the
reference-scaled equivalence criteria in section 6.

---

## 4. Bias and sample-size dependence of plug-in distance estimators

### 4.1 Why plug-in distances shrink as n grows

- **MMD.** Gretton et al. (2007 preprint of the 2012 JMLR paper): the V-statistic estimator `MMD_b` is biased upward, with bias decaying as `1/√m` on the unsquared scale. The U-statistic `MMD²_u` is unbiased and can be negative. Under `P = Q` it is degenerate and scales as `1/m`; under `P ≠ Q` it is asymptotically normal at rate `1/√m`. Samples are i.i.d.
- **Fréchet distance (FID).**
  - Bińkowski et al. (2018, ICLR): "no unbiased estimator of the FID exists"; the estimate between two halves of the same data was still about 8 at n = 10,000; two cases are shown where finite n gives the wrong ordering; estimates are comparable only at equal n. The kernel distance (KID) uses the unbiased `MMD²_u`; they recommend small n and averaging over many subsets.
  - Chong and Forsyth (2020, CVPR): `E[estimate] = true value + K/N + O(1/N²)` by Taylor expansion; "the bias term depends on the particular model being evaluated", so equal-N comparison is still unreliable and rankings can flip with N. Remedy: compute at about 15 subsample sizes with at least 5,000 points each, regress on `1/N`, and take the intercept. The text and the algorithm disagree on sampling with or without replacement.
  - Jayasumana et al. (2024, CVPR): FID needs more than 20,000 images; the extrapolation fix still relies on the normality assumption; an MMD-based distance is unbiased and stable at small n.
- **Wasserstein.**
  - Weed and Bach (2019, Bernoulli): the empirical measure converges at `n^(-1/d)` in d dimensions, with faster apparent rates at small n for clustered measures. The paper does not itself state the positive-bias corollary.
  - Ramdas, García Trillos and Cuturi (2017, Entropy): the multivariate Wasserstein statistic is a poor two-sample test because of this; entropic smoothing interpolates towards the energy distance.
  - Sommerfeld and Munk (2018, JRSS-B): the limiting behaviour differs between `P = Q` (rate `n^(-1/(2p))`, non-Gaussian) and `P ≠ Q` (root-n). The naive bootstrap fails; an m-out-of-n bootstrap is consistent.
  - Bellemare et al. (2017): sample Wasserstein gradients are biased and can lead to the wrong minimum; the Cramér/energy distance has unbiased sample gradients.
- **Energy distance.** Székely and Rizzo (2013): defined as V- or U-statistics; the V-statistic is non-negative and biased upward, the U-statistic is unbiased and can be negative (secondary mention).
- **Distances between covariance matrices.** Li and Chen (2012, Annals of Statistics) build an unbiased U-statistic estimator of `‖Σ1 − Σ2‖²_F` because the plug-in is biased (secondary mention).
- **Coherence and transfer functions.** The magnitude-squared coherence estimate from n averaged segments is biased upward by approximately `(1 − γ²)²/n` (Nuttall and Carter 1976; secondary mention, formula relayed by a third paper and not checked against the original). The Bendat and Piersol random-error formula for the H1 frequency-response estimate was not verified.
- **Kolmogorov–Smirnov distance.** **[textbook, not sourced here]** Under equality the two-sample statistic scales as `√((n+m)/(nm))`; the mean of the limiting Kolmogorov distribution is about 0.869 **[own calculation]**. There is no unbiased version of a supremum distance.

**General mechanism [own reasoning].** For two estimated objects, `E‖â − b̂‖² = ‖a − b‖² + tr Var(â) + tr Var(b̂)`.
The excess is of order `1/n`. On the unsquared scale it is of order `n^(-1/2)` when the true distance is near zero
and `1/n` when it is not. A change of 2.7 times with the number of flights therefore says the estimate is dominated
by the noise floor at the smaller n. It also means the bias differs between a simulated-versus-real pair and a
real-versus-real pair whenever the two sets differ in flight-to-flight variance or in n. Equal n alone does not
make the comparison fair (Chong and Forsyth).

### 4.2 Standard remedies

1. **Equal-n subsampling.** Compare only at the same n (Bińkowski). In ecology this is rarefaction (Gotelli and Colwell 2001; record only). Necessary, not sufficient.
2. **Unbiased U-statistics on the squared scale** (`MMD²_u`, energy U-statistic, Li–Chen for covariance). Negative values are expected and must not be clipped.
3. **Cross-validated distances.** Walther et al. (2016, abstract only), Nili et al. (2014) and Schütt et al. (2023): estimate the difference vector on two independent partitions and take the inner product. The result is unbiased for the squared distance, symmetric about zero when the true distance is zero, and has a meaningful zero point. This is the natural estimator for distances between estimated curves, correlation matrices and transfer functions.
4. **Extrapolation in 1/n.** Chong and Forsyth for FID; Strong et al. (1998) and Treves and Panzeri (1995) for entropy and information (secondary mentions). Paninski (2003) warns that the `1/N` expansion fails when n is small relative to the complexity of the object (secondary mention).
5. **Bias-corrected resampling.** The naive bootstrap is not valid for these statistics near zero (Sommerfeld and Munk); use m-out-of-n or subsampling.
6. **A noise ceiling.** Nili et al.: the expected score of the true model given between-subject variability, bounded below by a leave-one-subject-out estimate and above by the fit to the group average. This is the representational-similarity literature's version of a real-versus-real bar. Schütt et al. add inference that generalises over subjects and conditions together: bootstrapping subjects only "fail[s] catastrophically" when conditions are also sampled (false-positive rates up to 60%); the corrected two-factor bootstrap needs about 20 or more subjects; below that a t-test across subjects is preferred. Nili et al.'s toolbox requires 12 or more subjects for its random-effects test and falls back to fixed-effects inference for fewer.

---

## 5. Inference with few clusters

### 5.1 Few clusters

- **Over-rejection.** Cameron, Gelbach and Miller (2008): cluster-robust tests over-reject with few (5 to 30) clusters; a wild cluster bootstrap-t repairs much of it (abstract only). MacKinnon, Nielsen and Webb (2023): with few clusters, cluster-robust standard errors are too small, sometimes much too small; unbalanced cluster sizes make it worse; with a single treated cluster inference is extremely unreliable; never cluster below the level at which the treatment (here, aircraft identity) is assigned; use the restricted wild cluster bootstrap and jackknife variance, and randomisation inference where those fail. I did not find a rule-of-thumb minimum number of clusters in the portion read.
- **Tests that work with very few clusters.** Ibragimov and Müller (2010): estimate the quantity separately in each of q ≥ 2 clusters and apply a t-test to the q estimates (abstract only). Canay, Romano and Shaikh (2017): randomisation tests with sign changes over a fixed, small number of clusters (abstract only; a follow-up describes it as usable with as few as five). **[own calculation]** The one-sided sign-flip test has smallest p-value `1/2^q`: 0.0625 for q = 4, 0.031 for q = 5.
- **Hierarchical bootstrap.** Saravanan, Berman and Sober (2020): treating nested data as independent gave false-positive rates above 45% and up to about 96%. Resample the top level first, then lower levels. With one top-level unit the bootstrap is no better than the naive analysis. Ren et al. (2010) and Field and Welsh (2007): resample clusters with replacement; resampling at the highest level outperforms lower-level strategies (abstracts only).
- **Variance components.** The between-unit variance is poorly estimated with fewer than about five units; this is a heuristic from textbook advice and simulation (Gelman and Hill; Harrison et al. 2018; secondary mentions). **[own calculation]** A 95% confidence interval for a standard deviation from k normal units is `s ×` [0.45, 31.9] for k = 2, [0.60, 2.87] for k = 5, [0.69, 1.83] for k = 10, [0.81, 1.31] for k = 35.
- **Prediction for a new unit.** IntHout et al. (2016): a random-effects prediction interval covers where a new, exchangeable study is expected; it is imprecise when the number of studies is small; inference holds only for exchangeable settings. Crawford and Howell (1998): comparing one case with a small control sample using z inflates type-I error (about 10% at 5 controls); a modified t-test controls it (secondary mention). **[own calculation]** The one-sided 95% multiplier `t(K−1, 0.95) × √(1 + 1/K)` is 2.34 for K = 5, 1.92 for K = 10, 1.71 for K = 35.

### 5.2 Pairwise distances built from the same units

- **Dyadic dependence.** Aronow, Samii and Assenova (2015): the `N(N−1)/2` dyads are not independent because dyads that share a unit are correlated; standard errors that ignore this grossly understate variability; their estimator is consistent in the number of units and reliable from about 50 to 100 units. Graham (2019): the variance of a dyadic mean is `(4/N) Σ1 + [2/(N(N−1))] (Σ2 − Σ1)`; the leading term is of order `1/N`, so the rate is `√N` in the number of units; standard errors that ignore this "would ignore the dominant variance term". With N = 200, i.i.d. intervals covered 52% to 79% against 94% to 95% for dyadic-robust intervals.
- **Consequence [own reasoning].** With K = 35 aircraft there are 595 pairs, and the information is that of about 35 observations. Inference must resample aircraft: leave-one-aircraft-out jackknife, aircraft-level bootstrap, or permutation of aircraft.
- **Conformal prediction for hierarchical data.** Dunn, Wasserman and Ramdas (2023): validity depends on the number of groups, not on observations per group; a non-trivial set from single subsampling needs `k ≥ 2/α − 1` groups (39 for α = 0.05). Lee, Barber and Willett (2023): with groups exchangeable, coverage for a new group is at least `1 − α` and at most `1 − α + 2/(K₁+1)`, where `K₁` is the number of calibration groups; repeated measurements within a group buy a stronger guarantee.
- **Placebo ranking.** In synthetic-control studies with one treated unit and J controls, the p-value is the rank of the treated unit's statistic among all J + 1 (Abadie 2021; abstract only, the formula itself was not confirmed from the paper). It is the same construction as the rank test in section 1.3.

### 5.3 Distribution-free tolerance limits

Wilks (1941; record only), formulas as relayed by Pál and Makai (2003): for n i.i.d. observations, the sample maximum
is an upper limit covering a proportion γ of the population with confidence `β = 1 − γ^n`; the two-sided version using
minimum and maximum has `β = 1 − γ^n − n(1 − γ) γ^(n−1)`. That paper's table gives 58 for the one-sided 95/95 case;
the usual engineering figure is 59, and `0.95^58 = 0.051` confirms 59 **[own calculation]**.

**[own calculation]** Required n for a one-sided limit:

| Coverage γ | Confidence 90% | Confidence 95% |
|---|---|---|
| 0.80 | 11 | 14 |
| 0.90 | 22 | 29 |
| 0.95 | 45 | 59 |

**[own calculation]** What n delivers:

| n independent observations | Coverage at 95% confidence (one-sided, sample maximum) |
|---|---|
| 2 | 0.22 |
| 5 | 0.55 |
| 10 | 0.74 |
| 17 | 0.84 |
| 35 | 0.92 |
| 59 | 0.95 |

### 5.4 With about 35 aircraft: what can and cannot be claimed

**Can be claimed** (given aircraft are an exchangeable sample of the population of interest):

- A mean between-aircraft distance with a confidence interval from aircraft-level resampling.
- A between-aircraft standard deviation known to within a factor of about 0.8 to 1.3.
- A one-sided distribution-free bound that covers at least about 92% of aircraft with 95% confidence (90% coverage with 97.5% confidence), if it is built from 35 independent per-aircraft summaries.
- A rank test of "the simulator is exchangeable with the aircraft" with smallest p-value `1/36 = 0.028`. At α = 0.05 the rejection region is rank 1 only, so the test detects only a simulator more extreme than every real aircraft.
- Quantile statements **[own calculation]**: if a simulator's summary is at or below the sample median of 35 independent aircraft summaries, then with 95% confidence it is below the 64th percentile of the population; at or below the 27th of 35, below the 86th percentile.

**Cannot be claimed:**

- 95% coverage with 95% confidence (needs 59 units), or anything about the 99th percentile.
- Any of the above using pairs as if independent. From 35 aircraft only 17 disjoint pairs can be formed; 17 independent pair distances give 84% coverage at 95% confidence, and a rank test on them has smallest p-value `1/18 = 0.056`, which cannot reject at 0.05.
- The per-aircraft summaries "mean distance to the other 34" are exchangeable but not independent. The rank test stays exact under exchangeability; the tolerance-limit confidence statements assume independence and are approximate.
- Anything beyond the sampled fleet: other operators, types, eras or sensor fits (exchangeability; IntHout et al.).
- Separation of aircraft identity from calendar period, unless the selected flights overlap in time across aircraft.
- With two aircraft: one pair distance is a single draw. It supports no statement about the distribution of between-aircraft distances.

---

## 6. Equivalence and non-inferiority with an estimated margin; batteries of tests

### 6.1 Basics

- **Two one-sided tests.** Schuirmann (1987; record only). Lakens (2017): bounds come from a smallest effect size of interest and should be pre-specified; equivalence is concluded when the `1 − 2α` confidence interval lies inside the bounds; narrow bounds need large samples; when no substantive bound exists, a bound based on what a prior study could detect ("small telescopes") is a fallback.
- **Intersection–union tests.** Berger (1982; record only) and Berger and Hsu (1996; abstract only): when every component hypothesis must be rejected to make the claim, testing each at level α gives an overall level-α test with no multiplicity adjustment; the routine identification of a size-α equivalence test with a `1 − 2α` confidence set is not valid in general.

### 6.2 Margins that come from data

Three regulatory literatures have faced "the acceptance limit is itself estimated".

- **Non-inferiority trials.** Althunian et al. (2017): the fixed-margin (95%–95%) method sets the margin conservatively at the confidence limit of the historical effect that is closest to no effect; the synthesis method instead folds the variability of the historical estimate into the test. Both rest on the constancy assumption, that the historical effect holds in the new setting; violation gives a margin that is too large or too small. The article does not quantify type-I error consequences.
- **Analytical similarity of biosimilars.** Chow, Song and Bai (2016): the regulator's Tier 1 test used the margin `1.5 × σ_R`, with `σ_R` estimated from reference lots, and Tier 2 used a quality range of reference mean ± x SD. Their criticism: the estimate of `σ_R` is used as if it were the true value, but the margin is "a random variable rather than a fixed constant"; within-lot variability is ignored; the factor 1.5 rests on an assumption that the true mean difference is proportional to `σ_R`. Wu et al. (2018): correlated reference lots make the sample SD underestimate `σ_R`; about 9 to 10 lots per arm gave 80% power in their setting. Tsong, Dong and Shen (2017): abstract only.
- **Bioequivalence with reference scaling.**
  - Population and individual bioequivalence compare the expected squared difference between test and reference with the expected squared difference between two administrations of the reference (Schall and Luus 1993; regulator's 2001 guidance; both secondary mentions, formulas not read). This is structurally our criterion: simulated-to-real against real-to-real.
  - The criterion is linearised and concluded when a one-sided upper confidence bound is below zero (Hyslop, Hsuan and Holder 2000, as described in vendor documentation; secondary mention). Linearisation avoids dividing by a noisy reference variance and avoids treating the estimated reference variability as fixed.
  - Soufsaf, Nekka and Li (2022): the population criterion mixes mean and variance differences, does not imply average bioequivalence, and its permissiveness depends on the reference variance. In their simulation power exceeded 80% from 40 subjects.
  - Labes and Schütz (2016): scaled limits estimated from the same data inflate type-I error, up to 9.2% at nominal 5% for one regulator's method; they adjust α iteratively (abstract only).

**Lessons [own reasoning].**

1. Put the reference variability inside the test statistic (synthesis or linearised form). Do not estimate a margin and then treat it as a constant.
2. Demonstrate type-I error control by simulation at the null boundary, because scaled criteria are known to inflate it.
3. The constancy assumption has a direct counterpart: the reference pairs must be representative of the pairs to which the claim will be applied (same type, sensor fit, period spacing).
4. A scaled criterion can pass a candidate that has too little variability. See the centroid problem in section 8(c).

### 6.3 A battery of statistics

- **All must pass.** Intersection–union: each statistic at level α, overall level α, no correction. The cost is power. The intersection–union test becomes extremely conservative as the number of tests grows; power loss is smaller when the tests are highly correlated (arXiv:2111.08694; the author name was not captured by my read). **[own calculation]** With independent tests each at power 0.80, joint power is 0.51 for 3, 0.33 for 5 and 0.13 for 9; a joint power of 0.80 needs per-test power 0.928, 0.956 and 0.976.
- **At least u of m must pass.** Partial conjunction hypotheses (Benjamini and Heller 2008; abstract and secondary description). Dependence among the component p-values needs care (Bogomolov 2021; abstract only).
- **Reporting which statistics pass.** That is a family of separate claims and needs family-wise or false-discovery control. Lim et al. (2019) show the analogous need when several candidates are compared with a reference.

---

## 7. Pre-registration and negative results

### 7.1 What counts as credible

- **Nosek et al. (2018, PNAS).** Pre-registration separates prediction from postdiction by committing to the analysis without knowledge of the outcomes. The plan goes to an independent registry that preserves it and makes it discoverable. Forms kept privately allow selective reporting. For existing data, the questions to answer in the registration include "Who has observed the data?" and what summaries have been communicated. A split-sample design, exploring one part and sealing the other, converts postdiction into prediction for the sealed part. Deviations are reported with their rationale so that readers can assess them.
- **Registered reports.** Scheel, Schijen and Lakens (2021): 96% positive results in the standard literature against 44% in registered reports (abstract only).
- **Machine learning.**
  - The NeurIPS 2020 pre-registration workshop: papers were reviewed on the protocol before results existed; proceedings are PMLR volume 148 (2021), 23 papers; a 2021 edition followed (contents page and workshop listing only).
  - Hofman et al. (2023): a two-phase, time-stamped protocol. Phase A, before any training or validation: question, variables, construction of train and test data, transformations, metrics with thresholds, baselines. Phase B, before the test set is touched: method, training details, whether the test data have been accessed, planned secondary analyses, declared adjustments. In a six-participant qualitative study, three described re-accessing test data after poor results. Deviations do not invalidate the work if stated.
  - Van Miltenburg, van der Lee and Krahmer (2021, NAACL): templates by paper type; deviations are acceptable when specified with reasons; pre-registration does not prevent multiple or backdated registrations.
  - Kapoor et al. (2024), REFORMS: 32 items in 8 modules. It contains no pre-registration item and says it is additive to field norms such as pre-registration.
- **Simulation studies.** Siepe et al. (2024, Psychological Methods): a pre-registration template built on the aims, data-generating mechanisms, estimands, methods and performance measures framework (abstract only).
- **Negative results.** The "I Can't Believe It's Not Better" workshop series publishes negative and unexpected results (PMLR volume 187 for the 2022 edition; listing only).

### 7.2 Deviations and development data that have been seen

- **Deviations are normal and under-reported.** Claesen et al. (2021): of 27 pre-registered studies, 2 had no deviations and 1 disclosed all of its deviations. Lakens (2024): a deviation can lower or raise the severity of a test; judge each one (abstract only). Willroth and Atherton (2024): a standard table of deviations with type, reason and timing (abstract and secondary description).
- **Existing data.** Van den Akker et al. (2021): a 25-question template for secondary data, including prior knowledge of the data (abstract and secondary description).
- **Holdout reuse.** Dwork et al. (2015): adaptive reuse of a holdout overfits the holdout. A sealed holdout is single-use unless access is mediated.
- **Timestamps.** A registry registration cannot be edited or deleted, can be embargoed for up to four years, and leaves a record if withdrawn (registry help pages; secondary mention). **[own reasoning]** A git commit date is set by the committer and is not independent evidence; a commit hash becomes evidence once it is deposited with a third party (registry, DOI-issuing archive, or a public timestamping service).

---

## 8. Recommendations

Each recommendation gives the alternative and what would change it.

### (a) Cross-validation, permutation and controls for the real-versus-real classifier experiment

**State the estimand first.** With two aircraft the experiment supports only: "flights of aircraft A and aircraft B,
in the periods sampled, are distinguishable". It does not support "aircraft of this type are distinguishable".
Write the claim that way.

**Scheme.**

1. **Folds.** Whole flights only; no flight contributes windows to both train and test. Use contiguous time blocks of flights as folds, with a gap between train and test blocks, to respect dependence between neighbouring flights.
2. **Statistic.** Out-of-fold flight-level score (mean of window logits), summarised as AUC. Prefer the mean held-out score difference to thresholded accuracy (Liu et al.; Kübler et al.; Rosenblatt et al.).
3. **p-value.** Permute the aircraft label of whole flights, rerun the entire pipeline including any tuning and preprocessing, `p = (b+1)/(m+1)`. If cost forces it, use the half-permutation variant: train once, permute labels of held-out flights only. Never report a window-level binomial p-value.
4. **Report the floor.** At AUC near 1.0 the p-value equals `1/(m+1)` and is uninformative; say so.

**Controls that separate identity, calendar period and sensor offset.**

| Control | What it shows | Precedent |
|---|---|---|
| C1. Same aircraft, random interleaved split into two pseudo-aircraft | Must be at chance. Anything else is a pipeline artefact | Liu and He pseudo-dataset |
| C2. Same aircraft, early flights against late flights, with the gap matched to the A-to-B calendar gap | If this AUC approaches the A-versus-B AUC, the cue is time, not identity | Li et al. random block labels; day effect in radio fingerprinting |
| C3. Different aircraft, overlapping calendar period | Identity with period held fixed | Design balance, Leek et al. |
| C4. Train on period 1 of both aircraft, test on period 2 | Persistence of the fingerprint | Hanna et al. cross-day test |
| C5. Offset ladder: raw; minus per-flight engine-off baseline per channel; per-flight high-pass or differencing of slow channels; per-aircraft location–scale removal fitted on training folds only; dynamics-only features | How much of the AUC each layer of static offset carries | Li et al. high-pass; Das et al. calibration; Fortin et al. site prediction before and after ComBat |
| C6. Engine-off segments excluded from the classifier input | Whether the cue is visible only with engines off | — |
| C7. Subject-wise label shuffle when the classifier is real versus simulated | Whether a real-versus-simulated classifier is recognising the specific real aircraft | Neto et al. |

C1 to C4 together form a 2 × 2 design, same or different aircraft by same or different period. With many aircraft,
fit it with aircraft as the unit of inference.

**Cautions.**

- Any offset removal must be estimated without labels and inside the training fold. Do not then test the adjusted data as if it were raw (Nygaard et al.).
- Expect a residual fingerprint after offset removal (Das et al.; Glocker et al.). A residual AUC above 0.5 is a finding, not a failure of the control.
- With complete confounding of aircraft and period in the current pair, no adjustment recovers the identity effect (Soneson et al.; Leek et al.). C2 bounds the period effect from within one aircraft; it does not remove it.
- A real-versus-simulated classifier validated on flights of the same real aircraft it was trained on will show high AUC even for a perfect simulator of another tail. It must be validated with whole real aircraft and whole simulated tails held out, and it stays a diagnostic.

**Alternative.** Multi-aircraft identification: K-way classification with leave-period-out validation and inference over
aircraft (jackknife or sign-flip on per-aircraft summaries). It answers the population question and needs at least
5 or 6 aircraft for any p-value below 0.05.

**What would change this.** If the selected aircraft overlap fully in calendar time and share maintenance and software
states, C2 and C4 lose importance and C3 becomes the main analysis. If per-flight engine-off baselines are unavailable
for many flights, replace the first rung of C5 with a ground-idle baseline and say so.

### (b) Estimator and sample-size handling for the distances

1. **Unit.** The sample point is the flight. Windows within a flight feed the flight-level statistic and are never treated as independent.
2. **Scale.** Work on squared distances that have unbiased estimators.
   - Distribution distances: `MMD²_u` or the energy-distance U-statistic over flight-level features.
   - Distances between estimated curves, correlation matrices or transfer functions: the cross-validated squared distance. Split each flight set into two disjoint halves of flights, estimate the object on each half, take `⟨â₁ − b̂₁, â₂ − b̂₂⟩`, and average over repeated random splits.
   - Do not clip negative values. Take a square root only for display, after aggregation.
3. **Equal n.** Every simulated-versus-real and real-versus-real distance uses the same number of flights per set, `n₀`, and a matched mix of flight length and regime. Subsample without replacement, repeat, average. Fix seeds and save the flight lists.
4. **Bias curve.** For every statistic, compute the estimate at several subsample sizes spanning at least a factor of four, plot against `1/n`, and report the slope separately for simulated-versus-real and real-versus-real. A non-zero slope for an estimator that should be unbiased indicates bias inside the per-set estimator (coherence, correlation, anything with a nonlinearity). Unequal slopes between the two kinds of pair mean equal n is not enough.
5. **Extrapolation.** Where a slope remains, report the intercept at `1/n → 0` with an interval from resampling flights, as a sensitivity analysis next to the equal-n value. Use it only if the curve is linear in `1/n` over the fitted range. Do not extrapolate an unsquared distance near zero; its scaling is `n^(-1/2)`.
6. **Supremum statistics.** A Kolmogorov–Smirnov distance between curves has no unbiased version. Replace it with an integrated squared difference, or report it only as excess over a same-set split-half floor at identical n.
7. **Uncertainty.** Subsampling or m-out-of-n resampling of flights. Not the naive bootstrap, which fails for these statistics near zero.
8. **Reliability.** Report the split-half reliability of each distance and the same-set noise floor (aircraft A against itself in disjoint flights).

**Alternative.** Keep the current plug-in distances and compare only at equal n. Acceptable only if the bias curves of
the two kinds of pair coincide.

**What would change this.** If flights per aircraft are too few for split-half estimation of an object (for example a
transfer function at low frequency), pool within aircraft over a longer period and accept that the period confound
grows, or drop that statistic from the confirmatory battery.

### (c) The test for "no farther than real-to-real" with many aircraft pairs

**Units.** Real aircraft `A_1 … A_K`; simulated tails `S_1 … S_M` generated with per-unit variation. For each
statistic, `D(X, Y)` is the unbiased squared distance of (b) at fixed `n₀`.

**Estimands.** `μ_RR = E D(A, A′)` over distinct real aircraft; `μ_SR = E D(S, A)`; `μ_SS = E D(S, S′)`.

**Primary test (reference-scaled non-inferiority, linearised).**

- `H0: μ_SR ≥ ρ₀ μ_RR` against `H1: μ_SR < ρ₀ μ_RR`, with a pre-specified `ρ₀ > 1`.
- Statistic `η̂ = D̄_SR − ρ₀ D̄_RR`, where `D̄_RR` is the mean over all pairs of real aircraft and `D̄_SR` the mean over all simulated-real pairs.
- Variance from the delete-one jackknife over real aircraft plus the delete-one jackknife over simulated tails. Conclude "no farther, within ρ₀" when the one-sided upper bound `η̂ + t(K−1, 1−α) × SE` is below zero.
- This is the population-bioequivalence form: reference variability is inside the statistic, and the pairs are never treated as independent.

**Why a margin is unavoidable.** A simulator drawn from the same population as the aircraft has `μ_SR = μ_RR`. With
`ρ₀ = 1` that is the null boundary and the test rejects with probability α. The margin must be justified in advance.
Candidates: a ratio by analogy with regulatory practice; or the smallest ratio detectable with stated power at the
available K, stated as such (Lakens; Liu and Gandy).

**Dispersion check (the centroid problem) [own reasoning and calculation].** A simulator whose tails are all identical
and sit at the population centre has `μ_SR/μ_RR = 0.5` for squared Euclidean-type distances (0.50 in a check with
K = 35). It passes any "no farther" test while having no unit-to-unit variation. Add a two-sided equivalence test on
`μ_SS/μ_RR`. The three means together estimate the unit-level energy distance `2 μ_SR − μ_SS − μ_RR`, which is zero
only when simulated tails and real aircraft have the same distribution of per-unit objects.

**Secondary analyses.**

- Rank (placebo) test: the simulator's mean distance to the real aircraft, ranked among each real aircraft's mean distance to the other real aircraft; `p = rank/(K+1)`. This can only falsify.
- Tolerance statement from section 5.4, flagged as approximate because the per-aircraft summaries are dependent.
- PERMANOVA or Fréchet-variance test with aircraft and simulated tails as units, as the test of equality.

**Battery.** Decide in advance between "all statistics must pass" (each at α, no correction, joint power as in section
6.3) and "at least u of m". If the paper will say which statistics pass, add family-wise control over those claims.

**Required number of aircraft [own calculation; idealised].** Approximation from the leading Hoeffding term:
`K ≳ (z_{1−α} + z_{1−β})² c² V / Δ²`, with `c` the coefficient of variation across aircraft of an aircraft's mean
distance to the others, `Δ = ρ₀ − ρ_true`, `V = 1 + 4ρ₀² − 4ρ₀ r`, and `r` the correlation between an aircraft's mean
distance to simulated tails and to other real aircraft (near 1 when the simulator matches). For α = 0.05 one-sided,
power 0.80, `ρ_true = 1`, `r = 1`:

| c | ρ₀ = 1.25 | ρ₀ = 1.5 |
|---|---|---|
| 0.2 | 9 | 4 |
| 0.3 | 20 | 9 |
| 0.5 | 56 | 25 |

A Monte Carlo check of the jackknife test (4,000 replicates per cell; Gaussian unit vectors in p dimensions so that
`c = 1/√(2p)`; distances measured without error; script in section 9) gave:

| K real, M simulated | c ≈ 0.50 | c ≈ 0.29 | c ≈ 0.20 |
|---|---|---|---|
| Size at ρ = ρ₀ = 1.25: 35, 100 | 0.035 | 0.035 | 0.038 |
| Power at ρ = 1, ρ₀ = 1.25: 10, 100 | 0.07 | 0.30 | 0.56 |
| Power at ρ = 1, ρ₀ = 1.25: 20, 100 | 0.25 | 0.71 | 0.95 |
| Power at ρ = 1, ρ₀ = 1.25: 35, 100 | 0.52 | 0.94 | 1.00 |
| Power at ρ = 1, ρ₀ = 1.25: 35, 35 | 0.45 | 0.86 | 0.99 |
| Power at ρ = 1, ρ₀ = 1.5: 35, 100 | 0.91 | 1.00 | not run |

Reading:

- The test is conservative (size 0.006 to 0.045 across the 36 cells run at ρ₀ = 1.25). The formula is optimistic by roughly a third.
- With lognormal heterogeneity in unit scale (σ = 0.3), power at K = 35, M = 100, ρ₀ = 1.25 fell to 0.32, 0.61 and 0.76 for the three columns.
- With 35 aircraft, a margin of 1.25 is demonstrable at 80% power only if `c` is about 0.3 or less and the distribution is not heavy-tailed. A margin of 1.5 is demonstrable for `c` up to about 0.5.
- With 2 aircraft, `D̄_RR` is one number with no variance estimate. No test of this kind exists.
- These figures ignore estimation noise in each distance and the battery. `c` is unknown and must come from a pilot on aircraft that are then excluded from the confirmatory set.

**Alternatives.**

- Flight-level relative MMD test (Bounliphone et al.) for a fixed triple. Valid only conditional on two aircraft; cannot demonstrate "no farther"; keep as a diagnostic.
- Fixed-margin approach: set the bar at an upper confidence limit of the real-to-real distribution estimated on a separate set of aircraft, then test the simulator against that fixed bar. Simpler to explain; splits the aircraft; depends on constancy between the two sets.
- Hierarchical Bayesian model of log distances with aircraft effects and a posterior probability that the ratio is below `ρ₀`. Uses all information; needs priors on variance components that matter at this K.

**What would change this.** If the pilot shows `c` above about 0.5, 35 aircraft cannot support a margin of 1.25; widen
the margin, reduce the battery, or reframe the claim as descriptive. If simulated tails cannot be generated with
per-unit variation, the dispersion check is undefined and the claim must be limited to a typical aircraft.

### (d) What must be pre-registered

Register before the confirmatory aircraft are read, in a third-party registry that freezes the record. Commit the same
text to the repository and deposit the commit hash with the registration.

1. **Claims and estimands.** The exact sentences the paper will be allowed to say for each outcome, including the negative ones.
2. **Data already seen.** Which aircraft, flights and summaries have been inspected, by whom, and what was learned (including the AUC values and the offset cue). Those aircraft become development data and are excluded from confirmatory inference.
3. **Units and selection.** The list of aircraft; inclusion and exclusion rules; calendar windows; the rule that makes periods overlap across aircraft; seeds; saved flight lists; `n₀`.
4. **Simulated side.** Simulator version and configuration hash, number of simulated tails, how per-unit variation is drawn, and a freeze: no simulator change after registration without a logged deviation.
5. **Statistics.** Each behavioural statistic, its estimator (b), preprocessing, and the offset-removal rung used for the confirmatory analysis.
6. **Tests.** `ρ₀` for each statistic with its justification; α; the jackknife procedure; the dispersion margins; the battery rule; the multiplicity rule for per-statistic claims.
7. **Power.** The pilot estimate of `c`, the planned K and M, and the simulation that shows size and power at the null boundary.
8. **Classifier experiment.** Pipeline, folds, permutation scheme, number of permutations, and controls C1 to C7 with the result that would count for and against "identity".
9. **Holdout rule.** Which data are sealed, the single-use rule, and who may open them and when.
10. **Diagnostics versus gates.** Which analyses are exploratory and can never decide pass or fail.
11. **Deviations.** A table with date, type, reason, timing relative to unblinding, and results both ways.
12. **Reporting commitment.** Results are reported whatever the outcome.

**Alternative.** A registered report or a pre-registration-workshop style submission, in which the protocol is reviewed
before results exist. Stronger credibility; adds a review cycle.

**What would change this.** If the confirmatory aircraft have already been opened for any purpose, the study is a
secondary-data analysis; use the secondary-data template, state prior knowledge in full, and describe the result as
exploratory unless a sealed subset remains.

---

## 9. Script for the Monte Carlo check in 8(c)

Own design simulation, not from the literature. Run with `python -I`, SciPy 1.16.2, 4,000 replicates per cell,
counter-based generator with a fixed key. It reads and writes no files. It is reproduced here because these notes are
the only file written.

```python
import numpy as np, math
from scipy import stats
rng = np.random.Generator(np.random.Philox(key=20261121))

def one(K, M, p, rho_true, rho0, het=0.0):
    scale = np.exp(het * rng.standard_normal(K))[:, None]
    A = rng.standard_normal((K, p)) * scale
    infl = math.exp(2 * het**2) if het > 0 else 1.0
    delta = np.zeros(p); delta[0] = math.sqrt(max((rho_true - 1) * 2 * p * infl, 0))
    S = rng.standard_normal((M, p)) * np.exp(het * rng.standard_normal(M))[:, None] + delta
    DAA = ((A[:, None, :] - A[None, :, :])**2).sum(-1)
    DSA = ((S[:, None, :] - A[None, :, :])**2).sum(-1)
    sAA = DAA.sum(); rr = sAA / (K * (K - 1)); sr = DSA.mean()
    eta = sr - rho0 * rr
    rr_i = (sAA - 2 * DAA.sum(1)) / ((K - 1) * (K - 2))
    sr_i = (DSA.sum() - DSA.sum(0)) / (M * (K - 1))
    eta_i = sr_i - rho0 * rr_i
    vA = (K - 1) / K * ((eta_i - eta_i.mean())**2).sum()
    eta_m = (DSA.sum() - DSA.sum(1)) / ((M - 1) * K) - rho0 * rr
    vS = (M - 1) / M * ((eta_m - eta_m.mean())**2).sum()
    return eta + stats.t.ppf(0.95, K - 1) * math.sqrt(vA + vS) < 0

# size:  np.mean([one(K, M, p, rho0, rho0, het) for _ in range(4000)])
# power: np.mean([one(K, M, p, 1.0,  rho0, het) for _ in range(4000)])
```

Limits of this check: Gaussian latent unit vectors; squared Euclidean distance; distances observed without estimation
noise; one statistic; no period effects. It validates the form of the test and the order of magnitude of K, nothing more.

---

## 10. Reference list

Format: authors (year). Title. Venue. Identifier. `READING DEPTH`.

### Question 1

- Friedman, J. H. (2003/2004). On multivariate goodness-of-fit and two-sample testing. SLAC-PUB-10325; often cited as PHYSTAT 2003 proceedings (venue not confirmed). https://www.osti.gov/biblio/826696 . `ABSTRACT ONLY` plus `SECONDARY MENTION`.
- Lopez-Paz, D., Oquab, M. (2017). Revisiting classifier two-sample tests. ICLR 2017 (venue from general knowledge; not shown on the page read). arXiv:1610.06545. `FULL TEXT`.
- Kim, I., Ramdas, A., Singh, A., Wasserman, L. (2021). Classification accuracy as a proxy for two-sample testing. Annals of Statistics 49(1), 411–434. doi:10.1214/20-AOS1962; arXiv:1602.02210. `FULL TEXT (PARTIAL)`.
- Rosenblatt, J. D., Benjamini, Y., Gilron, R., Mukamel, R., Goeman, J. J. (2021). Better-than-chance classification for signal detection. Biostatistics. doi:10.1093/biostatistics/kxz035; arXiv:1608.08873. `FULL TEXT` (arXiv version).
- Hediger, S., Michel, L., Näf, J. (2022). On the use of random forest for two-sample testing. Computational Statistics and Data Analysis 170, 107435. arXiv:1903.06287. `FULL TEXT`.
- Liu, F., Xu, W., Lu, J., Zhang, G., Gretton, A., Sutherland, D. J. (2020). Learning deep kernels for non-parametric two-sample tests. ICML 2020. arXiv:2002.09116. `FULL TEXT (PARTIAL)`.
- Kübler, J. M., Stimper, V., Buchholz, S., Muandet, K., Schölkopf, B. (2022). AutoML two-sample test. NeurIPS 2022. arXiv:2206.08843. `FULL TEXT`.
- Gagnon-Bartsch, J., Shem-Tov, Y. (2019). The classification permutation test: a flexible approach to testing for covariate imbalance in observational studies. Annals of Applied Statistics 13(3), 1464–1483. doi:10.1214/19-AOAS1241; arXiv:1611.06408. `FULL TEXT` (arXiv version).
- Ojala, M., Garriga, G. C. (2010). Permutation tests for studying classifier performance. JMLR 11, 1833–1863. https://www.jmlr.org/papers/v11/ojala10a.html . `ABSTRACT ONLY`.
- Hemerik, J., Goeman, J. (2018). Exact testing with random permutations. Journal and year from memory, not confirmed. arXiv:1411.7565. `FULL TEXT (PARTIAL)`.
- Phipson, B., Smyth, G. K. (2010). Permutation P-values should never be zero: calculating exact P-values when permutations are randomly drawn. Statistical Applications in Genetics and Molecular Biology 9(1). doi:10.2202/1544-6115.1585; arXiv:1603.05766. `FULL TEXT`.
- Winkler, A. M., Webster, M. A., Vidaurre, D., Nichols, T. E., Smith, S. M. (2015). Multi-level block permutation. NeuroImage 123, 253–268. PMC4644991. `FULL TEXT (PARTIAL)`.
- Schreiber, K., Krekelberg, B. (2013). The statistical analysis of multi-voxel patterns in functional imaging. PLoS ONE. PMC3704671. `FULL TEXT`.
- Valente, G., Castellanos, A. L., Hausfeld, L., De Martino, F., Formisano, E. (2021). Cross-validation and permutations in MVPA: validity of permutation strategies and power of cross-validation schemes. NeuroImage 238, 118145. doi:10.1016/j.neuroimage.2021.118145. `ABSTRACT ONLY`.
- Varoquaux, G. (2018). Cross-validation failure: small sample sizes lead to large error bars. NeuroImage 180, 68–77. doi:10.1016/j.neuroimage.2017.06.061; arXiv:1706.07581. `FULL TEXT`.
- Chwialkowski, K., Sejdinovic, D., Gretton, A. (2014). A wild bootstrap for degenerate kernel tests. NeurIPS 2014. arXiv:1408.5404. `ABSTRACT ONLY`.
- Roberts, D. R., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40(8), 913–929. doi:10.1111/ecog.02881. `ABSTRACT ONLY`.
- Hurlbert, S. H. (1984). Pseudoreplication and the design of ecological field experiments. Ecological Monographs 54(2), 187–211. doi:10.2307/1942661. `RECORD ONLY`.
- Lazic, S. E. (2010). The problem of pseudoreplication in neuroscientific studies: is it affecting your analysis? BMC Neuroscience 11, 5. doi:10.1186/1471-2202-11-5. `RECORD ONLY`.
- scikit-learn documentation, `sklearn.model_selection.permutation_test_score`. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.permutation_test_score.html . `FULL TEXT` (documentation page).

### Question 2

- Saeb, S., Lonini, L., Jayaraman, A., Mohr, D. C., Kording, K. P. (2017). The need to approximate the use-case in clinical machine learning. GigaScience 6(5). doi:10.1093/gigascience/gix019; PMC5441397. `FULL TEXT`.
- Little, M. A., Varoquaux, G., Saeb, S., Lonini, L., Jayaraman, A., Mohr, D. C., Kording, K. P. (2017). Using and understanding cross-validation strategies. Perspectives on Saeb et al. GigaScience 6(5). doi:10.1093/gigascience/gix020; PMC5441396. `FULL TEXT`.
- Chaibub Neto, E., et al. (2017). Learning disease vs participant signatures: a permutation test approach to detect identity confounding in machine learning diagnostic applications. arXiv:1712.03120. `FULL TEXT (PARTIAL)`.
- Chaibub Neto, E., et al. (2019). Detecting the impact of subject characteristics on machine learning-based diagnostic applications. npj Digital Medicine 2, 99. doi:10.1038/s41746-019-0178-x; PMC6789029. `FULL TEXT`.
- Kapoor, S., Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4(9), 100804. doi:10.1016/j.patter.2023.100804; arXiv:2207.07048. `FULL TEXT (PARTIAL)`.
- Hammerla, N. Y., Plötz, T. (2015). Let's (not) stick together: pairwise similarity biases cross-validation in activity recognition. UbiComp 2015. doi:10.1145/2750858.2807551. `ABSTRACT ONLY`.
- Brookshire, G., et al. (2024). Data leakage in deep learning studies of translational EEG. Frontiers in Neuroscience 18, 1373515. doi:10.3389/fnins.2024.1373515; PMC11099244. `FULL TEXT (PARTIAL)`.
- Li, R., Johansen, J. S., Ahmed, H., Ilyevsky, T. V., Wilbur, R. B., Bharadwaj, H. M., Siskind, J. M. (2020). The perils and pitfalls of block design for EEG classification experiments. IEEE TPAMI. doi:10.1109/TPAMI.2020.2973153. Read as the preprint "Training on the test set? An analysis of Spampinato et al.", arXiv:1812.07697. `FULL TEXT (PARTIAL)` (preprint).
- Finn, E. S., et al. (2015). Functional connectome fingerprinting: identifying individuals using patterns of brain connectivity. Nature Neuroscience. doi:10.1038/nn.4135. `SECONDARY MENTION`.
- Leek, J. T., et al. (2010). Tackling the widespread and critical impact of batch effects in high-throughput data. Nature Reviews Genetics 11(10), 733–739. doi:10.1038/nrg2825; PMC3880143. `FULL TEXT`.
- Johnson, W. E., Li, C., Rabinovic, A. (2007). Adjusting batch effects in microarray expression data using empirical Bayes methods. Biostatistics 8(1), 118–127. doi:10.1093/biostatistics/kxj037. `RECORD ONLY`.
- Fortin, J.-P., et al. (2018). Harmonization of cortical thickness measurements across scanners and sites. NeuroImage 167, 104–120. doi:10.1016/j.neuroimage.2017.11.024; PMC5845848. `FULL TEXT (PARTIAL)`.
- Glocker, B., Robinson, R., Castro, D. C., Dou, Q., Konukoglu, E. (2019). Machine learning with multi-site imaging data: an empirical study on the impact of scanner effects. Medical Imaging meets NeurIPS workshop 2019. arXiv:1910.04597. `FULL TEXT`.
- Nygaard, V., Rødland, E. A., Hovig, E. (2016). Methods that remove batch effects while retaining group differences may lead to exaggerated confidence in downstream analyses. Biostatistics 17(1), 29–39. doi:10.1093/biostatistics/kxv027; PMC4679072. `FULL TEXT`.
- Soneson, C., Gerster, S., Delorenzi, M. (2014). Batch effect confounding leads to strong bias in performance estimates obtained by cross-validation. PLoS ONE 9(6), e100335. doi:10.1371/journal.pone.0100335; PMC4072626. `FULL TEXT (PARTIAL)`.
- Zech, J. R., Badgeley, M. A., Liu, M., Costa, A. B., Titano, J. J., Oermann, E. K. (2018). Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: a cross-sectional study. PLoS Medicine 15(11), e1002683. PMC6219764. `FULL TEXT`.
- Liu, Z., He, K. (2024). A decade's battle on dataset bias: are we there yet? arXiv:2403.08632 (venue not confirmed). `FULL TEXT`.
- Recht, B., Roelofs, R., Schmidt, L., Shankar, V. (2019). Do ImageNet classifiers generalize to ImageNet? ICML 2019, PMLR 97, 5389–5400. arXiv:1902.10811. `FULL TEXT (PARTIAL)`.
- Bojinov, H., Michalevsky, Y., Nakibly, G., Boneh, D. (2014). Mobile device identification via sensor fingerprinting. arXiv:1408.1416. `FULL TEXT`.
- Dey, S., Roy, N., Xu, W., Choudhury, R. R., Nelakuditi, S. (2014). AccelPrint: imperfections of accelerometers make smartphones trackable. NDSS 2014. `ABSTRACT ONLY`; device counts from the authors' slides via search snippet (`SECONDARY MENTION`).
- Das, A., Borisov, N., Caesar, M. (2015). Exploring ways to mitigate sensor-based smartphone fingerprinting. arXiv:1503.01874. `FULL TEXT`. Companion: Tracking mobile web users through motion sensors: attacks and defenses. NDSS 2016. `SECONDARY MENTION`.
- Zhang, J., Beresford, A. R., Sheret, I. (2019). SensorID: sensor calibration fingerprinting for smartphones. IEEE Symposium on Security and Privacy 2019. `SECONDARY MENTION`.
- Lukáš, J., Fridrich, J., Goljan, M. (2006). Digital camera identification from sensor pattern noise. IEEE Transactions on Information Forensics and Security 1(2), 205–214. doi:10.1109/TIFS.2006.873602. `SECONDARY MENTION`.
- Brik, V., Banerjee, S., Gruteser, M., Oh, S. (2008). Wireless device identification with radiometric signatures. MobiCom 2008, 116–127. doi:10.1145/1409944.1409959. `ABSTRACT ONLY`.
- Al-Shawabka, A., et al. (2020). Exposing the fingerprint: dissecting the impact of the wireless channel on radio fingerprinting. IEEE INFOCOM 2020. doi:10.1109/INFOCOM41043.2020.9155259. `SECONDARY MENTION` (figures via Hanna et al.).
- Hanna, S., Karunaratne, S., Cabric, D. (2022). WiSig: a large-scale WiFi signal dataset for receiver and channel agnostic RF fingerprinting. IEEE Access 10, 22808–22818. doi:10.1109/ACCESS.2022.3154790; arXiv:2112.15363. `FULL TEXT`.
- Alhazbi, S., Sciancalepore, S., Oligeri, G. (2023). The day-after-tomorrow: on the performance of radio fingerprinting over time. arXiv:2305.05285. `ABSTRACT ONLY`.
- Stisen, A., Blunck, H., et al. (2015). Smart devices are different: assessing and mitigating mobile sensing heterogeneities for activity recognition. SenSys 2015, 127–140. doi:10.1145/2809695.2809718. `ABSTRACT ONLY`. Listed as a lead; not used for a specific claim.
- Lipsitch, M., Tchetgen Tchetgen, E., Cohen, T. (2010). Negative controls: a tool for detecting confounding and bias in observational studies. Epidemiology 21(3), 383–388. PMC3053408. `ABSTRACT ONLY`.
- Gorinevsky, D., Matthews, B., Martin, R. (2012). Aircraft anomaly detection using performance models trained on fleet data. Conference on Intelligent Data Understanding 2012. https://ntrs.nasa.gov/citations/20130001693 . `ABSTRACT ONLY`.
- Chu, E., Gorinevsky, D., Boyd, S. (2011). Scalable statistical monitoring of fleet data. IFAC World Congress 2011, 13227–13232. `ABSTRACT ONLY`.

### Question 3

- Bounliphone, W., Belilovsky, E., Blaschko, M. B., Antonoglou, I., Gretton, A. (2016). A test of relative similarity for model selection in generative models. ICLR 2016. arXiv:1511.04581. `FULL TEXT`.
- Jitkrittum, W., Kanagawa, H., Sangkloy, P., Hays, J., Schölkopf, B., Gretton, A. (2018). Informative features for model comparison. NeurIPS 2018. arXiv:1810.11630. `FULL TEXT`.
- Lim, J. N., Yamada, M., Schölkopf, B., Jitkrittum, W. (2019). Kernel Stein tests for multiple model comparison. NeurIPS 2019. arXiv:1910.12252. `FULL TEXT (PARTIAL)`.
- Meehan, C., Chaudhuri, K., Dasgupta, S. (2020). A non-parametric test to detect data-copying in generative models. AISTATS 2020. arXiv:2004.05675. `FULL TEXT`.
- Gerber, P. R., Jiang, T., Polyanskiy, Y., Sun, R. (2023). Kernel-based tests for likelihood-free hypothesis testing. arXiv:2308.09043 (conference venue not confirmed). `FULL TEXT (PARTIAL)`.
- Liu, X., Gandy, A. (2026). Kernel tests of equivalence. arXiv:2603.10886 (preprint). `FULL TEXT (PARTIAL)`.
- Zhou, Z., Peng, L., Tian, X., Gong, M., Liu, F. (2025/2026). Are two datasets close enough with statistical significance? A kernel distributional closeness testing approach. arXiv:2507.12843 (venue not confirmed). `FULL TEXT (PARTIAL)`.
- Chen et al. (2023). Equivalence test for distributional homogeneity based on characteristic functions; exact title and venue not captured. `SECONDARY MENTION` (via Liu and Gandy).
- Dubey, P., Müller, H.-G. (2019). Fréchet analysis of variance for random objects. Biometrika 106(4), 803–821. doi:10.1093/biomet/asz052; arXiv:1710.02761. `FULL TEXT`.
- Anderson, M. J. (2001). A new method for non-parametric multivariate analysis of variance. Austral Ecology 26(1), 32–46. `ABSTRACT ONLY` plus `SECONDARY MENTION`.

### Question 4

- Gretton, A., Borgwardt, K. M., Rasch, M. J., Schölkopf, B., Smola, A. (2012). A kernel two-sample test. JMLR 13, 723–773. `ABSTRACT ONLY`. Technical content read from the earlier version: A kernel method for the two-sample problem, arXiv:0805.2368. `FULL TEXT (PARTIAL)`.
- Bińkowski, M., Sutherland, D. J., Arbel, M., Gretton, A. (2018). Demystifying MMD GANs. ICLR 2018. arXiv:1801.01401. `FULL TEXT (PARTIAL)`; the appendix with the worked FID examples was not read.
- Chong, M. J., Forsyth, D. (2020). Effectively unbiased FID and Inception Score and where to find them. CVPR 2020. arXiv:1911.07023. `FULL TEXT`.
- Jayasumana, S., et al. (2024). Rethinking FID: towards a better evaluation metric for image generation. CVPR 2024 (venue from memory). arXiv:2401.09603. `FULL TEXT`.
- Weed, J., Bach, F. (2019). Sharp asymptotic and finite-sample rates of convergence of empirical measures in Wasserstein distance. Bernoulli 25(4A), 2620–2648. arXiv:1707.00087. `FULL TEXT (PARTIAL)`.
- Ramdas, A., García Trillos, N., Cuturi, M. (2017). On Wasserstein two-sample testing and related families of nonparametric tests. Entropy 19(2), 47. arXiv:1509.02237. `FULL TEXT`.
- Sommerfeld, M., Munk, A. (2018). Inference for empirical Wasserstein distances on finite spaces. JRSS-B 80(1), 219–238. doi:10.1111/rssb.12236; arXiv:1610.03287. `FULL TEXT (PARTIAL)`.
- Bellemare, M. G., et al. (2017). The Cramer distance as a solution to biased Wasserstein gradients. arXiv:1705.10743. `FULL TEXT`.
- Székely, G. J., Rizzo, M. L. (2013). Energy statistics: a class of statistics based on distances. Journal of Statistical Planning and Inference 143(8), 1249–1272. `SECONDARY MENTION`.
- Li, J., Chen, S. X. (2012). Two sample tests for high-dimensional covariance matrices. Annals of Statistics 40(2), 908–940. doi:10.1214/12-AOS993. `SECONDARY MENTION`.
- Nuttall, A. H., Carter, G. C. (1976). Bias of the estimate of magnitude-squared coherence. IEEE Transactions on Acoustics, Speech, and Signal Processing 24(6), 582–583. `SECONDARY MENTION`.
- Walther, A., Nili, H., Ejaz, N., Alink, A., Kriegeskorte, N., Diedrichsen, J. (2016). Reliability of dissimilarity measures for multi-voxel pattern analysis. NeuroImage 137, 188–200. `ABSTRACT ONLY`.
- Nili, H., et al. (2014). A toolbox for representational similarity analysis. PLoS Computational Biology. PMC3990488. `FULL TEXT`.
- Schütt, H. H., Kipnis, A. D., Diedrichsen, J., Kriegeskorte, N. (2023). Statistical inference on representational geometries. eLife 12, e82566. arXiv:2112.09200. `FULL TEXT (PARTIAL)`; the noise-ceiling methods section was not reached.
- Strong, S. P., et al. (1998); Treves, A., Panzeri, S. (1995); Paninski, L. (2003). Extrapolation and bias correction for entropy and information estimates. `SECONDARY MENTION`.
- Gotelli, N. J., Colwell, R. K. (2001). Quantifying biodiversity: procedures and pitfalls in the measurement and comparison of species richness. Ecology Letters 4(4), 379–391. `RECORD ONLY`.

### Question 5

- MacKinnon, J. G., Nielsen, M. Ø., Webb, M. D. (2023). Cluster-robust inference: a guide to empirical practice. Journal of Econometrics 232(2), 272–299. arXiv:2205.03285. `FULL TEXT (PARTIAL)`; sections on bootstrap detail and randomisation inference were not reached.
- Cameron, A. C., Gelbach, J. B., Miller, D. L. (2008). Bootstrap-based improvements for inference with clustered errors. Review of Economics and Statistics 90(3), 414–427. `ABSTRACT ONLY`.
- Ibragimov, R., Müller, U. K. (2010). t-statistic based correlation and heterogeneity robust inference. Journal of Business and Economic Statistics 28(4), 453–468. `ABSTRACT ONLY`.
- Canay, I. A., Romano, J. P., Shaikh, A. M. (2017). Randomization tests under an approximate symmetry assumption. Econometrica 85, 1013–1030. doi:10.3982/ECTA13081. `ABSTRACT ONLY`.
- Aronow, P. M., Samii, C., Assenova, V. A. (2015). Cluster-robust variance estimation for dyadic data. Political Analysis 23(4), 564–577. arXiv:1312.3398. `FULL TEXT` (arXiv version).
- Graham, B. S. (2019). Dyadic regression. Draft chapter for The Econometric Analysis of Network Data. arXiv:1908.09029. `FULL TEXT`.
- Saravanan, V., Berman, G. J., Sober, S. J. (2020). Application of the hierarchical bootstrap to multi-level data in neuroscience. arXiv:2007.07797 (journal not confirmed). `FULL TEXT`.
- Field, C. A., Welsh, A. H. (2007). Bootstrapping clustered data. JRSS-B 69(3), 369–390. `ABSTRACT ONLY`.
- Ren, S., et al. (2010). Nonparametric bootstrapping for hierarchical data. Journal of Applied Statistics 37(9), 1487–1498. `ABSTRACT ONLY`.
- Dunn, R., Wasserman, L., Ramdas, A. (2023). Distribution-free prediction sets for two-layer hierarchical models. JASA 118(544), 2491–2502. arXiv:1809.07441. `FULL TEXT (PARTIAL)`.
- Lee, Y., Barber, R. F., Willett, R. (2023). Distribution-free inference with hierarchical data. arXiv:2306.06342 (journal not confirmed). `FULL TEXT (PARTIAL)`.
- Wilks, S. S. (1941). Determination of sample sizes for setting tolerance limits. Annals of Mathematical Statistics 12(1), 91–96. `RECORD ONLY`.
- Pál, L., Makai, M. (2003). Remarks on statistical aspects of safety analysis of complex systems. arXiv:physics/0308086 (authors from memory; not shown in the extract). `FULL TEXT (PARTIAL)`.
- IntHout, J., Ioannidis, J. P. A., Rovers, M. M., Goeman, J. J. (2016). Plea for routinely presenting prediction intervals in meta-analysis. BMJ Open 6(7), e010247. PMC4947751. `FULL TEXT`.
- Crawford, J. R., Howell, D. C. (1998). Comparing an individual's test score against norms derived from small samples. The Clinical Neuropsychologist 12, 482–486. `SECONDARY MENTION`.
- Abadie, A. (2021). Using synthetic controls: feasibility, data requirements, and methodological aspects. Journal of Economic Literature 59(2), 391–425. doi:10.1257/jel.20191450. `ABSTRACT ONLY`.
- Gelman and Hill (textbook); Harrison et al. (2018, PeerJ); a 2022 PeerJ paper on fewer than five levels of a grouping factor (PMC8784019). `SECONDARY MENTION`.

### Question 6

- Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. Journal of Pharmacokinetics and Biopharmaceutics 15(6), 657–680. `RECORD ONLY`.
- Berger, R. L. (1982). Multiparameter hypothesis testing and acceptance sampling. Technometrics 24(4), 295–300. `RECORD ONLY`.
- Berger, R. L., Hsu, J. C. (1996). Bioequivalence trials, intersection-union tests and equivalence confidence sets. Statistical Science 11(4), 283–319. doi:10.1214/ss/1032280304. `ABSTRACT ONLY`.
- Lakens, D. (2017). Equivalence tests: a practical primer for t tests, correlations, and meta-analyses. Social Psychological and Personality Science 8(4), 355–362. PMC5502906. `FULL TEXT`.
- Althunian, T. A., de Boer, A., Groenwold, R. H. H., Klungel, O. H. (2017). Defining the noninferiority margin and analysing noninferiority: an overview. British Journal of Clinical Pharmacology 83(8), 1636–1642. PMC5510081. `FULL TEXT`.
- Chow, S.-C., Song, F., Bai, H. (2016). Analytical similarity assessment in biosimilar studies. AAPS Journal 18(3), 670–677. PMC5256601. `FULL TEXT`.
- Tsong, Y., Dong, X., Shen, M. (2017). Development of statistical methods for analytical similarity assessment. Journal of Biopharmaceutical Statistics 27(2), 197–205. `ABSTRACT ONLY`.
- Wu, K., Pan, H., Li, C., Zhao, Q., Wang, L., Xia, J. (2018). An evaluation roadmap for critical quality attributes from tier 1 in analytical similarity assessment. PLoS ONE 13(12), e0208354. PMC6283468. `FULL TEXT`.
- Schall, R., Luus, H. G. (1993). On population and individual bioequivalence. Statistics in Medicine 12, 1109–1124. doi:10.1002/sim.4780121202. `SECONDARY MENTION`.
- US regulator (2001). Guidance for industry: statistical approaches to establishing bioequivalence. `SECONDARY MENTION` (search snippet only; PDF not readable).
- Hyslop, T., Hsuan, F., Holder, D. J. (2000). A small sample confidence interval approach to assess individual bioequivalence. Statistics in Medicine 19(20) (title from memory, not confirmed). `SECONDARY MENTION` (vendor documentation).
- Soufsaf, S., Nekka, F., Li, J. (2022). Trapezoid bioequivalence. CPT: Pharmacometrics and Systems Pharmacology 11(4), 482–493. PMC9007608. `FULL TEXT`.
- Labes, D., Schütz, H. (2016). Inflation of type I error in the evaluation of scaled average bioequivalence, and a method for its control. Pharmaceutical Research 33, 2805–2814. `ABSTRACT ONLY`.
- Author not captured (2021). Simultaneous inference of correlated marginal tests using intersection-union or union-intersection test principle. arXiv:2111.08694. `FULL TEXT`.
- Benjamini, Y., Heller, R. (2008). Screening for partial conjunction hypotheses. Biometrics 64(4), 1215–1222. `ABSTRACT ONLY` plus `SECONDARY MENTION`.
- Bogomolov, M. (2021). Testing partial conjunction hypotheses under dependency, with applications to meta-analysis. arXiv:2105.09032. `ABSTRACT ONLY`.

### Question 7

- Nosek, B. A., Ebersole, C. R., DeHaven, A. C., Mellor, D. T. (2018). The preregistration revolution. PNAS 115(11), 2600–2606. PMC5856500. `FULL TEXT`.
- Scheel, A. M., Schijen, M. R. M. J., Lakens, D. (2021). An excess of positive results: comparing the standard psychology literature with registered reports. Advances in Methods and Practices in Psychological Science. `ABSTRACT ONLY`.
- Bertinetto, L., Henriques, J. F., Albanie, S., Paganini, M., Varol, G. (eds.) (2021). NeurIPS 2020 Workshop on Pre-registration in Machine Learning. PMLR 148. https://proceedings.mlr.press/v148/ . Contents page only.
- Hofman, J. M., Chatzimparmpas, A., Sharma, A., Watts, D. J., Hullman, J. (2023). Pre-registration for predictive modeling. arXiv:2311.18807. `FULL TEXT`.
- van Miltenburg, E., van der Lee, C., Krahmer, E. (2021). Preregistering NLP research. NAACL 2021. arXiv:2103.06944. `FULL TEXT`.
- Kapoor, S., et al. (2024). REFORMS: consensus-based recommendations for machine-learning-based science. Science Advances 10(18), eadk3452. arXiv:2308.07832. `FULL TEXT (PARTIAL)`.
- Claesen, A., Gomes, S., Tuerlinckx, F., Vanpaemel, W. (2021). Comparing dream to reality: an assessment of adherence of the first generation of preregistered studies. Royal Society Open Science 8(10), 211037. PMC8548785. `FULL TEXT`.
- Lakens, D. (2024). When and how to deviate from a preregistration. Collabra: Psychology 10(1). doi:10.1525/collabra.117094. `ABSTRACT ONLY`.
- Willroth, E. C., Atherton, O. E. (2024). Best laid plans: a guide to reporting preregistration deviations. Advances in Methods and Practices in Psychological Science. doi:10.1177/25152459231213802. `ABSTRACT ONLY` plus `SECONDARY MENTION`.
- van den Akker, O. R., Weston, S. J., et al. (2021). Preregistration of secondary data analysis: a template and tutorial. Meta-Psychology. `ABSTRACT ONLY` plus `SECONDARY MENTION`.
- Dwork, C., Feldman, V., Hardt, M., Pitassi, T., Reingold, O., Roth, A. (2015). Generalization in adaptive data analysis and holdout reuse. arXiv:1506.02629. `FULL TEXT (PARTIAL)`; the experiment section was not reached.
- Siepe, B. S., Bartoš, F., Morris, T. P., Boulesteix, A.-L., Heck, D. W., Pawel, S. (2024). Simulation studies for methodological research in psychology: a standardized template for planning, preregistration, and reporting. Psychological Methods. doi:10.1037/met0000695. `ABSTRACT ONLY`.
- "I Can't Believe It's Not Better" workshop series; 2022 edition in PMLR 187. `SECONDARY MENTION`.
- Registry help pages on registrations and embargoes (help.osf.io). `SECONDARY MENTION`.

---

## 11. Could not access / not verified

**Search budget.** The session's web-search allowance ran out after about 60 of my own searches (the limit is shared
with other agents). The last five searches did not run. After that I used only direct fetches of specific records
(Crossref by DOI, arXiv, ar5iv, PubMed Central, Europe PMC). I did not run keyword searches through other services.

**Searches that did not run, so the lead is unverified:**

- ComBat or other harmonisation fitted before the train/test split as a source of leakage (I recalled a 2024 multi-site study; not found, not cited).
- ECG biometrics and the intra-patient versus inter-patient evaluation paradigm in ECG classification. Question 2 has no ECG citation as a result.
- The abstract of Johnson, Li and Rabinovic (2007); only the Crossref record was checked.
- Gotelli and Colwell (2001) on rarefaction; only the Crossref record was checked.
- Hurlbert (1984) and Lazic (2010); only the Crossref records were checked.

**PDFs that could not be read (binary returned), so content is from abstracts or secondary sources:**

- Friedman (2003/2004), including the claimed PHYSTAT 2003 venue and the exact permutation procedure.
- Gorinevsky, Matthews and Martin (2012) and Chu, Gorinevsky and Boyd (2011): the model sections on per-aircraft effects and any numbers on aircraft-to-aircraft sensor offsets.
- Dey et al. (2014) AccelPrint: precision and recall figures.
- Brik et al. (2008): accuracy for identical network cards.
- Al-Shawabka et al. (2020): the train-day/test-day protocol and numbers (the 85% to 9% figure is as cited by Hanna et al.).
- The regulator's 2001 bioequivalence guidance and Hyslop, Hsuan and Holder (2000): the population and individual bioequivalence formulas and the confidence-bound procedure.
- Abadie (2021): the permutation-inference section, including the `rank/(J+1)` p-value.
- The regulator's non-inferiority guidance (2016) was not fetched at all.

**Pages blocked or failing:**

- Etzel and Braver, "MVPA permutation schemes: permutation testing in the land of cross-validation": not accessed; not cited.
- Hammerla and Plötz (2015), Valente et al. (2021), Walther et al. (2016), Roberts et al. (2017), Stisen et al. (2015), Zhang et al. (2019), Lukáš et al. (2006), Finn et al. (2015): abstracts or search snippets only. For Lukáš et al. it is not confirmed that same-model cameras were tested in that paper. For Stisen et al. it is not confirmed that unit-to-unit differences within a model are reported.
- Chow, Song and Bai (2016) was read on the second attempt; Tsong, Dong and Shen (2017) is abstract only.

**Partially read (first 100,000 characters), with specific gaps:**

- Bińkowski et al. (2018): appendix D with the worked examples of wrong FID orderings.
- Schütt et al. (2023): the definition and computation of the noise ceiling.
- MacKinnon, Nielsen and Webb (2023): bootstrap details, randomisation inference, and any minimum-cluster guidance.
- Dwork et al. (2015): the illustrative experiment and its numbers.
- Kim et al. (2021): the final 36,000 characters of appendices.
- Weed and Bach (2019): the paper does not itself state the positive-bias corollary that I draw from it.

**Bibliographic details given from memory and not confirmed:**

- ICLR 2017 as the venue of Lopez-Paz and Oquab; CVPR 2024 for Jayasumana et al.; the journal of Hemerik and Goeman; the journal of Saravanan et al. and of Lee, Barber and Willett; the conference venue of Gerber et al.; the authors of arXiv:physics/0308086; the author of arXiv:2111.08694; the venue of Liu and He; the title of Hyslop et al.; the exact reference for Chen et al. (2023).
- The Benjamini and Heller (2008) DOI I tried resolved to a different paper; the citation above is from the search record and carries no DOI.

**Formulas relayed second-hand and not checked against the original:**

- Coherence bias `(1 − γ²)²/n` (Nuttall and Carter).
- The Bendat and Piersol random-error formula for frequency-response estimates: not found, not used.
- A claim in one secondary source that V- and U-statistic energy estimators differ at order `B^(-2)`: implausible, not used.

**Literature gaps (searched, nothing found):**

- A kernel or classifier two-sample test with proven validity for clustered samples under cluster-level permutation.
- A relative-similarity (three-sample) test in which the reference distance is itself a random draw from a population of unit pairs.
- A published study that validates flight-recorder machine learning with whole aircraft held out, or that reports classifier identifiability of individual aircraft of one type.

**All quotes** were relayed by the fetch tool and need checking against the source PDFs before publication.
