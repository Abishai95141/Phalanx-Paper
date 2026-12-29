# Literature notes A: evaluation of time-series (and tabular/sequence) generative models

Compiled 2026-11-21. Scope: machine-learning literature on judging the realism of generated time series, with tabular, image and video evaluation where it supplies a precedent. Aero-engine modelling, PHM and simulation V&V standards are out of scope here (other notes cover them) and are mentioned only where a search hit crossed over.

**How to read the depth tags.** FULL TEXT = the paper body was fetched and the cited passage was read in the text itself. ABSTRACT ONLY = only the abstract or metadata was read. SECONDARY MENTION = known only through another source or a search-engine summary; do not cite without reading. Quotes are verbatim from fetched text, one per source, under 15 words. Numbers copied from flattened HTML/PDF tables are marked "re-check" and must be verified against the PDF before they go into the paper.

**Search effort.** 35 web searches (standard and extended), 7 exact-phrase arXiv API queries, 6 OpenAlex queries, Crossref and Europe PMC lookups, and about 45 papers opened in full text. Semantic Scholar's API returned HTTP 429 on every query and contributed nothing. OpenReview refused automated access (browser challenge), so no referee reports were read.

---

## 0. Headline findings

1. **A random-split real-vs-real reference (type a) is established practice**, in tabular data (Platzer & Reutterer 2021; MOSTLY AI 2025; Snoke et al. 2018 via a null expectation), in images (Lucic et al. 2018; medigan 2023; Bischoff et al. 2024) and occasionally in time series (Tian et al. 2023 report a "Real Data" row for the discriminative score; Adib et al. 2023 for MMD; Silveira et al. 2026 for EEG; Ramesh et al. 2026 for EV telemetry). We cannot claim novelty for "compare against real-vs-real" as such.
2. **A between-entity reference (type b) exists, but only descriptively and not for continuous multivariate sensor recordings.** The closest are SynSys (Dahmen & Cook 2019: another smart home, and another time period, for event sequences), NodMAISI (Tushar et al. 2025: range of real-to-real FID across six CT datasets used as the acceptance band), and Cakiroglu et al. 2026 (real-vs-real AUC between video collections as an "identity floor" for detector scores).
3. **Nobody we found reports that two real units of the same type are near-perfectly separable by a classifier in multivariate sensor data and draws the consequence for the discriminative score in time-series generation.** The separability itself is well known in neighbouring literatures (sensor-calibration fingerprinting, machine-ID classification, identity confounding, dataset/site classification).
4. **The discriminative score is already documented as unreliable** (TSGBench 2023; STEB 2025), for reasons of classifier variance, architecture dependence and data size. The specific failure through unit-identity cues is not among the documented reasons.
5. **Meta-evaluation protocols are mature in the image literature and are now appearing for time series** (STEB's modulated-transformation ladder; Silveira et al.'s RR/RS/SS plus perturbation design). STEB explicitly leaves sample-size sensitivity as future work.

---

## 1. Standard realism/fidelity metrics and benchmark suites

### 1.1 Metrics

| Metric | Definition | Reference value used as "good" | Known weaknesses (source) |
|---|---|---|---|
| **Discriminative score** (Yoon et al. 2019) | Post-hoc 2-layer LSTM trained to separate original from generated sequences; the reported number is the classification error on a held-out test set (later papers report \|accuracy − 0.5\|). | 0 (chance). The TimeGAN paper gives no real-vs-real row for it. | Post-hoc training randomness, architecture and configuration differ between papers, sensitive to dataset size, insensitive to sequence length (TSGBench §1.1, §6.3). Lowest fidelity-reliability class in STEB. Saturates at 0.5 for weak generators (GenTS; Tian et al. table). A copying generator scores perfectly. |
| **Predictive score** (Yoon et al. 2019) | Post-hoc sequence predictor trained on synthetic, tested on original; MAE (a TSTR variant). | The "Original" row (train on real, test on real). TimeGAN Table 2 reports it (e.g. Stocks .036, Energy .250; re-check). | Same post-hoc-model issues as above; tests one predictive relationship only; narrow dynamic range, so methods are often within noise of the Original row. |
| **TSTR / TRTS** (Esteban et al. 2017) | Train a task model on synthetic and test on real, and the reverse. | TRTR performance on the same real test set. | Needs a labelled task; depends on the task model; a single target relationship can be matched by unrealistic data (Zein & Urvoy 2022 show this for tabular "ML efficacy"). |
| **MMD** (Esteban et al. 2017 for time series; Gretton et al. for the statistic) | Kernel two-sample statistic between real and generated sets. | 0, or the value between two real sets. | Kernel and bandwidth choice; needs an embedding or flattening for long multivariate series. An unbiased estimator exists, which FID lacks (Binkowski et al. 2018; Jayasumana et al. 2024). |
| **Context-FID** (Jeha et al. 2022, PSA-GAN) | Fréchet distance between Gaussian fits to embeddings of real and generated windows from an unsupervised time-series encoder (originally Franceschi et al. 2019; later TS2Vec). | Lower is better; no absolute scale. The authors justify it by correlation with downstream forecasting error (Pearson 0.71, Spearman 0.67 averaged over datasets). | Encoder is trained per dataset, so values are not comparable across datasets; STEB finds the score changes by more than 1000 % MAPE between embedders with near-zero correlation for two embedder pairs (re-check); inherits FID's finite-sample bias and Gaussian assumption. |
| **Correlational / ACF scores** (Liao/Ni et al. Sig-W GAN line; adopted by Diffusion-TS and successors) | Norm of the difference between real and synthetic cross-correlation matrices; difference of autocorrelation functions up to a lag. | 0. | Second-order, linear statistics only; in STEB "Autocorrelation" has very low fidelity reliability (.083; re-check) although it ranks first for privacy. |
| **Marginal / moment differences** (TSGBench MDD, ACD, SD, KD) | Histogram difference of marginals; autocorrelation, skewness and kurtosis differences. | 0. | Deterministic and cheap, but blind to cross-channel dynamics. |
| **ED / DTW** (TSGBench) | Mean pointwise or warped distance between paired real and generated series. | 0. | Requires a pairing; rewards copying; TSGBench notes inconsistent behaviour on non-periodic data. |
| **Precision/recall family**: improved P&R (Kynkäänniemi et al. 2019), density/coverage (Naeem et al. 2020), α-precision/β-recall/authenticity (Alaa et al. 2022) | k-NN manifold or support estimates in an embedding space; separate fidelity, diversity and (Alaa) generalisation. | 1 for identical distributions (density/coverage have an analytic expectation). | P&R do not return the ideal value for identical distributions and are outlier-sensitive (Naeem et al.); all need an embedding for time series. α-precision ranks first for fidelity in STEB. |
| **C2ST** (Lopez-Paz & Oquab 2017) | Train any binary classifier on real vs generated; test accuracy is the statistic, with a simple null. | 0.5, with a p-value. | See section 2. |
| **pMSE / pMSE ratio** (Snoke et al. 2018; Raab et al. 2021) | Mean squared deviation of propensity scores from the mixing proportion, divided by its expectation under correct synthesis. | Ratio 1; rule of thumb below 10, better below 3. | Depends on the propensity model; the null assumes records are exchangeable. |
| **J-FTSD** (Narasimhan et al. 2024, Time Weaver) | Fréchet distance on joint embeddings of the series and its paired metadata from contrastively trained encoders; built for conditional generation. | Lower is better. | Encoder-dependent; no real-vs-real reference reported. |
| **Signature metrics** (Sig-W1, Sig-MMD) | Distances between expected path signatures. | 0. | Truncation level; cost grows quickly with dimension. Listed in STEB. SECONDARY for definitions. |

### 1.2 Benchmark suites and surveys

- **TSGBench** (Ang et al., PVLDB 17(3), 2023). Ten datasets, ten methods, twelve measures: discriminative score, predictive score, Contextual-FID, marginal distribution difference, autocorrelation difference, skewness difference, kurtosis difference, training time, t-SNE, distribution plot, Euclidean distance, DTW. Adds a "generalisation test" by domain adaptation and ranks methods with the Friedman test and Conover post-hoc. FULL TEXT.
- **TSGM** (Nikitin, Iannucci & Kaski, NeurIPS 2024 Datasets and Benchmarks). Library with metrics for similarity, downstream effectiveness, predictive consistency, diversity and privacy. ABSTRACT ONLY.
- **STEB** (Stenger, Leppich, Bauer & Kounev, arXiv 2505.21160, 2025). A benchmark of the *measures*, 41 of them, see section 4. FULL TEXT.
- **GenTS** (arXiv 2605.17804, 2026). Library covering synthesis, forecasting and imputation. FULL TEXT (skimmed).
- **Synthcity** (Qian et al. 2023) and **SDMetrics**. General synthetic-data libraries with detection metrics. SECONDARY (repositories only checked for licence).
- **Surveys.** Stenger et al., "Evaluation is key" (J. Big Data 2024): 83 measures from 56 papers, with a taxonomy and the finding that "there is currently no universal, generally accepted approach to evaluating synthetic time series". FULL TEXT. Stenger et al., "Thinking in Categories" (ACM JDIQ 16, 2024): quality categories for time-series synthesis. ABSTRACT ONLY (metadata). Borji (2018) and Theis et al. (2016) for the general generative-model background. ABSTRACT ONLY.
- **Conditional setting.** Time Weaver argues that Context-FID-style metrics ignore the paired condition: "These metrics do not penalize conditional generation approaches for their poor specificity". This matters for us because our generator is input-conditioned; unconditional metrics alone would not test whether the response to the throttle is right.

---

## 2. Published critiques of the discriminative score and the classifier two-sample test

**In time series.**

- **TSGBench §1.1 and §6.3** (FULL TEXT). Four stated problems for the discriminative and predictive scores: randomness of post-hoc training, architecture and configuration that vary across studies, sensitivity to dataset size, and the customary 24-step windows. Its robustness test generates 10,000 sine series and scores (i) identical original and generated sets and (ii) two independent draws from the same generator. All feature-based and distance-based measures and Contextual-FID behave; the discriminative and predictive scores do not: "the standard deviation of DS is notably high relative to the mean value", scores for independent draws were sometimes lower than for identical sets, and the discriminative score did not respond to sequence length. This is a real-vs-real control of type (a), on simulated data.
- **STEB** (FULL TEXT). Reliability indicator in [0,1] for the fidelity category: discriminative score .326 ± .274, against α-precision .783, coverage .769, C2ST .660, Context-FID .595 (re-check all; read from a flattened table). The paper's headline is that "the choice of upstream time series embedding heavily impacts the final score". It lists sensitivity to the sizes of real and synthetic sets as future work.
- **Saturation.** Tian et al. (2023) report the discriminative score for many baselines at .49 to .50 on EHR datasets (the ceiling), and GenTS notes for one dataset that "their DS all approached 0.5". At the ceiling the score cannot rank generators.
- **Copying.** A generator that reproduces the training set gets a perfect discriminative score; noted in the surveys and in an air-transport delay paper (SECONDARY). This is why the score must be paired with a memorisation test.

**For C2ST in general.**

- **Lopez-Paz & Oquab 2017** (FULL TEXT, partly). C2STs "return test statistics in interpretable units, have a simple null distribution"; power depends on classifier capacity and on the train/test split of the sample.
- **Kim, Ramdas, Singh & Wasserman 2021** (ABSTRACT ONLY). Theory of accuracy-based two-sample tests; permutation and Gaussian-approximation versions are consistent when the classifier's true error stays better than chance.
- **Bischoff et al. 2024, TMLR** (FULL TEXT). Three documented failure modes: a neural C2ST returns 0.5 with too few samples or a poorly chosen network, so a low score can be obtained by under-training the classifier; in high dimension small per-dimension shifts add up and C2ST stays near 1 for models that look good; two visibly different-quality models both score 1.0 on MNIST. Their protocol compares model-vs-data against data-vs-data: "we computed distances between subsets of real data".
- **Zein & Urvoy 2022** (FULL TEXT). On tabular data, generators with good ML-efficacy are detected by XGBoost with AUC above 0.80 to 0.92, whereas weaker classifiers give lower AUC: "our synthesized samples are still easily spotted by XGBoost". Classifier choice changes the verdict.
- **Trivial cues.** Grommelt et al. 2024 (ABSTRACT ONLY): generated-image detectors learn JPEG compression and image size rather than generation artefacts. Cakiroglu et al. 2026 (FULL TEXT, preprint): in generated-video benchmarks the label is collinear with the source collection; container frame-type counts alone reach AUC 0.999 on one benchmark, and motion vectors separate *real collections from one another* at AUC 0.51 to 0.98. Their conclusion: "A benchmark score is therefore best read together with that level". This is the closest published statement of the logic behind C1, in another modality and for detector benchmarks.

**What is missing.** No source found states that, in multi-entity sensor data, a real-vs-synthetic classifier is dominated by entity identity (sensor offsets, calibration), nor measures real-entity-vs-real-entity separability as the reference for the discriminative score.

---

## 3. Who uses a real-vs-real reference, and of which kind

(a) = random split of one pool (holdout, train-vs-test, disjoint subsets). (b) = between entities. (c) = across time.

| Work | Data | Kind | Rule or formula (paraphrased unless quoted) | Depth |
|---|---|---|---|---|
| Yoon et al. 2019 (TimeGAN) | Sines, stocks, energy, events | (a), predictive score only | "Original" row = predictor trained and tested on real data. No real-vs-real row for the discriminative score. | FULL TEXT |
| Esteban et al. 2017 (RCGAN) | ICU, MNIST-as-series | (a), for memorisation | MMD three-sample test (Bounliphone et al.) with X generated, Y test, Z train: is MMD(X,Y) no larger than MMD(X,Z)? Also a KS test on reconstruction errors of train vs test points. Used to detect copying, not as a realism bar. | FULL TEXT |
| Bounliphone et al. 2016 | Images | relative test | Tests whether one sample is closer (in MMD) to a reference than another sample is. The statistical machinery for "distance to real no larger than a comparator distance". | SECONDARY (search summary; abstract not fetched) |
| Lucic et al. 2018 | Images | (a) | FID between a random train subsample and the test set, repeated 50 times: mean 2.27 (CelebA), 5.19 (CIFAR10), 2.60 (Fashion-MNIST), 1.25 (MNIST) (re-check). "FID has a slight bias, but low variance on samples of size 10000". | FULL TEXT |
| Snoke et al. 2018; Raab et al. 2021 | Tabular microdata | analytic null | pMSE divided by its expectation under correct synthesis; "aim for utility ratios below 10". | Raab FULL TEXT; Snoke ABSTRACT ONLY |
| Platzer & Reutterer 2021 | Tabular, mixed type | (a) | Fidelity F = mean total-variation distance over k-way marginals. Report F(T,S)/F(T,H) with T train, S synthetic, H holdout: "a ratio of 1 would be optimal". Privacy: share of synthetic records closer to train than to holdout should be about 50 %. | FULL TEXT |
| Sidorenko et al. 2025 (MOSTLY AI QA) | Tabular and sequential tabular | (a) | Every metric is paired with a train-vs-holdout counterpart, including the discriminator: train-vs-holdout AUC "Serves as reference for discriminator_auc_training_synthetic". | FULL TEXT |
| Osuala et al. 2023 (medigan) | Medical images | (a) | FID_rr between two random real sets as lower bound; ratio rFID = FID_rr / FID_rs. They ask authors to "routinely report the lower bound FIDrr and the FID ratio rFID". | FULL TEXT |
| Bischoff et al. 2024 | Decision-time data, chest X-rays | (a) | Distances between subsets of real data give the baseline; model values are read against them. | FULL TEXT |
| Adib et al. 2023 | ECG beats | (a) | Linear-kernel MMD "between two disjoint sets of real samples is shown as well" (value 0.0 against 1.0 to 44 for generators); a "Real" row for DTW and Fréchet distance to a template. | FULL TEXT |
| Tian et al. 2023 (TimeDiff, EHR) | ICU/EHR time series | (a) | "Real Data" row for the discriminative score (.004 to .019 across five datasets; re-check) and for the predictive score; several baselines sit at .49 to .50. | FULL TEXT (tables) |
| Ang et al. 2023 (TSGBench §6.3) | Simulated sines | (a) | Scores for identical sets and for two independent draws of the same process. | FULL TEXT |
| Stenger et al. 2025 (STEB) | Ten datasets | (a) | Real data split into D_train, D_rs, D_held-out; eight measures need the held-out real set; for NDB the cluster-matching procedure is run again on held-out real data and the score is the real-real vs real-synthetic difference. | FULL TEXT |
| Norgaard et al. 2018 (RTS/RTR) | Wearable sensor data | (a), pooled | Mean cosine similarity of a synthetic sample to 10 random real samples (RTS) against mean real-to-real similarity over the real set (RTR); target RTS − RTR ≈ 0. Whether RTR pairs cross subjects is not stated in the survey. | SECONDARY (via Stenger et al. 2024) |
| Silveira et al. 2026 | Intracranial EEG, 25 patients, 3 s segments | (a), segment pairs | RR/RS/SS protocol: all-vs-all real–real, real–synthetic and synthetic–synthetic pairs; Mann–Whitney U and Cliff's Δ for RR vs RS; "normalization strategies based on real-data variability"; phase-randomised surrogates as negative controls; graded perturbations with effect sizes and Spearman monotonicity. Real pairs are segments from one pool, not a patient-vs-patient contrast. | FULL TEXT of the preprint; published abstract |
| Ramesh et al. 2026 | EV battery current conditioned on speed and ambient temperature; 12k trips, 9 vehicles | (a) | Wasserstein distance generated-vs-real 0.0029, "below the real vs real reference distance of 0.0085", where the reference is the distance between two subsets of measured data from a random 70/15/15 trip split. No vehicle-vs-vehicle reference. Closest in *setting* to ours (exogenous-conditioned, multi-vehicle sensor data). | FULL TEXT, preprint |
| Shrivastava 2026 | Tabular | (a) | Preregistered benchmark: "A disjoint sample of real training rows is the reference ceiling". | FULL TEXT (parts), preprint |
| Chai et al. 2024 | Smart-meter load profiles | (a) and (c) splits, for privacy | Households randomly split into training and holdout; years split into training (2012–13) and evaluation (2014). Splits serve generalisation and privacy tests, not a realism bar. | FULL TEXT (parts) |
| **Dahmen & Cook 2019 (SynSys)** | Smart-home sensor event sequences, 10 homes | **(b) and (c)** | DTW and Euclidean distance between one week of real data and (i) a week of real data from a different home over the same period, (ii) real data from the same home at another time of year, (iii) random permutation, (iv) synthetic. Table 4 (re-check): DTW random 364,392; another home 302,221; another time 311,438; synthetic 194,011. Used to argue the synthetic week is closer than those references; no test characterisation. Quote: "data from another home, and data from another time period". | FULL TEXT |
| **Tushar et al. 2025 (NodMAISI)** | Lung CT, six public datasets | **(b)**, datasets as entities | Cross-dataset real-to-real FID matrix; rule: "Using the range of real-to-real FID values as a reference for expected clinical realism"; one generator fell outside that range for 2 of 6 datasets, the other inside for all. | FULL TEXT (passage), preprint |
| **Cakiroglu et al. 2026** | Generated-video detection, six real collections | **(b)**, collections as entities | Real-vs-real AUC of a shared linear readout between two real sources, called the identity floor when both sources belong to one benchmark and the identity distance when they come from different benchmarks. A detector's margin over the floor is reported. They also measure false-positive rates on other real collections at a 5 % threshold. | FULL TEXT (parts), preprint |
| Elmquist et al. 2022 | Camera simulation for robots | (a)-like intra-domain | Real-vs-real and sim-vs-sim comparisons "can provide a baseline expectation for the performance shift" of a perception algorithm. | FULL TEXT (parts) |
| Farahzadi et al. 2025 | Resting-state EEG | geometry, not a reference | Compares the inter-subject distance geometry (RDMs) of real and generated cohorts by Spearman correlation. No real-vs-real distance used as a bar. | FULL TEXT (parts) |

**Answers to the specific questions.**

- *Has (b) been done for multi-entity sensor data?* Once, descriptively, for discrete smart-home event streams (SynSys). Not found for continuous multivariate physical sensor channels, not with a classifier statistic, and not as a declared pass/fail rule.
- *Has anyone reported that real entities are themselves near-perfectly separable?* Yes, repeatedly, but outside generative-model evaluation: accelerometer and gyroscope calibration fingerprints identify same-model phones (Bojinov et al. 2014; Zhang et al. 2019, whose fingerprint "does not change over time or after factory reset"); 40 same-model electrical devices are told apart from current draw (Ronkin & Bykhovsky 2023, about 94 % per a search summary, SECONDARY for the figure); machine-ID classification within one machine type is the standard auxiliary task in anomalous-sound detection (Giri et al. 2020: "train a network to identify the machine ID that a recording belongs to"); classifiers trained record-wise on wearable data learn the subject (Saeb et al. 2017; Chaibub Neto et al. 2019: "these models learn to identify subjects, in addition to diagnostic signal"); MRI scanners/sites are separable after harmonisation (Glocker et al. 2019: "a classifier can easily distinguish between the origin of the data"); image datasets are separable (Liu & He 2025: "84.7% accuracy on held-out validation data for the three-way classification problem"). In generative evaluation, only Cakiroglu et al. 2026 (video) and Tushar et al. 2025 (CT, via FID heterogeneity) make the link.
- *Type (c)?* SynSys (another time of year) is the only realism-bar use found. Temporal splits otherwise appear as train/evaluation periods.

---

## 4. Meta-evaluation methodology: how good papers validate a metric

**Protocols found, with the concrete recipe.**

1. **Null calibration on real-vs-real.** Lucic et al. 2018: random partition, 50 resamples, report mean and deviation of the metric where the true distance is zero. Naeem et al. 2020: check the metric returns its ideal value for identical distributions and derive the expectation analytically; their criticism of precision/recall is that "they fail to detect the match between two identical distributions". TSGBench: identical sets, then independent draws. Silveira et al.: RR vs RS vs SS with effect sizes.
2. **Controlled perturbation ladder.** Heusel et al. 2017: six disturbance types (Gaussian noise, blur, black rectangles, swirl, salt-and-pepper, contamination with another dataset) at increasing levels; "The FID captures the disturbance level very well". STEB: 13 transformations (Gaussian noise, label corruption, channel misalignment, mode collapse, mode dropping, moving average, rare-event drop, reverse substitution, salt-and-pepper, segment leaking, STL-component rescaling, substitution, wavelet rescaling), each modulated by κ = 0.0, 0.1, …, 1.0; reliability = fraction of score pairs along the κ path ordered as expected, averaged over transformations, 10 datasets and 10 seeds; expected behaviour (improve, worsen, constant, n/a) is fixed a priori per category. Silveira et al.: amplitude scaling, band-limited modulation, smoothing, additive noise, mode removal, duplication; standardised effect size with bootstrap 95 % interval and Spearman ρ for monotonicity. Jayasumana et al. 2024: progressive distortion where FID first *improves*, a counter-example worth copying as a test.
3. **Sample-size bias.** Chong & Forsyth 2020: FID and IS are biased and "the bias term depends on the particular model being evaluated"; compute at several N and extrapolate to N → ∞. Binkowski et al. 2018: no unbiased FID estimator; use an unbiased MMD-type statistic (KID). Jayasumana et al. 2024: FID "produces inconsistent results when varying the sample size". Bischoff et al. 2024: sweep N from 50 upward with five seeds for sliced-Wasserstein, C2ST and MMD, on both a same-distribution pair and a different-distribution pair; at N = 50 all fail and C2ST fails in the opposite direction (reports 0.5).
4. **Ranking consistency and construct validity.** Xu et al. 2018 pose the problem as "how to evaluate the evaluation metrics" and test discriminability, mode dropping/collapse, overfitting detection, transformation robustness and sample efficiency. Alaa et al. 2022: does the metric recover the ranking of generators given by downstream performance? El Emam et al. 2022: 6 utility metrics, 30 datasets, 3 generators, 20 synthetic sets each; metrics judged by their ability to rank generators by the AUROC/AUPRC gap; utility metrics "have not been validated in general or for comparing SDG methods". Jeha et al. 2022: Pearson and Spearman correlation with downstream error. TSGBench: Friedman test with Conover post-hoc on method ranks. Shrivastava 2026: Kendall τ of rankings between adjacent training-size rungs, with a preregistered threshold.
5. **Dependence on the instrument.** STEB: recompute every embedding-based measure under three embedders and report MAPE and Pearson correlation between score sets. Zein & Urvoy: several detector classifiers. Osuala et al.: FID under two feature extractors and two normalisations.
6. **Error rates of a decision rule.** Lopez-Paz & Oquab and Kim et al. for the null of an accuracy statistic; Bounliphone et al. for a relative-distance test; Cakiroglu et al.: fix the threshold at a 5 % false-positive rate on one real collection and measure the rate on other real collections (15 % or more), which is the analogue of our false-fail rate on a held-out real unit.
7. **Unit of analysis.** Saeb et al. and Chaibub Neto et al.: split and permute at the subject level; the subject-wise label permutation gives a null that isolates identity confounding. For us the independent unit is the aircraft (and the flight within it), not the window.

**Protocol to reuse for C3 (assembled from the above).**

- A. Three nulls per statistic: same unit random split of flights (a), same unit early vs late (c), unit vs unit (b). Report each with resampling intervals at flight level.
- B. Bar stability: compute the between-unit distance for every ordered pair of real units and report its spread; state the pass rule against a pre-declared summary (for example the maximum, or a chosen quantile, of real-pair distances).
- C. False-fail rate: leave one real unit out, build the bar from the remaining units, and judge the held-out unit as if it were synthetic; repeat over units.
- D. Sensitivity ladder: apply graded, physically meaningful perturbations to real data (offset, gain, lag, smoothing, cross-channel decoupling, added noise) and score monotonicity STEB-style (fraction of concordant pairs along the ladder) plus the smallest perturbation level detected at the bar.
- E. Sample-size curve: recompute every distance and the bar at several numbers of flights; fit against 1/N as in Chong & Forsyth; state the minimum N at which the verdict is stable.
- F. Instrument dependence: for any classifier-based diagnostic, at least two classifier families and several seeds.
- G. Ranking check: the learned baselines of section 5 give more than one generator, so rank agreement across statistics (Kendall τ, Friedman/Conover) can be reported.

---

## 5. Learned generator baselines for an input-conditioned multivariate sensor setting

Requirement: exogenous time series in (throttle, altitude, Mach, air temperature), sensor channels out, sequences of thousands of steps.

**What the standard unconditional baselines can and cannot do.** TimeGAN, TimeVAE, Diffusion-TS, TSDiff, LS4 and ImagenTime are the names reviewers know from TSGBench-style tables, but they model p(x) on short windows (commonly 24 steps) or with class labels; none takes a time-varying exogenous input out of the box. ImagenTime and LS4 address long sequences but unconditionally. They are not appropriate as primary baselines; one may be included, windowed, only to show how the standard metrics behave.

| Candidate | Family | Exogenous time-series conditioning | Long sequences | Code and licence (checked 2026-11-21 via the GitHub API) | Compute (as stated in the papers, else not verified) |
|---|---|---|---|---|---|
| **LSTM/GRU or TCN simulation model** (Andersson et al. 2019) | Neural system identification, deterministic | Native (u → y) | Trained on sub-sequences, simulated free-run on full flights | Trivial to implement; reference implementations in `forgi86/pytorch-ident` (MIT), `forgi86/dynonet` (MIT) | CPU or one small GPU (not verified in paper) |
| **Deep subspace encoder, SUBNET** (Beintema, Schoukens & Tóth, Automatica 2023; L4DC 2021) | Neural state-space identification | Native | Multiple-shooting on truncated sections; designed to make simulation-error training affordable on large data | `MaartenSchoukens/deepSI`, BSD 3-Clause | One GPU (not verified) |
| **Deep state-space / VAE-RNN family** (Gedon, Wahlström, Schön & Ljung 2021) | Probabilistic latent-variable sequence model | Native: trained on input–output pairs and evaluated in open loop on nonlinear identification benchmarks | RNN-based, any length | `dgedon/DeepSSM_SysID`: **no licence file**, so reimplement or ask | One GPU (not verified) |
| **DeepAR-style autoregressive RNN with dynamic covariates** (Salinas et al. 2017) | Probabilistic autoregressive | Covariates are part of the method (stated from general knowledge of the method and GluonTS; not re-read here) | Sampled step by step, any length | `awslabs/gluonts`, Apache-2.0 | CPU or one GPU |
| **CSDI** (Tashiro et al., NeurIPS 2021) | Conditional score-based diffusion | Conditions on observed entries through a mask, plus side information; treating input channels as always observed gives p(outputs \| inputs) | Transformer over time; paper experiments use tens of steps (36, 48); needs windowing | `ermongroup/CSDI`, MIT | One GPU |
| **SSSD** (Lopez Alcaraz & Strodthoff, TMLR 2022) | Conditional diffusion with S4 layers (DiffWave-style) | Same mask mechanism | Built for long dependencies; experiments at L = 1000 | `AI4HealthUOL/SSSD`, MIT | One GPU |
| **Time Weaver** (Narasimhan et al., ICML 2024) | Diffusion conditioned on categorical, continuous and time-variant metadata, built on CSDI and SSSD backbones | Yes, this is its purpose | Experiments at 96 to 1000 steps | `UTAustin-SwarmLab/TimeWeaver-CPS` (created Oct 2026; **no licence detected**) | Inference timed on one RTX A5000 |
| **DiffWave** (Kong et al., ICLR 2021) | Diffusion vocoder with a local conditioner | Yes (upsampled conditioning sequence) | Tens of thousands of samples | `lmnt-com/diffwave`, Apache-2.0 | One GPU |
| **RCGAN** (Esteban et al. 2017) | Recurrent conditional GAN | Condition is concatenated at every step; published use is static labels | RNN | `ratschlab/RGAN`, MIT, archived, TensorFlow 1 | One GPU |
| **TimeGAN** (Yoon et al. 2019) | GAN with embedding and supervised loss | No | 24-step windows in the paper | `jsyoon0823/TimeGAN`, Apache-2.0 header (GitHub reports no SPDX match) | One GPU |
| **DoppelGANger** (Lin et al., IMC 2020) | GAN with static metadata | Static attributes only | Batched generation | `fjxmlzn/DoppelGANger`, BSD-3-Clause-Clear | One GPU |
| **TimeAutoDiff** (Suh et al. 2024) | Latent diffusion with time-varying metadata conditioning | Yes per abstract | Not checked | Not checked | Not checked |

**Recommended shortlist (three, plus one optional).**

1. **Deterministic neural system-identification model**: a GRU/TCN simulation model, or SUBNET via deepSI. It is the accepted data-driven counterpart of a physics model in the identification community, takes exogenous inputs natively, runs on full flights, and is cheap. It answers "would any black-box fit do as well as the physics model?".
2. **Probabilistic sequence model with exogenous inputs**: a VAE-RNN/deep state-space model in the Gedon et al. formulation (reimplemented, because the reference code has no licence), or DeepAR with dynamic covariates from GluonTS. It supplies stochastic output, so within-condition variability can be compared.
3. **Conditional diffusion**: SSSD (or CSDI) with the four input channels as always-observed conditioning, on overlapping windows. Time Weaver is the citation that this construction is an accepted conditional generator and that conditional generation needs condition-aware metrics.
4. *Optional* **conditional GAN** (RCGAN-style), only if a reviewer insists on a GAN; the maintained code base is weak and the family underperforms diffusion in recent comparisons.

Caveats to state in the paper: windowed diffusion and GAN models do not guarantee continuity across window joins; all learned baselines are trained on the same real units from which the bar is built, so unit-level splits are mandatory (train on some tails, judge on others); compute figures above are mostly not verified.

---

## 6. Venues and framing

| Venue | Evidence that it takes this kind of paper | Notes |
|---|---|---|
| NeurIPS Evaluations & Datasets track (formerly Datasets & Benchmarks) | TSGM appeared in the 2024 D&B track. The 2026 call (read through a fetch summary, so paraphrased) lists analyses of benchmark failure modes and saturation, stress-tests of prior evaluations, new protocols, and negative results and critical analyses as in scope, and does not require a new model. | Requires hosted, documented code and data at submission; asks authors to state what claims the evaluation supports, under what assumptions and limits. |
| TMLR | Bischoff et al. 2024; SSSD 2022. Acceptance rests on whether claims are supported by evidence and whether some audience would be interested; novelty is not required (fetch summary, paraphrased). | Good fit for a pre-registered negative result with narrow claims. |
| PVLDB | TSGBench (17(3), 2023). | Benchmark papers with broad dataset coverage. |
| ICML / ICLR / NeurIPS main | Alaa et al. 2022 and Naeem et al. 2020 (ICML), Jeha et al. 2022 and Liu & He 2025 (ICLR), Stein et al. 2023 (NeurIPS). | Usually require a new metric with breadth across datasets. |
| Journal of Big Data; ACM JDIQ; CVIU; Frontiers in Big Data; JRSS-A; JMIR Medical Informatics; Sensors | Stenger et al. 2024; Stenger et al. 2024b; Ismail-Fawaz et al. 2025; Platzer & Reutterer 2021; Snoke et al. 2018; El Emam et al. 2022; Dahmen & Cook 2019. | Domain or methodology journals; slower but tolerant of single-domain studies. |
| Workshops | NeurIPS Table Representation Learning workshop (Zein & Urvoy 2022). | A route for the C1 finding alone. |

**What reviewers are likely to ask** (inferred from the track rules and from what the accepted papers above contain; no referee reports could be read):

- Generality beyond one dataset and one aircraft type. This is the main exposure. Every accepted metric paper above uses several datasets (STEB and TSGBench use ten). A second multi-entity sensor dataset, even a public non-aviation one, would blunt it.
- Comparison with the standard metrics (discriminative, predictive, Context-FID, correlational, TSTR) computed on the same data, including their real-vs-real values.
- Learned baselines, not only the physics model.
- Sensitivity ladders, sample-size curves, several seeds, intervals at the right unit (aircraft, flight).
- Classifier and embedding ablations for any learned instrument.
- An explicit account of how the bar is set and whether it was fixed before the results (pre-registration helps here; cite Hofman et al. 2023).
- A statement of what passing would and would not license (the bar is necessary, not sufficient).

---

## 7. Verdicts on the candidate claims

### C1. Real units are near-perfectly separable, so an unreferenced discriminative score cannot be the realism criterion

**Verdict: PARTLY DONE.**

- *The separability of same-type real units by sensor identity cues*: ALREADY DONE in other literatures (Bojinov et al. 2014; Zhang et al. 2019; Giri et al. 2020; Saeb et al. 2017; Chaibub Neto et al. 2019; Glocker et al. 2019; Liu & He 2025).
- *The consequence for real-vs-generated classifier scores*: done for generated-video detection benchmarks by Cakiroglu et al. 2026 (identity floor between real collections), for generated-image detection by Grommelt et al. 2024 (format cues), and as a random-split reference for a tabular discriminator by Sidorenko et al. 2025.
- *In time-series generation evaluation*: NO PRIOR WORK FOUND. The only real-vs-real discriminative scores found are random splits (Tian et al. 2023; TSGBench on sines), which give values near zero and so suggest the opposite of our finding. No paper found measures unit-vs-unit separability for aircraft flight-recorder data from the machine-learning side. (A search hit, a NASA-hosted fleet fuel-flow modelling paper and a tail-specific performance thesis, shows tail-to-tail differences are recognised in aviation; these were not read and belong to the aero notes.)

Closest prior works: Cakiroglu et al. 2026; Chaibub Neto et al. 2019; Sidorenko et al. 2025 (with TSGBench/STEB for the general unreliability of the score).

Defensible wording: "To our knowledge this is the first measurement of between-unit separability for same-type aircraft in flight-recorder engine channels, and the first demonstration in time-series generation that a real-vs-synthetic classifier score is uninterpretable without a between-unit real-vs-real reference. The underlying phenomenon, classifiers keying on source identity rather than realism, is documented for images, video and wearable data [cite]." Avoid "we show the discriminative score is flawed" (already shown, for other reasons) and avoid implying the phenomenon is new.

### C2. Two-level real-to-real reference (between units, and within a unit across time) as the acceptance bar

**Verdict: PARTLY DONE.**

- Type (a) references: ALREADY DONE widely (table in section 3).
- Type (b) and (c) as descriptive baselines: done by Dahmen & Cook 2019 (other home; other time period; smart-home event data), and type (b) as an acceptance band by Tushar et al. 2025 (CT datasets) and as a floor by Cakiroglu et al. 2026 (video collections).
- The rule "pass if distance(synthetic, real) ≤ distance(real, real)" in general form: Platzer & Reutterer's ratio, medigan's rFID and Ramesh et al.'s comparison are the same idea with a random-split reference; Bounliphone et al.'s relative-similarity test is the formal statistical version.
- NOT FOUND: the two levels used together as a declared pass/fail rule, per behavioural statistic, on continuous multivariate sensor recordings from several physical units, with the unit as the resampling unit.

Closest prior works: Dahmen & Cook 2019; Tushar et al. 2025; Platzer & Reutterer 2021 (and Ramesh et al. 2026 for the setting).

Defensible wording: "Real-to-real references have been used as descriptive baselines, mostly from random splits [cite], and occasionally between entities [Dahmen & Cook; Tushar et al.; Cakiroglu et al.]. We formalise a two-level reference, between units and within a unit over time, as a pre-declared acceptance rule for behavioural statistics, and characterise its error rates." Do not write "we introduce real-vs-real baselines".

### C3. Characterising the test: bar stability across unit pairs, false-fail rate, sensitivity, sample-size dependence

**Verdict: PARTLY DONE as methodology; NO PRIOR WORK FOUND for a between-unit-referenced test on sensor time series.**

Every ingredient has a precedent: perturbation ladders (Heusel et al. 2017; STEB 2025; Silveira et al. 2026), sample-size bias (Chong & Forsyth 2020; Bischoff et al. 2024; Jayasumana et al. 2024), null behaviour (Lucic et al. 2018; Naeem et al. 2020; TSGBench), false-positive rate on unseen real sources (Cakiroglu et al. 2026), ranking stability (TSGBench; El Emam et al. 2022). None is applied to a unit-referenced acceptance bar, and STEB names sample-size sensitivity of time-series measures as open.

Closest prior works: STEB (Stenger et al. 2025); Silveira et al. 2026; Cakiroglu et al. 2026.

Defensible wording: "We adapt established metric-validation protocols [cite] to a unit-referenced acceptance test and report, for the first time to our knowledge, its bar stability, false-fail rate on held-out real units, sensitivity to graded perturbations and sample-size dependence." With few aircraft the false-fail rate has a coarse resolution; say so with the count.

### C4. Pre-registered negative result: a physics-based engine model fails the bar

**Verdict: NO PRIOR WORK FOUND in this area of the literature** (machine-learning evaluation). Looked for: pre-registered evaluations of generative or simulation models against real-to-real bars; found pre-registration advocacy (van Miltenburg et al. 2021; Hofman et al. 2023) and one preregistered synthetic-tabular benchmark with a falsified prediction (Shrivastava 2026, single-author preprint). Whether engine models have been validated this way is a question for the aero/V&V notes, not settled here.

Closest prior works: Hofman et al. 2023; Shrivastava 2026; Bischoff et al. 2024 (scientific simulators judged against a real-vs-real baseline, not pre-registered).

Defensible wording: "In a pre-registered evaluation, the physics-based model as configured (open-loop, deterministic, plus sensor texture) did not meet the real-to-real bar on [named statistics]." Keep the claim to this model, this configuration and this data; do not generalise to physics-based models as a class, and state the credibility ceiling.

---

## 8. Reference list

Depth tags as defined at the top.

1. Adib E., Fernandez A., Afghah F., Prevost J. (2023). Synthetic ECG Signal Generation using Probabilistic Diffusion Models. arXiv:2303.02475. FULL TEXT (evaluation section).
2. Alaa A., van Breugel B., Saveliev E., van der Schaar M. (2022). How Faithful is your Synthetic Data? Sample-level Metrics for Evaluating and Auditing Generative Models. ICML, PMLR 162. arXiv:2102.08921. FULL TEXT (parts).
3. Andersson C., Ribeiro A. H., Tiels K., Wahlström N., Schön T. B. (2019). Deep Convolutional Networks in System Identification. IEEE CDC. arXiv:1909.01730. ABSTRACT ONLY.
4. Ang Y., Huang Q., Bao Y., Tung A. K. H., Huang Z. (2023). TSGBench: Time Series Generation Benchmark. PVLDB 17(3):305–318. doi:10.14778/3632093.3632097; arXiv:2309.03755. FULL TEXT.
5. Beintema G. I., Schoukens M., Tóth R. (2023). Deep Subspace Encoders for Nonlinear System Identification. Automatica. arXiv:2210.14816. ABSTRACT ONLY. Also Beintema, Tóth, Schoukens (2021), Nonlinear state-space identification using deep encoder networks, L4DC, arXiv:2012.07697. ABSTRACT ONLY.
6. Betzalel E., Penso C., Navon A., Fetaya E. (2022). A Study on the Evaluation of Generative Models. arXiv:2206.10935. ABSTRACT ONLY.
7. Binkowski M., Sutherland D. J., Arbel M., Gretton A. (2018). Demystifying MMD GANs. ICLR. arXiv:1801.01401. ABSTRACT ONLY (bias statements relied on via Jayasumana et al. and Chong & Forsyth).
8. Bischoff S., Darcher A., Deistler M., Gao R., Gerken F., Gloeckler M., Haxel L., Kapoor J., Lappalainen J. K., Macke J. H., Moss G., Pals M., Pei F., Rapp R., Sağtekin A. E., Schröder C., Schulz A., Stefanidi Z., Toyota S., Ulmer L., Vetter J. (2024). A Practical Guide to Sample-based Statistical Distances for Evaluating Generative Models in Science. TMLR. arXiv:2403.12636. FULL TEXT.
9. Bojinov H., Michalevsky Y., Nakibly G., Boneh D. (2014). Mobile Device Identification via Sensor Fingerprinting. arXiv:1408.1416. ABSTRACT ONLY.
10. Borji A. (2018). Pros and Cons of GAN Evaluation Measures. arXiv:1802.03446. ABSTRACT ONLY.
11. Bounliphone W., Belilovsky E., Blaschko M. B., Antonoglou I., Gretton A. (2016). A Test of Relative Similarity for Model Selection in Generative Models. ICLR. arXiv:1511.04581. SECONDARY MENTION (search summary; also cited and used in Esteban et al.).
12. Cakiroglu M. O., Lu Z., Dalkilic M., Kurban H. (2026). Where the Real Clips Came From: Corpus Identity in AI-Generated Video Detection. arXiv:2606.31004 (preprint). FULL TEXT (abstract, introduction, related work, recommendations).
13. Chai S., Chadney G., Avery C., Grunewald P., Van Hentenryck P., Donti P. L. (2024). Defining 'Good': Evaluation Framework for Synthetic Smart Meter Data. arXiv:2407.11785. FULL TEXT (parts).
14. Chaibub Neto E., Pratap A., Perumal T. M., et al. (2019). Detecting the impact of subject characteristics on machine learning-based diagnostic applications. npj Digital Medicine 2. doi:10.1038/s41746-019-0178-x. FULL TEXT (parts).
15. Chong M. J., Forsyth D. (2020). Effectively Unbiased FID and Inception Score and where to find them. CVPR. arXiv:1911.07023. FULL TEXT (abstract and introduction).
16. Dahmen J., Cook D. (2019). SynSys: A Synthetic Data Generation System for Healthcare Applications. Sensors 19(5):1181. doi:10.3390/s19051181. FULL TEXT.
17. El Emam K., Mosquera L., Fang X., El-Hussuna A. (2022). Utility Metrics for Evaluating Synthetic Health Data Generation Methods: Validation Study. JMIR Medical Informatics 10(4):e35734. doi:10.2196/35734. ABSTRACT ONLY.
18. Elmquist A., Serban R., Negrut D. (2022). A performance contextualization approach to validating camera models for robot simulation. arXiv:2208.01022. FULL TEXT (parts).
19. Esteban C., Hyland S. L., Rätsch G. (2017). Real-valued (Medical) Time Series Generation with Recurrent Conditional GANs. arXiv:1706.02633. FULL TEXT.
20. Farahzadi Y., Ansarinia M., Kekecs Z. (2025). A Deep Generative Model for Resting-State EEG Synthesis and Transferable Representation Learning. arXiv:2503.02636. FULL TEXT (parts).
21. Forgione M., Piga D. (2020). dynoNet: a neural network architecture for learning dynamical systems. arXiv:2006.02250. ABSTRACT ONLY.
22. Gedon D., Wahlström N., Schön T. B., Ljung L. (2021). Deep State Space Models for Nonlinear System Identification. IFAC SYSID. arXiv:2003.14162. FULL TEXT (parts).
23. Giri R., Tenneti S. V., Cheng F., Helwani K., Isik U., Krishnaswamy A. (2020). Self-Supervised Classification for Detecting Anomalous Sounds. DCASE Workshop. https://dcase.community/documents/workshop2020/proceedings/DCASE2020Workshop_Giri_65.pdf. FULL TEXT (parts; no accuracy figure extracted).
24. Glocker B., Robinson R., Castro D. C., Dou Q., Konukoglu E. (2019). Machine Learning with Multi-Site Imaging Data: An Empirical Study on the Impact of Scanner Effects. arXiv:1910.04597. ABSTRACT ONLY.
25. Grommelt P., Weiss L., Pfreundt F.-J., Keuper J. (2024). Fake or JPEG? Revealing Common Biases in Generated Image Detection Datasets. arXiv:2403.17608. ABSTRACT ONLY.
26. Heusel M., Ramsauer H., Unterthiner T., Nessler B., Hochreiter S. (2017). GANs Trained by a Two Time-Scale Update Rule Converge to a Local Nash Equilibrium. NeurIPS. arXiv:1706.08500. FULL TEXT (FID sections).
27. Hofman J. M., Chatzimparmpas A., Sharma A., Watts D. J., Hullman J. (2023). Pre-registration for Predictive Modeling. arXiv:2311.18807. ABSTRACT ONLY.
28. Ismail-Fawaz A., Devanne M., Berretti S., Weber J., Forestier G. (2025). Establishing a unified evaluation framework for human motion generation: A comparative analysis of metrics. CVIU 254:104337. arXiv:2405.07680. ABSTRACT ONLY (body grepped without finding a real-vs-real passage).
29. Jayasumana S., Ramalingam S., Veit A., Glasner D., Chakrabarti A., Kumar S. (2024). Rethinking FID: Towards a Better Evaluation Metric for Image Generation. CVPR. arXiv:2401.09603. FULL TEXT (parts).
30. Jeha P., Bohlke-Schneider M., Mercado P., et al. (2022). PSA-GAN: Progressive Self Attention GANs for Synthetic Time Series. ICLR. arXiv:2108.00981. FULL TEXT (parts). Quote used in table: "the Context-FID score correlates with the downstream forecasting performance".
31. Kim I., Ramdas A., Singh A., Wasserman L. (2021). Classification accuracy as a proxy for two-sample testing. Annals of Statistics 49:411–434. doi:10.1214/20-AOS1962. ABSTRACT ONLY.
32. Kong Z., Ping W., Huang J., Zhao K., Catanzaro B. (2021). DiffWave: A Versatile Diffusion Model for Audio Synthesis. ICLR. arXiv:2009.09761. ABSTRACT ONLY.
33. Kynkäänniemi T., Karras T., Laine S., Lehtinen J., Aila T. (2019). Improved Precision and Recall Metric for Assessing Generative Models. NeurIPS. arXiv:1904.06991. ABSTRACT ONLY.
34. Lin Z., Jain A., Wang C., Fanti G., Sekar V. (2020). Using GANs for Sharing Networked Time Series Data. IMC. arXiv:1909.13403. ABSTRACT ONLY.
35. Liu Z., He K. (2025). A Decade's Battle on Dataset Bias: Are We There Yet? ICLR. arXiv:2403.08632. ABSTRACT ONLY.
36. Lopez Alcaraz J. M., Strodthoff N. (2022). Diffusion-based Time Series Imputation and Forecasting with Structured State Space Models. TMLR. arXiv:2208.09399. FULL TEXT (parts).
37. Lopez-Paz D., Oquab M. (2017). Revisiting Classifier Two-Sample Tests. ICLR. arXiv:1610.06545. FULL TEXT (parts).
38. Lucic M., Kurach K., Michalski M., Gelly S., Bousquet O. (2018). Are GANs Created Equal? A Large-Scale Study. NeurIPS. arXiv:1711.10337. FULL TEXT (metric section).
39. Naeem M. F., Oh S. J., Uh Y., Choi Y., Yoo J. (2020). Reliable Fidelity and Diversity Metrics for Generative Models. ICML. arXiv:2002.09797. FULL TEXT (parts).
40. Narasimhan S. S., Agarwal S., Akcin O., Sanghavi S., Chinchali S. (2024). Time Weaver: A Conditional Time Series Generation Model. ICML. arXiv:2403.02682. FULL TEXT (parts).
41. Nikitin A., Iannucci L., Kaski S. (2024). TSGM: A Flexible Framework for Generative Modeling of Synthetic Time Series. NeurIPS Datasets and Benchmarks. arXiv:2305.11567. ABSTRACT ONLY.
42. Norgaard S., Saeedi R., Sasani K., Gebremedhin A. H. (2018). Synthetic Sensor Data Generation for Health Applications: A Supervised Deep Learning Approach. IEEE EMBC, 1164–1167. SECONDARY MENTION (via Stenger et al. 2024).
43. Osuala R., Skorupko G., Lazrak N., Garrucho L., García E., Joshi S., Jouide S., Rutherford M., Prior F., Kushibar K., Diaz O., Lekadir K. (2023). medigan: a Python library of pretrained generative models for medical image synthesis. Journal of Medical Imaging 10(6):061403. arXiv:2209.14472. FULL TEXT (parts).
44. Platzer M., Reutterer T. (2021). Holdout-Based Empirical Assessment of Mixed-Type Synthetic Data. Frontiers in Big Data 4:679939. doi:10.3389/fdata.2021.679939. FULL TEXT.
45. Raab G. M., Nowok B., Dibben C. (2021). Assessing, Visualizing and Improving the Utility of Synthetic Data. arXiv:2109.12717. FULL TEXT (parts).
46. Ramesh H. N., Snoeck A., Hong C.-F., Sun S. (2026). Conditional Diffusion Models for Energy-Efficient Driving. arXiv:2608.28142 (preprint). FULL TEXT (parts).
47. Ronkin M., Bykhovsky D. (2023). Passive Fingerprinting of Same-Model Electrical Devices by Current Consumption. Sensors 23(1):533. doi:10.3390/s23010533. SECONDARY MENTION (search summary and metadata).
48. Saeb S., Lonini L., Jayaraman A., Mohr D. C., Kording K. P. (2017). The need to approximate the use-case in clinical machine learning. GigaScience 6. doi:10.1093/gigascience/gix019. ABSTRACT ONLY. Quote available: "record-wise CV often massively overestimates the prediction accuracy of the algorithms".
49. Salinas D., Flunkert V., Gasthaus J. (2017). DeepAR: Probabilistic Forecasting with Autoregressive Recurrent Networks. arXiv:1704.04110. ABSTRACT ONLY.
50. Shrivastava S. (2026). Below what training size do deep tabular generators stop beating trivial baselines? A preregistered benchmark. arXiv:2610.03500 (preprint). FULL TEXT (abstract, methods, first table).
51. Sidorenko A., Platzer M., Scriminaci M., Tiwald P. (2025). Benchmarking Synthetic Tabular Data: A Multi-Dimensional Evaluation Framework. arXiv:2504.01908. FULL TEXT.
52. Silveira I., Silva L., Furk D., Marqués B. M., Ao N., Hoogteijling S., et al. (2026). Interpretable metrics for evaluating fidelity, diversity, and privacy in synthetic EEG data. Discover Neuroscience. doi:10.1186/s13064-026-00323-z. Published version ABSTRACT ONLY; preprint (Research Square rs-9010375) FULL TEXT (parts).
53. Snoke J., Raab G. M., Nowok B., Dibben C., Slavkovic A. (2018). General and Specific Utility Measures for Synthetic Data. JRSS-A 181:663–688. doi:10.1111/rssa.12358. ABSTRACT ONLY (search summary plus Raab et al.).
54. Stein G., Cresswell J. C., Hosseinzadeh R., et al. (2023). Exposing flaws of generative model evaluation metrics and their unfair treatment of diffusion models. NeurIPS. arXiv:2306.04675. ABSTRACT ONLY.
55. Stenger M., Leppich R., Foster I., Kounev S., Bauer A. (2024). Evaluation is key: a survey on evaluation measures for synthetic time series. Journal of Big Data 11:66. doi:10.1186/s40537-024-00924-7. FULL TEXT (university repository copy). (Author order from the contribution statement; re-check.)
56. Stenger M., Bauer A., Prantl T., Leppich R., Hudson N., Chard K., Foster I., Kounev S. (2024). Thinking in Categories: A Survey on Assessing the Quality for Time Series Synthesis. ACM JDIQ 16:1–32. doi:10.1145/3666006. ABSTRACT ONLY (metadata and search snippet).
57. Stenger M., Leppich R., Bauer A., Kounev S. (2025). STEB: In Search of the Best Evaluation Approach for Synthetic Time Series. arXiv:2505.21160 (venue not established). FULL TEXT.
58. Tashiro Y., Song J., Song Y., Ermon S. (2021). CSDI: Conditional Score-based Diffusion Models for Probabilistic Time Series Imputation. NeurIPS. arXiv:2107.03502. FULL TEXT (parts).
59. Theis L., van den Oord A., Bethge M. (2016). A note on the evaluation of generative models. arXiv:1511.01844. ABSTRACT ONLY.
60. Tian M., Chen B., Guo A., Jiang S., Zhang A. R. (2023). Reliable Generation of Privacy-preserving Synthetic Electronic Health Record Time Series via Diffusion Models. arXiv:2310.15290. FULL TEXT (tables).
61. Tushar F. I., Samei E., Rudin C., Lo J. Y. (2025). NodMAISI: Nodule-Oriented Medical AI for Synthetic Imaging. arXiv:2512.18038 (preprint). FULL TEXT (results passage).
62. van Miltenburg E., van der Lee C., Krahmer E. (2021). Preregistering NLP Research. arXiv:2103.06944. ABSTRACT ONLY.
63. Wang C., Wang X., Li P., Wang Y. (2026). GenTS: A Comprehensive Benchmark Library for Generative Time Series Models. arXiv:2605.17804. FULL TEXT (skimmed).
64. Xu Q., Huang G., Yuan Y., Guo C., Sun Y., Wu F., Weinberger K. (2018). An empirical study on evaluation metrics of generative adversarial networks. arXiv:1806.07755. FULL TEXT (parts).
65. Yan C., Yan Y., Wan Z., Zhang Z., Omberg L., Guinney J., Mooney S. D., Malin B. A. (2022). A Multifaceted benchmarking of synthetic electronic health record generation models. Nature Communications 13. doi:10.1038/s41467-022-35295-1. FULL TEXT (parts): uses a marginal-sampling baseline that beat the GANs in practical use cases; no real-vs-real reference found in the passages read.
66. Yoon J., Jarrett D., van der Schaar M. (2019). Time-series Generative Adversarial Networks. NeurIPS. https://papers.nips.cc/paper_files/paper/2019/file/c9efe5f26cd17ba6216bbe2a7d26d490-Paper.pdf. FULL TEXT (evaluation section).
67. Zech J. R., Badgeley M. A., Liu M., Costa A. B., Titano J. J., Oermann E. K. (2018). Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs. PLOS Medicine. doi:10.1371/journal.pmed.1002683. ABSTRACT ONLY (not used in the argument above; hospital-system confounding).
68. Zein E.-H., Urvoy T. (2022). Tabular Data Generation: Can We Fool XGBoost? NeurIPS Table Representation Learning workshop. https://table-representation-learning.github.io/assets/papers/tabular_data_generation_can_we.pdf. FULL TEXT (parts).
69. Zhang J., Beresford A. R., Sheret I. (2019). SensorID: Sensor Calibration Fingerprinting for Smartphones. IEEE S&P, 638–655. doi:10.1109/SP.2019.00072. FULL TEXT (abstract and introduction).
70. Other generator papers checked at abstract level only: Yuan & Qiao (2024) Diffusion-TS, arXiv:2403.01742; Naiman et al. (2024) ImagenTime, arXiv:2410.19538; Zhou et al. (2022) LS4, arXiv:2212.12749; Desai et al. (2021) TimeVAE, arXiv:2111.08095; Kollovieh et al. (2023) TSDiff, arXiv:2307.11494; Rasul et al. (2021) TimeGrad, arXiv:2101.12072; Suh et al. (2024) TimeAutoDiff, arXiv:2406.16028.
71. Venue rules: NeurIPS 2026 Evaluations & Datasets call, https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets; TMLR acceptance criteria, https://jmlr.org/tmlr/acceptance-criteria.html. Both read only through an automated page summary; wording above is paraphrase.

---

## 9. Could not access / not verified

- **OpenReview referee reports** (TSGM forum ktYaxX12RN; Bischoff et al. forum isEFziui9p; possible STEB submission). The site demands a browser challenge; nothing was read. The "what reviewers ask" list in section 6 is inference, not evidence from reviews.
- **Semantic Scholar API**: HTTP 429 on all five queries; no results obtained from it.
- **Springer-hosted full texts**: the published versions of Stenger et al. 2024 (read instead from the Würzburg repository PDF) and Silveira et al. 2026 (read instead from the Research Square preprint, which may differ from the published text).
- **El Emam et al. 2022** full text (page did not render); abstract only.
- **Bounliphone et al. 2016**: not opened; described from a search summary and from its use in Esteban et al.
- **Snoke et al. 2018**: not opened; the pMSE-ratio description comes from Raab et al. 2021 and a search summary. The null-expectation formula was not verified.
- **Norgaard et al. 2018** (RTS/RTR): not opened; whether the real-to-real pairs cross subjects is unknown.
- **Ronkin & Bykhovsky 2023**: the "about 94 %" figure is from a search summary.
- **Giri et al. 2020**: machine-ID classification accuracy not extracted; only the task definition was verified.
- **Torralba & Efros 2011**, **Kindji et al. 2024** (tabular benchmark with tuning; C2ST values), **Huch et al. 2023** (LiDAR sim-to-real vs real-to-real), **MedForj** (real–real FID about 9.9), **Gonen et al. 2025** (arXiv:2505.20446; a search summary attributed to it the remark that a model can pass the discriminative score yet fail TSTR, not confirmed), the **air-transport delay generation paper** (arXiv:2601.04279; copying remark), the **ACM JDIQ "Experience" paper on human-activity generators** (doi:10.1145/3688393), **Ibrahim et al. 2025** (arXiv:2510.19728; abstract read, the "real-to-real" term there refers to model evaluation gaps), **Diff-MTS** and the **industrial time-series AIGC survey** (C-MAPSS generation): all SECONDARY, not read.
- **The NASA-hosted fleet fuel-flow "virtual sensors" paper and the TU Delft tail-specific performance thesis** surfaced by one search: not read; relevant to C1 from the aviation side.
- **NeurIPS 2020 pre-registration workshop**: existence reported by a search summary only.
- **STEB numbers** (reliability indicators, embedder MAPE/PCC), **TimeGAN and Tian et al. table values**, **Lucic et al. FID values**, **SynSys Table 4 values**: read from text flattened out of HTML/PDF tables; re-check against the PDFs before quoting.
- **Compute requirements** for the baseline candidates: only Time Weaver's inference GPU was verified; the rest are unverified estimates.
- **Conditioning details for DeepAR/GluonTS and TimeAutoDiff**, and the claim that RCGAN's conditioning could be made time-varying: stated from general knowledge or abstracts, not re-verified in code.
- **Licences**: taken from the GitHub API on 2026-11-21. `dgedon/DeepSSM_SysID`, `YihaoAng/TSGBench`, `azencot-group/ImagenTime` and `UTAustin-SwarmLab/TimeWeaver-CPS` returned no licence; `jsyoon0823/TimeGAN` carries an Apache-2.0 header file that GitHub does not classify.
- **Coverage limits.** The search was English-only and web-index-bound. Absence claims ("no prior work found") rest on the effort listed at the top; they cover the machine-learning generative-evaluation literature and do not cover aerospace, PHM or V&V venues.
