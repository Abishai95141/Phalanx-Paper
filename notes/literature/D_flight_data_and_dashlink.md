# D. Flight-recorder data, synthetic flight data, and the NASA DASHlink "Sample Flight Data" set

Literature notes for the planned paper. Compiled 2026-11-21.

## 0. Read this first

**What this file is.** Evidence notes on six questions (dataset facts; who has used the dataset; how synthetic flight data is evaluated; identifiability of individual aircraft; other open real datasets; what is published about the aircraft and engine type), followed by three verdicts and a reference list.

**Verdicts in one line each** (details in section 7):
- (a) Real-versus-real between-aircraft reference used to judge synthetic flight or engine data: **NOT FOUND**. Random-split real-versus-real floors exist outside aviation; aviation has only partial precedents.
- (b) Near-perfect separability of real tails of one type reported before: **NOT FOUND** as an explicit result. The causes are **PARTLY** documented, and one paper on this dataset restricts itself to a single engine serial number because of production scatter.
- (c) Physics engine simulation compared with the engine channels of this dataset: **PARTLY DONE**. Engine models have been driven by this dataset's flight conditions, and one paper superimposes model-generated fault deltas on the real engine channels, but no source I could read reports a model-versus-measured comparison of N1, N2, EGT or fuel flow.

**Limits that affect confidence.**
- The general web-search budget for this session ran out part-way (it is shared with other review agents). After that, discovery used only scholarly and repository APIs: arXiv, Semantic Scholar (citations and bulk search), Crossref, CORE, Europe PMC, DataCite, Zenodo, NASA NTRS, the data.nasa.gov catalogue, university repositories, and one GitHub repository listing. OpenAlex was unavailable (shared daily budget used up). Most of these search titles and abstracts only, so papers that name the dataset only in the body text can be missed.
- The DASHlink host (c3.nasa.gov and c3.ndc.nasa.gov) timed out from this network on every attempt. The project page was therefore **not read directly**. Its wording is known only through search-engine summaries and through papers that paraphrase it. The per-tail catalogue entries on data.nasa.gov were read in full through the catalogue API.
- No data archive was downloaded and no office document was opened. Archive sizes could not be obtained, because the catalogue records no size and the file host was unreachable.
- Two sub-reviews were commissioned for questions 3, 4 and 5. Their entries are marked "(sub-review)". I spot-checked the load-bearing claims against the downloaded text (Krauth 2023, DiTSG 2026, Ramesh 2026, Özaytaç 2026, Gorinevsky 2012, N-CMAPSS); all held.

**Reading-depth labels.** FULL TEXT = full paper obtained and the relevant sections read (the rest keyword-scanned). ABSTRACT ONLY = abstract or landing page. SECONDARY MENTION = known from a citing paper, a search summary, or memory.

---

## 1. Dataset facts from primary pages

### 1.1 What was reachable

| Source | Status |
|---|---|
| data.nasa.gov catalogue API, 35 entries "Flight Data For Tail NNN" | Read in full (metadata and resource lists) |
| catalog.data.gov entry for Tail 687 | Read; same content as data.nasa.gov |
| data.nasa.gov entry "FAQ" (DASHLINK_901) | Read (metadata only; the two documents are .doc and were not opened) |
| DASHlink project page c3.nasa.gov/dashlink/projects/85/ | **Not reachable** (timeout). Known via search summaries and citing papers only |
| DASHlink per-tail landing pages c3.nasa.gov/dashlink/resources/630/ … 664/ | Not reachable |

### 1.2 Tail list (primary: data.nasa.gov catalogue)

35 catalogue entries. Tail numbers run 652 to 687 with **679 absent**. Each entry lists 7 to 11 zip archives named `Tail_NNN_k.zip`, 310 archives in total. The catalogue gives no file size, no flight count and no date range for any tail.

| Tail | Zip parts | DASHlink id | Tail | Zip parts | DASHlink id |
|---|---|---|---|---|---|
| 652 | 8 | 630 | 670 | 10 | 648 |
| 653 | 8 | 631 | 671 | 10 | 649 |
| 654 | 8 | 632 | 672 | 9 | 650 |
| 655 | 8 | 633 | 673 | 9 | 651 |
| 656 | 8 | 634 | 674 | 11 | 652 |
| 657 | 7 | 635 | 675 | 10 | 653 |
| 658 | 8 | 636 | 676 | 11 | 654 |
| 659 | 8 | 637 | 677 | 8 | 655 |
| 660 | 8 | 638 | 678 | 8 | 656 |
| 661 | 8 | 639 | 680 | 8 | 657 |
| 662 | 8 | 640 | 681 | 9 | 658 |
| 663 | 8 | 641 | 682 | 9 | 659 |
| 664 | 9 | 642 | 683 | 10 | 660 |
| 665 | 8 | 643 | 684 | 10 | 661 |
| 666 | 11 | 644 | 685 | 9 | 662 |
| 667 | 10 | 645 | 686 | 9 | 663 |
| 668 | 9 | 646 | 687 | 9 | 664 |
| 669 | 9 | 647 | | | |

Archive URL pattern: `https://c3.nasa.gov/dashlink/static/media/dataset/Tail_NNN_k.zip`. Landing page pattern: `https://c3.nasa.gov/dashlink/resources/<id>/`.

**Conflict to report, not resolved.** Primary catalogue: 35 tails. Weiss et al. 2022 and Bays 2025 also say 35 aircraft. Song et al. 2026 (PNAS Nexus) say the set represents 36 aircraft, and a GitHub README seen only as a search summary says IDs 652 to 687 are 36 aircraft. The likely cause is counting the range 652–687 without noticing that 679 has no entry, but no source states this.

### 1.3 Flight counts, sizes, dates: what any source states

| Item | Value | Source | Depth |
|---|---|---|---|
| Total size | about 228 GB (compressed or not is not stated) | Song et al. 2026, data availability statement | FULL TEXT |
| Tail 675 | 4,722 flight records used | Öztürk & Erol 2026 | ABSTRACT ONLY |
| Tail 687 | 352 flights in three length classes (18 of 1–3 h, 149 of 3–5 h, 185 over 5 h) | Arias Chao et al. 2021, Table 1 | FULL TEXT |
| Derived approach set | 99,837 approach windows, 160 s × 20 variables, four classes | Asghar et al. 2026, describing the curated 4-class set (sub-review) | FULL TEXT |
| Derived cruise set | 1.78 GB zip of cruise segments from 35 aircraft | Bays 2025, Zenodo record | Record read |
| Period | three years of operation | project page via citing papers; Weiss 2022b; Bays 2025 | see 1.5 |
| Catalogue dates | issued 2012-12-03 (Tail 652) and 2012-12-04 (others); modified 2020-01-29; harvested to data.nasa.gov 2025-03-31/04-01 | catalogue | primary |

The Tail 687 figures from Arias Chao et al. do not fit easily with the others: flights longer than three hours dominate, which is unusual for a regional jet, and the total (352) is far below the 4,722 records reported for Tail 675. The paper calls them the "number of different flights" per class and does not explain the selection. Treat 352 as "flights selected by that paper", not as the tail's flight count. No source gives per-tail flight counts for the other 33 tails, and none gives calendar dates.

### 1.4 Sampling rate, parameters, data quality

- **Primary statement (catalogue, identical for all 35 entries):** the archives hold "individual flight recorded data in Matlab file format", with 186 parameters, each a structure containing sensor recordings, sampling rate, units, parameter description and parameter ID. So the sampling rate is per parameter and is stored in the files. The catalogue lists no parameter names and no rates.
- **Parameter list:** not published on any page I could reach. It exists only inside the files. Secondary descriptions: more than 180 parameters, mostly aircraft dynamics; the only gas-path measurements are the cockpit-displayed N1, N2, EGT and fuel flow (Weiss et al. 2022b, FULL TEXT).
- **Sampling-rate statements in the literature conflict:**
  - Weiss et al. 2022a and 2022b: parameters are acquired at different rates; they interpolate everything to 1 Hz.
  - Lee et al. 2020 (ASU): the abstract speaks of sampling-rate and noise issues that prevent direct use, handled by decimation and Savitzky–Golay filtering (ABSTRACT ONLY).
  - Memarzadeh et al. (NTRS 20205009941): "primarily" 1 Hz recordings.
  - Bleu-Laine et al. 2021: say the data is recorded at 1 Hz and that "no missing data was observed". This is at odds with the multi-rate statements above and should not be cited as a dataset fact.
- **Documentation of processing or quality on primary pages:** none found. The catalogue entries have no processing notes. Whatever the two FAQ documents say is unread.
- **De-identification:** the project page is reported to say the data is de-identified, comes from one regional-jet type in commercial service over three years, cannot be traced to an airline or manufacturer, and is not part of any airline FOQA programme (search summary of the page; paraphrased the same way by Bleu-Laine et al. 2021, FULL TEXT).

### 1.5 Licence and usage wording

- data.nasa.gov, every tail entry: `license_id: notspecified`, displayed as "License not specified"; `accessLevel: public`; publisher "Dashlink"; maintainer Bryan Matthews (NASA Ames).
- catalog.data.gov (Tail 687): no licence stated; access level public.
- FAQ entry (DASHLINK_901): licence not specified.
- No usage terms, citation request or disclaimer appears in any catalogue record. Whether the project page or the FAQ documents carry such wording is **not verified**.
- Derived sets carry their own terms: Bays' cruise-segment set is ODC-ODbL 1.0; that licence is the derivative author's choice and says nothing about the source data.

### 1.6 Documents recorded but not opened (owner to decide)

- `https://c3.nasa.gov/dashlink/static/media/other/Sample_Flight_Data_FAQ.doc` (FAQ dated 2014-02-11)
- `https://c3.nasa.gov/dashlink/static/media/other/Sample_Flight_Data_FAQ_2.doc` (FAQ dated 2014-03-03)
- Catalogue page for both: `https://data.nasa.gov/dataset/faq`

### 1.7 Known public derivatives of the dataset

| Derivative | What it takes from the dataset |
|---|---|
| N-CMAPSS (Arias Chao et al. 2021) | Flight conditions (altitude, Mach, throttle-resolver angle, fan-inlet temperature) from "Flight Data For Tail 687" |
| PHM Society 2021 data challenge | A subset of N-CMAPSS (sub-review) |
| PHM North America 2025 challenge page | Shows a profile labelled Tail_687_1 (sub-review; unconfirmed whether the data are simulated) |
| "Curated 4 Class Anomaly Detection Data Set", DASHlink resource 1018 (Matthews) | Approach windows with four labels; not in the data.nasa.gov catalogue; page not reachable |
| SCOOP cruise segments (Bays 2025, Zenodo 10.5281/zenodo.15626545) | Stable-cruise segments from all 35 aircraft, with derived aerodynamic and propulsion parameters |

Anyone treating Tail 687 as unseen data should know that its flight conditions are already public inside N-CMAPSS.

---

## 2. Published work that uses this dataset

Columns: purpose; tails and flights; compared tails with each other; noted artefacts; compared a simulation with the data.

### 2.1 Use confirmed from full text or abstract

| # | Work | Purpose | Tails / flights | Tail comparison | Artefacts noted | Simulation vs data | Depth |
|---|---|---|---|---|---|---|---|
| 1 | Arias Chao, Kulkarni, Goebel, Fink 2021, N-CMAPSS, Data 6(1):5 | Flight conditions as input to the C-MAPSS engine model for run-to-failure simulation | Tail 687; 352 flights in three length classes | No | Notes the flight conditions already contain sensor noise; says no real data was available to characterise engine-sensor noise, so Gaussian noise was added | No. Simulated engine outputs are checked against the model envelope and expert expectation, not against the recorded engine channels | FULL TEXT |
| 2 | Weiss, Staudacher, Becchio, Keller (+Mathes) 2022a, Machines 10(2):140 | Input time series for a transient NPSS two-spool turbofan model (140 kN class) to synthesise fault-detection test data | 100 flights with at least one hour of cruise; tails not stated | No | Multi-rate acquisition, interpolated to 1 Hz; engine start and shut-down cut because the model is not calibrated there; many short flights | No. Mach, total pressure, total temperature and N1 drive the model; outputs are not compared with recorded N2, EGT or fuel flow | FULL TEXT |
| 3 | Weiss, Staudacher, Mathes, Becchio, Keller 2022b, Machines 10(10):846 | Neural-network engine baseline with uncertainty quantification for fault detection, trained on the real engine channels | 300 consecutive flights of **one engine serial number** | **Deliberately avoided**: only one engine is used because measurements vary with production scatter and degradation. Parallel-mounted engines are compared to confirm nominal behaviour | Multi-rate acquisition, interpolated to 1 Hz; only N1, N2, EGT, fuel flow available as gas-path data | Partly. Fault deltas generated with a calibrated engine model of a regional jet are superimposed on the real measurements. No model-versus-measurement comparison is shown; the model's calibration source is not described | FULL TEXT |
| 4 | Scarso, Staudacher, Keller, Mathes 2022, ASME GT2022-80923 | Mission-severity classification from 1 Hz engine data | "A sample of flight missions"; compares the highest- and lowest-time engine on one aircraft | Within one aircraft only (engine against engine) | Not known | Partly. Unmeasured quantities are "synthesized through an engine model" driven by the data. Whether model outputs were checked against the recorded channels is not known | ABSTRACT ONLY |
| 5 | Scarso, Staudacher, Mathes, Schwarz 2024, Front. Mech. Eng. | Flight missions (Mach, ambient pressure and temperature, altitude) as boundary conditions for a CFM56-like digital-twin erosion model | Not stated | No | None | No | FULL TEXT |
| 6 | Bleu-Laine, Puranik, Mavris, Matthews 2021, AIAA SciTech / arXiv:2103.06244 | Precursor mining for high-speed and path-high approach events with multiple-instance learning | Not stated; 58 continuous variables; flights resampled to 81 points over the last 20 NM | No | Claims 1 Hz and no missing data; removes highly correlated variables | No | FULL TEXT |
| 7 | Memarzadeh, Matthews, Templin (NTRS 20205009941; journal version Aerospace 9(8):437, 2022) | Semi-supervised multi-class anomaly detection on approach; source of the curated 4-class set | Not stated | No | "Primarily 1 Hz" | No | FULL TEXT (NTRS version) |
| 8 | Kong, Zhang, Mahadevan 2022, IEEE T-ITS | Bayesian neural network predicting touchdown vertical speed | Not known; airports recovered by clustering because the data is de-identified | Not known | Touchdown point not directly identifiable; zero-phase filtering used to smooth the data | No | ABSTRACT ONLY |
| 9 | Lee, Puranik, Mavris 2021, J. Comput. Inf. Sci. Eng. | CNN-LSTM prediction of ground speed on approach | Not known | Not known | Not known | No | ABSTRACT ONLY (abstract says publicly available NASA FOQA-type data) |
| 10 | Song, Hou, Wang, Yue 2026, PNAS Nexus | Mechanism-aided transformer for flight-state forecasting | 100 randomly selected flight records; says 36 aircraft, about 228 GB | No | Not discussed in the passages read | No | FULL TEXT (data sections) |
| 11 | Öztürk & Erol 2026, RAST conference | K-means, DBSCAN and LSTM-VAE for ILS final-approach anomalies | **Tail 675 only**, 4,722 flights, 20 parameters | No | Not known | No | ABSTRACT ONLY |
| 12 | Bays & Grenn 2025–2026 (SCOOP framework, AIAA 2026-4238; Zenodo cruise set; "Hierarchical Bayesian Aircraft Performance Monitoring", JAIS 2026) | Stable-cruise extraction and fleet-level plus aircraft-specific performance inference | All 35 aircraft | **Probably yes, at the level of per-aircraft drag and fuel-flow deviations**; the abstract speaks of aircraft-specific inference validated with operational flight data but does not name the data or give per-tail numbers | Not known | Partly. Verified on synthetic data from their own physics-based model (SOAP), then validated on operational data. A direct synthetic-versus-real comparison is not described in the abstracts | ABSTRACT ONLY; full texts blocked |
| 13 | Asghar, Mufti, Zaheer, Ahmed 2026, arXiv:2611.08386 | Imbalanced landing-phase event prediction on the curated 4-class set | 99,837 windows; random splits; pooled and airport-specific models | No | None reported | No | FULL TEXT (sub-review) |
| 14 | Akbari Asanjan, Memarzadeh, Matthews, Oza 2026, arXiv:2601.01016 | Random-Fourier-feature VAE for anomaly detection | Curated set | No | None reported | No | FULL TEXT (sub-review) |
| 15 | Dudukcu, Taşkıran, Kahraman 2025, "AnoSense" | Embedded autoencoder anomaly detection on the DASHlink anomaly set, 20 parameters | Curated set | Not known | Not known | No | ABSTRACT ONLY |
| 16 | Lee & Choi 2026, J. Korean Soc. Aviation and Aeronautics | Autoencoder reconstruction-error signatures of hard landings | Final-approach segments, 20 features (curated set) | Not known | Not known | No | ABSTRACT ONLY |
| 17 | Milton & Zhou 2026, PHM Society conference | Model comparison for multi-class anomaly screening | Curated set | Not known | Not known | No | Title only |
| 18 | Lu et al. 2026, Scientific Data | Mentions the dataset in a comparison table as a single-regional-jet set; does not use it | n/a | n/a | n/a | n/a | FULL TEXT (relevant passages) |

### 2.2 Attributed to the dataset by the earlier review or by citing papers, not confirmed here

| Work | What is known | Depth |
|---|---|---|
| Baumann, Gnisia, Feifel, Klingauf 2018, "Identifikation und Behandlung von Ausreißern in Flugbetriebsdaten für Machine Learning Modelle", Deutscher Luft- und Raumfahrtkongress 2018 | Title, authors and venue confirmed from the reference list of Baumann et al. 2021. Paper not located online (no DOI in Crossref or DataCite; the Darmstadt bibliography sits behind a bot check). Its subject is the identification and treatment of outliers in flight-operations data, so it is the most likely place for artefact documentation | SECONDARY MENTION |
| Baumann & Klingauf 2019/2020, CEAS Aeronaut. J., DOI 10.1007/s13272-019-00422-0 | Fuel-flow models from full-flight data with machine learning. Paywalled; the earlier review confirmed use of the dataset | ABSTRACT ONLY (one-line summary) |
| Baumann 2019, IEEE Aerospace Conf., DOI 10.1109/AERO.2019.8742011 | Fuel-economy assessment with bagged trees; indexed under "DASHlink" by two search services | ABSTRACT ONLY |
| Lee, Li, Rai, Chattopadhyay 2020, Adv. Eng. Informatics 44:101071 | SVR-based real-time anomaly detection on flight-recorder data; the abstract mentions sampling-rate and noise issues handled by decimation and Savitzky–Golay filtering. The abstract does not name the dataset | ABSTRACT ONLY |
| Li, Lee, Rai, Chattopadhyay 2020, Transp. Res. C | Logarithmic multivariate Gaussian model per flight phase; mechanical and operational anomalies in "a historical flight dataset". Dataset not named in the abstract | ABSTRACT ONLY |
| Sheridan et al. 2020 (DBSCAN, AIAA 2020-1851); Mangortey et al. 2020 (AIAA 2020-1850); Ackley, Puranik, Mavris 2020 (AIAA 2020-2880) | Same laboratory as Bleu-Laine et al., who cite them as closely related work; Weiss et al. 2022b cite Sheridan et al. for the 1 Hz convention. Use of this dataset not confirmed | SECONDARY MENTION |
| Wang 2026 (SAE 2026-99-0606); Alipour & Malaek 2026 (Future Transportation); Saxena et al. 2025 (ICASSP, compression) | Returned by searches on "DASHlink" or "NASA flight data"; use not confirmed from abstracts | ABSTRACT ONLY |

### 2.3 Checked and found NOT to use this dataset

- Lee, Madar, Sairam, Puranik, Payan, Kirby, Pinon, Mavris 2020, Aerospace 7(6):73: proprietary twin-aisle FOQA data (FULL TEXT).
- Memarzadeh, Matthews, Avrekh 2020, Aerospace 7(8):115: Yahoo benchmark and proprietary FOQA data (FULL TEXT).
- Baumann, Neidhardt, Klingauf 2021, CEAS Aeronaut. J.: simulated A320 data (FULL TEXT).
- Gorinevsky, Matthews, Martin 2012: proprietary A319/A320 FOQA from 188 tails (sub-review, FULL TEXT).
- Reddy et al. 2016: DASHlink actuator data, a different set (sub-review).

### 2.4 Patterns across the users

- **Nobody compares tails with each other.** The only two works that touch the question avoid it: Weiss et al. 2022b restrict themselves to one engine serial number because of production scatter and degradation, and Öztürk & Erol 2026 and N-CMAPSS each use a single tail. Bays & Grenn infer aircraft-specific performance deviations, but their per-tail results could not be read.
- **Artefacts are barely documented.** Multi-rate sampling is the only artefact stated clearly (Weiss). Quantisation, repeated samples and timing are not mentioned in anything I could read. One paper asserts the data is uniformly 1 Hz with nothing missing. The 2018 DGLR outlier paper is the one unread source likely to say more.
- **Most use is safety-event or anomaly detection on the approach phase**, much of it on the curated 4-class derivative. Engine-channel use is confined to the Stuttgart group (items 2–5) and to the fuel-flow and performance work (Baumann; Bays & Grenn).

---

## 3. Synthetic flight data: how realism is evaluated

All entries in 3.1–3.5 are from the sub-review unless marked. "RvR-1" means a random-split or held-out real-versus-real floor. "RvR-2" means a between-unit real-versus-real reference (different aircraft, engine, airport).

### 3.1 Trajectories from ADS-B or radar

| Work | Data and method | Realism evaluation | Acceptance criterion | Real-vs-real reference | Depth |
|---|---|---|---|---|---|
| Olive, Sun, Murça, Krauth 2021, ATM Seminar | Zurich arrivals; GMM and a parametric model | Proposes expert Turing test, nearest-neighbour similarity, statistical distances, and flyability by replay in BlueSky | None numeric; application-dependent | Real trajectories are replayed through the same flyability metric as a reference. No real-vs-real distance | FULL TEXT |
| Krauth, Morio, Olive, Figuet, Monstein 2021, OpenSky Symposium | 646 Zurich go-arounds; Gaussian, GMM, vine copulas | Curvature exceedances, Mahalanobis distance, energy distance | Lowest among methods | None | FULL TEXT |
| Krauth, Lafage, Morio, Olive, Waltert 2023, Machine Learning with Applications | Zurich landings; TCVAE with VampPrior | Energy distance (3,000 vs 3,000, 100 trials); flyability by BlueSky replay | Ranking for energy distance; closeness to the real score for flyability | Partial: "a reference metric is also calculated on observed samples" for the replay metric only. No RvR-2 | FULL TEXT (checked) |
| Barratt, Kochenderfer, Boyd 2018 | Radar tracks at JFK; clustering plus Gaussian mixture | Held-out loss, histograms against held-out real tracks, KL divergence, pilot Turing test | Pilots near chance (54 %) | Held-out real data is the target; no floor reported | FULL TEXT |
| Jarry, Couellan, Delahaye 2019 | Orly approaches; GAN | Visual | None | None | FULL TEXT |
| Jung, Hardy, Kochenderfer 2023 | Radar tracks at three New York airports | Jensen–Shannon divergence; loss-of-separation counts | Model against model | None | FULL TEXT |
| Wijnands, Sharpanskykh, Aly 2024, SESAR Innovation Days | Zurich landings; TimeGAN | PCA/t-SNE, post-hoc discriminator, TSTR against TRTR, energy distance | Qualitative | TRTR for utility only | FULL TEXT |
| Murad & Ruocco 2025 | En-route trajectories; TimeVQVAE | FID, Inception Score, statistics differences, BlueSky flyability | Beats baseline | None | FULL TEXT |
| Yoon & Lee 2025 | Incheon arrivals; latent-space augmentation | Discriminative score, controller Turing test, predictive score, KL | Score near zero; best among baselines | None | FULL TEXT |
| Larsen et al. 2025 | Zurich-to-Dublin transfer; diffusion and flow matching | Energy distance, MMD, DTW, t-tests against a model baseline | Match the from-scratch model | None, although two airports are present | FULL TEXT |
| Matsuda, Takeishi, Yairi 2026, Trans. JSASS | Japanese airspace; flow matching | Qualitative overlays and envelope checks | By inspection | None | FULL TEXT |
| Yoon et al. 2026 (DiTSG) | Multi-aircraft scenes at Incheon; diffusion transformer | Occupancy JSD, novelty ratio, diversity, separation violations | Novelty ratio near one | RvR-1 for the novelty metric only: generated-to-train distance divided by held-out-real-to-train distance | FULL TEXT (checked) |
| Underhill & Weinert 2021 | Encounter models trained on different real aircraft populations | Overlap of sampled trajectories between models, with heuristic thresholds | 85 % overlap = significant | Compares real populations with each other, to decide surrogacy, not to judge synthetic realism | FULL TEXT |

### 3.2 Flight-recorder, QAR or flight-dynamics time series

| Work | Data and method | Realism evaluation | Acceptance criterion | Real-vs-real reference | Depth |
|---|---|---|---|---|---|
| Campbell, Ilangovan, Gregory, Mikaelian (NASA, NTRS 20210025103) | 44 real flights of a subscale transport, plus simulated flights; GANs with and without physics constraints | Kinematic-consistency residuals; visual overlays | Illustrative threshold of about 1 deg or 1 deg/s | **Proposed, not done**: set the threshold from the residual the real data itself shows. One airframe | FULL TEXT |
| Aly & Sharpanskykh 2025, ICNS | Tabular per-flight records; Gaussian copula and TVAE | Statistical similarity, discriminative score, PCA, TSTR | Comparative | TRTR for utility | FULL TEXT |
| Esteve & Zanin 2026 | Airport delay series; TimeGAN, TimeVAE | Discriminative score, copy check, downstream task | Near chance | None; uses a shuffled-real control | FULL TEXT |
| Patent EP 4365790 A1 / US 12492010 | GAN on about 10,000 QAR series from several 737-800 tails | Discriminator no longer separates real from synthetic | Indistinguishability | None reported | SECONDARY MENTION |
| Bays & Grenn 2026, SOAP (IEEE Aerospace Conf.) and Zenodo 10.5281/zenodo.17211416 | Physics-based synthetic cruise data for a fleet of 35 737-800-like aircraft over 180 days, with stochastic per-aircraft drag and per-engine fuel-flow variation as embedded ground truth | Not readable. The companion paper uses it to verify an inference method before applying that method to operational data | Not known | Not known | ABSTRACT ONLY (mine) |

No peer-reviewed paper was found that generates full multivariate recorder data with a generative model and evaluates it quantitatively against real recorder data.

### 3.3 Engine sensor data

In almost all of this work the "real" data is itself simulated (C-MAPSS or N-CMAPSS).

| Work | Data and method | Realism evaluation | Acceptance criterion | Real-vs-real reference | Depth |
|---|---|---|---|---|---|
| Arias Chao et al. 2021, N-CMAPSS | C-MAPSS driven by real flight conditions | Envelope check, independent review of degradation shapes, plausibility bounds | Expert judgment and bounds | None; not compared with real engine measurements | FULL TEXT (checked) |
| Xiong, Fink, Zhou, Ma 2023 | N-CMAPSS; physics-informed TimeGAN | Envelope plots, visual comparison with one unit, downstream RUL | Plausibility plus RUL gain | None | FULL TEXT |
| Ren, Wang, Laili 2024, Diff-MTS | C-MAPSS; conditional diffusion | Discriminative and predictive scores, t-SNE | Beats other generators | None | FULL TEXT |
| Wang et al. 2026, PhysDGM | Turbofan and other series; physics-guided diffusion | Discriminative and predictive scores, physical-consistency measures | Beats baselines | None | FULL TEXT (scanned) |
| Joubaud et al. 2024, PHM Society | C-MAPSS domains; CycleGAN | Wasserstein distance of augmented-to-target against source-to-target | Augmented shift clearly smaller than domain shift | A between-domain yardstick, but the domains are simulated regimes, not engines | FULL TEXT |
| Mora-de-León et al. 2025, Machines | C-MAPSS; text-conditioned latent diffusion | Visual; downstream RUL | Comparable RUL | Train-on-original for utility | FULL TEXT (scanned) |
| Wang et al. 2024, DiffRUL (RESS); Zhang et al. 2021 (IEEE TII) | C-MAPSS augmentation | Not read | – | – | SECONDARY MENTION |

### 3.4 Physics simulators as data sources

| Work | What was validated | Criterion | Real-vs-real | Depth |
|---|---|---|---|---|
| Do, Lin, Lai 2023, Drones | X-Plane quadrotor model against real frequency sweeps | Frequency-domain cost below fixed guideline values | None; thresholds come from pilot-perceptibility guidelines | FULL TEXT |
| Wang et al. 2023, RflyMAD | Sim, hardware-in-loop and real multicopter fault data | Sim-to-real diagnosis accuracy | Real-only training row as utility reference | FULL TEXT (scanned) |
| Tong et al. 2023 | Simulated propeller-fault flights against indoor real flights | Sim-to-real classifier accuracy | None | FULL TEXT (scanned) |
| Zinnecker, Chapman, Lavelle 2014, T-MATS | Engine model against C-MAPSS | Station values within fixed percentages | Model against model | FULL TEXT (scanned) |
| Flight-simulator qualification rules (14 CFR Part 60, CS-FSTD, ICAO Doc 9625) | Simulator time histories against flight-test data | Fixed per-parameter tolerances | Not verified | SECONDARY MENTION |

### 3.5 Standards and general benchmarks

| Source | What it sets as the criterion | Real-vs-real | Depth |
|---|---|---|---|
| EASA Concept Paper for Level 1 and 2 machine learning, Issue 02 (2024) | Synthetic data may complement real data; representativeness by goodness-of-fit tests or a distribution discriminator; no numeric threshold; applicant defines requirements | Only implicit (train-versus-test similarity) | FULL TEXT of relevant sections |
| NASA-STD-7009B (2024) | Programme-defined acceptance criteria; validation requires comparison with a referent considering means and spread, with overlap of uncertainty intervals; referent uncertainty must be characterised | No explicit procedure; closest standards-level support for a noise-floor bar | FULL TEXT of relevant sections |
| EUROCAE ED-324 / SAE ARP6983 | Not accessed | – | Not read |
| Yoon, Jarrett, van der Schaar 2019, TimeGAN | Discriminative score (ideal zero) and predictive score | TRTR row for the predictive score only | FULL TEXT |
| Esteban, Hyland, Rätsch 2017 | TSTR and TRTS | Train-on-real row; held-out real data used for memorisation tests | FULL TEXT |
| Lopez-Paz & Oquab 2017 | Classifier two-sample test | Null is theoretical chance, not an empirical real-vs-real run | FULL TEXT |
| Ang et al. 2023, TSGBench; Stenger et al. 2025, STEB | Rankings over many measures | RvR-1 appears inside individual measures only | FULL TEXT (scanned) |

### 3.6 Closest analogues outside aviation

| Work | What it does | Depth |
|---|---|---|
| Platzer & Reutterer 2021, Frontiers in Big Data | Tabular data: synthetic-to-train fidelity compared with holdout-to-train, the holdout value being the explicit target (RvR-1) | FULL TEXT |
| Ramesh et al. 2026, arXiv:2608.28142 | Vehicle battery-current telemetry from nine delivery vehicles: generated-versus-real Wasserstein distance 0.0029 judged against a real-versus-real value of 0.0085 between two subsets of measured data (RvR-1; not between vehicles) | FULL TEXT (checked) |
| Özaytaç & Karadağ Ataş 2026, arXiv:2609.33761 | Weather sequences: KS distance reported as a multiple of a per-location real-versus-real floor between training and held-out blocks, with pre-specified decision rules (RvR-1 with a temporal split) | FULL TEXT (checked) |
| Watt-Meyer et al. 2023, ACE | Climate emulator error compared with the spread between members of the physics model's own ensemble | FULL TEXT |
| Montali et al. 2023, Waymo Sim Agents | Logged real trajectories scored by the same realism metric as an upper bound | FULL TEXT (scanned) |
| Neuroscience noise ceilings; Birchfield et al. 2017 (synthetic power grids judged against ranges across real grids); Yale et al. 2020 | Possible between-unit precedents | From memory only; verify before citing |

### 3.7 How synthetic flight data is usually accepted

1. Better than competing generators on a chosen metric (most common).
2. A theoretical ideal: discriminator at chance, distance near zero.
3. Human Turing test near chance (pilots or controllers).
4. Downstream parity with a model trained on real data (TSTR against TRTR).
5. Fixed physics or tolerance thresholds, or envelope checks.
6. Visual inspection.

A real-versus-real distance as the bar is absent from the aviation work read. The same metric evaluated on real data appears three times (Olive 2021 and Krauth 2023 for replay flyability; DiTSG 2026 for novelty) and is proposed once (Campbell et al.).

---

## 4. Identifiability of individual aircraft or engines

All entries are from the sub-review unless marked "(mine)".

### 4.1 Per-tail effects in recorded data

| Work | Data | What it shows | Depth |
|---|---|---|---|
| Gorinevsky, Matthews, Martin 2012, CIDU | Proprietary FOQA, 188 A319/A320 tails, about 0.5 million flights | Three-level regression with a tail-to-tail model. Finds persistent per-tail offsets: a 1.5° right-elevator bias lasting about 400 flights on one tail; an aileron sum of −2° on another; stuck angle-of-attack values on three tails; gross weight recorded 100 times too large on 16 tails. No tail classifier and no separability figure | FULL TEXT (checked) |
| Chu, Gorinevsky, Boyd 2010 and 2011 | Simulated fleets | Mixed-effects fleet regression with per-unit offsets | FULL TEXT (targeted) |
| Weiss et al. 2022b (mine) | **This dataset** | Uses one engine serial number only, stating that measurements vary with production scatter and degradation; trains the baseline per engine | FULL TEXT |
| Bays & Grenn 2026, JAIS (mine) | Probably this dataset | Fleet-level and aircraft-specific inference separating airframe from engine effects; synthetic verification errors 0.32 % (drag) and 0.25 % (engine fuel flow) | ABSTRACT ONLY |
| Zhang, Prakash, Tang 2026, arXiv:2607.24809 | Proprietary compressor records from 18 tails | Names aircraft-level variability as a domain shift; leave-one-unit-out MAE falls from 1,276 h to about 420 h with adaptation | FULL TEXT (targeted) |
| Jung et al. 2026, J. Eng. Gas Turbines Power | Real engine health data from three fleets | Cross-fleet error about twice in-fleet error (between engine families, not serials) | ABSTRACT ONLY |

### 4.2 Evaluation practice that treats aircraft identity as a leak

| Work | Practice | Depth |
|---|---|---|
| Yang, LaBella, Desell 2021 (NGAFID) | Validation flights come only from tails absent from training | FULL TEXT (targeted) |
| Yang & Desell 2022 (NGAFID public release) | Serial number, date and position removed for privacy, so public users cannot group folds by airframe (inference, not stated by the paper) | FULL TEXT (targeted) |
| Basora, Bry, Olive, Freeman 2021, Aerospace | Test set built from six held-out tails; tail numbers encrypted | FULL TEXT (targeted) |
| PHM North America 2024 challenge | Seven helicopter engines; observations shuffled and asset identifiers removed | Primary page |
| Pang Bo 2026, Science Data Bank A320 QAR set | Access terms forbid attempts to identify airline, flight or registration | Landing page |

### 4.3 Per-tail performance factors in airline performance monitoring

| Work | Finding | Depth |
|---|---|---|
| Airbus 2004, "Getting to Grips with Fuel Economy" | Flight planning should use individual aircraft performance factors from an ongoing monitoring programme; empty weight varies within a fleet. No fleet statistics | FULL TEXT (targeted) |
| del Pozo Domínguez 2023, TU Delft MSc thesis | 85 tails of one type: fuel-flow error 6.82 % with nominal BADA, 2.25 % with type-level calibration, about 1.50 % tail-specific. No distribution across tails | FULL TEXT (targeted) |
| Jarry, Dalmau, Very, Sun 2025, arXiv:2509.15736 | Nine A320-214 airframes aged 3 to 14 years: nominal model underestimates fuel by 4.81 %; an age term reduces this to 0.26 % | FULL TEXT |
| Uzun et al. 2019; Hetherington et al. 2026 | Tail-specific corrections bring fuel error to about 1 % or below | ABSTRACT ONLY |
| Boeing patent US 11,158,197 B2 (2021) | Per-tail fuel-flow bias applied to a nominal type model | Partial |

Published statistics on the spread of per-tail performance factors within a one-type fleet were not found.

### 4.4 Engine-to-engine and sensor-to-sensor differences

| Source | Fact | Depth |
|---|---|---|
| EASA TCDS E.004 Issue 07 (CFM56-7B) | Displayed EGT is the measured value modified by configuration-dependent shunts and a rating-dependent trim. A CFM56-7B fact; whether the DASHlink engines behave similarly is not established | FULL TEXT (targeted) |
| FAA AC 91-85B (RVSM) | Altimetry system error is invisible in service and includes airframe-to-airframe variability of static-source error; group limits are set on its mean and spread | FULL TEXT (targeted) |
| Sudolsky 2009, PHM Society (ARINC 717) | Frame configuration can differ between aircraft; engine serial number and other identity words can be recorded in the frame | FULL TEXT (targeted) |
| Simon 2010, ProDiMES User's Guide (NASA) | NASA's benchmark fleet simulator includes engine-to-engine manufacturing variation | FULL TEXT (targeted) |
| Middendorp 2026, TU Delft / KLM thesis | Gas-path analysis needs a baseline per engine | FULL TEXT (targeted) |

Not found: spread of new-engine EGT margin within a type; fuel-flow-meter tolerance statistics; documented quantisation or dataframe differences between tails of one fleet.

### 4.5 Identity leakage in other machines (brief)

- CWRU bearing data: the same physical bearing appears in training and test; accuracy reported to fall from 95 % to 53 % under a clean split (Rosa et al. 2024, citing Hendriks et al. 2022; FULL TEXT of the citing paper). Vieira et al. 2025 argue for bearing-wise splits.
- C-MAPSS and N-CMAPSS engines start with different, unknown initial wear by design (primary dataset pages).
- Radio-frequency and bus-level fingerprinting of transponders and avionics exists but identifies a transmitter, not an airframe from recorded parameters (SECONDARY MENTION).

### 4.6 Has anyone reported that tails of one type are easily separable?

No explicit report was found. The cues that would make it so are documented piecemeal:

| Suspected cue | Evidence |
|---|---|
| Sensor and rigging offsets | Gorinevsky 2012; FAA AC 91-85B |
| Performance and deterioration | del Pozo 2023; Jarry 2025; Bays & Grenn 2026 |
| Engine production scatter | Weiss 2022b (on this dataset); ProDiMES |
| Engine configuration and rating offsets | EASA TCDS E.004 |
| Recorder configuration | Sudolsky 2009 |
| Identity deliberately withheld by data providers | NGAFID release; PHM 2024; Science Data Bank terms |

---

## 5. Other open real flight-recorder or engine datasets

From the sub-review; primary pages read unless noted.

### 5.1 Real, airliner or regional jet

| Dataset | Content | Size | Terms | Notes |
|---|---|---|---|---|
| NASA DASHlink Sample Flight Data | 186 recorder parameters per flight, one regional-jet type | 35 tails, 310 archives | Licence not specified; public | The subject of this file |
| Curated 4-class set (DASHlink resource 1018) | 160 s approach windows, 20 variables, four labels | 99,837 windows | Not seen | Derived from the above |
| SCOOP cruise segments (Zenodo 10.5281/zenodo.15626545) | Cruise segments with derived parameters | 35 aircraft, 1.78 GB | ODC-ODbL 1.0 | Derived from the above |
| PRC Data Challenge 2025 (Zenodo 10.5281/zenodo.19184662) | ADS-B trajectories plus ACARS fuel burned per interval | 15,761 flights, 27 types, Apr–Oct 2025 | CC BY 4.0 | No recorder channels; no tail identifier in the flight list |
| PRC Data Challenge 2024 | Flight list with take-off weight; trajectories | 369,013 flights, 2022 | Not captured | Surveillance only |
| A320 LEAP-1A QAR set (Science Data Bank, DOI 10.57760/sciencedb.011os) | Engine operating parameters and ambient conditions | 147 files, 121 MB | By request; research use; no re-identification or redistribution | Number of aircraft not stated |
| "QAR data" (IEEE DataPort, DOI 10.21227/gpkk-4660) | One example file with code | 1.7 MB | CC BY; login | Not a fleet dataset |
| EUROCONTROL Aviation Data Repository for Research; OpenSky scientific datasets | Flight plans, trajectories, surveillance | Very large | Terms of use; registration | No recorder channels |

### 5.2 Real, general aviation, rotorcraft, unmanned

| Dataset | Content | Size | Terms |
|---|---|---|---|
| NGAFID maintenance dataset (Zenodo 10.5281/zenodo.6624956) | 23 sensors at 1 Hz, Cessna 172, flights around unplanned maintenance | 28,935 flights | Zenodo says CC BY 4.0; the paper says GPL v3 (conflict) |
| CAFUC1 and CAFUC2 (Zenodo) | 1 Hz kinematics and piston-engine channels, Cessna 172 and Cirrus SR20 | 120 real sorties each; anomalies in the second set are injected | CC BY 4.0 |
| PHM North America 2024 challenge | Helicopter turbine engine torque-margin data | 7 engines | Not captured |
| Airbus helicopter accelerometer set (ETH, DOI 10.3929/ethz-b-000415151) | 1-minute sequences at 1024 Hz | 2,271 sequences | CC BY-NC-SA 4.0 |
| ALFA (CMU) | Fixed-wing UAV with injected faults | 47 flights | CC BY 4.0 |

### 5.3 Simulated sets often mistaken for real

C-MAPSS; N-CMAPSS (simulated degradation, real flight conditions from Tail 687); PHM 2021 challenge (subset of N-CMAPSS); PHM North America 2025 (cites a NASA engine simulation and shows a Tail 687 profile; simulated status not stated outright); DLR Turbofan Sensor-FDI-Bench; AGTF30 degradation set on Kaggle.

### 5.4 Is there a second open multi-aircraft transport-category recorder dataset?

**Not found.** No other set is at once open, real, multi-aircraft, transport-category and with engine channels. The nearest are the A320 LEAP-1A QAR set (access by request, aircraft count unstated, small) and the PRC 2025 challenge (open and real, but fuel intervals and surveillance only). Kaggle and figshare were not searched.

---

## 6. What is published about the aircraft and engine type

Only what sources state:

- **Project page (not read directly; via search summary and Bleu-Laine et al. 2021):** a single type of regional jet in commercial service; de-identified so that it cannot be traced to a particular manufacturer or airline.
- **Weiss et al. 2022b (FULL TEXT):** the data were anonymised, so "there is no information about the aircraft or engine type". Gas-path data are limited to N1, N2, EGT and fuel flow.
- **Lu et al. 2026, Scientific Data (FULL TEXT):** lists the set as real flight data from a single regional jet type.
- **Bays 2025 (Zenodo record):** "an operational fleet of 35 regional jets"; no type named.
- **Scarso et al. 2024 (FULL TEXT):** describes the missions as regional flights flown in the United States and uses them with a CFM56-like engine model as representative missions. It does not say the recorded engines are CFM56.
- **Models paired with the data by users, none claimed to be the recorded engine:** C-MAPSS generic turbofan (Arias Chao et al.); NPSS two-spool turbofan of the 140 kN class (Weiss 2022a); a calibrated regional-jet engine model with no further detail (Weiss 2022b); a 737-800-like synthetic fleet (Bays & Grenn SOAP).

No source read names the aircraft type or the engine type, and no source read attempts to infer it. The statements above support "deliberately undisclosed". The unread FAQ documents and the project page may say more.

---

## 7. Verdicts

### (a) Has a real-versus-real between-aircraft reference been used to judge synthetic flight or engine data?

**NOT FOUND.**

Closest prior work, and what each lacks:
1. Krauth et al. 2023 and Olive et al. 2021: the real set is scored with the same replay-flyability metric and generators are judged by closeness to it. One metric only; no distance between two real sets; no split by aircraft or airport; no pre-stated pass rule.
2. Yoon et al. 2026 (DiTSG): a novelty metric normalised by the same quantity for held-out real scenes. Random-split type, novelty only.
3. Campbell et al. (NASA): proposes taking the physics-residual threshold from the real data's own residual. Proposed only; one airframe.
4. Joubaud et al. 2024: distance between two simulated C-MAPSS operating domains as a yardstick for augmented data. Simulated regimes, not engines.
5. Underhill & Weinert 2021: overlap between models of different real aircraft classes, used for surrogacy decisions, not for judging synthetic realism.
6. Outside aviation, the random-split version is explicit: Platzer & Reutterer 2021 (tabular), Ramesh et al. 2026 (vehicle telemetry; nine vehicles present but the reference is a subset split), Özaytaç & Karadağ Ataş 2026 (weather; pre-specified, per-location floors).
7. NASA-STD-7009B requires that referent uncertainty be characterised and that uncertainty intervals overlap, which supports the logic without prescribing the procedure.

How hard this was looked for: about 9 general web searches before the budget ran out, about 35 arXiv API queries, about 40 Crossref title queries, CORE and NTRS queries, phrase searches for "real-vs-real", "real-to-real", "tail-to-tail", "engine-to-engine", "unit-to-unit", "noise floor" and "noise ceiling" combined with synthetic, aircraft, flight, engine and turbofan; about 60 full texts read. Not searched: Chinese-language QAR literature, helicopter HUMS synthesis, military recorder synthesis, encounter-model validation reports. Safe wording for the paper is "to our knowledge", citing items 1, 2 and 6 as nearest precedents.

### (b) Has near-perfect separability of real tails in this or a similar dataset been reported?

**NOT FOUND** as a reported result. **PARTLY DONE** as to causes.

Closest prior work:
- Weiss et al. 2022b, on this dataset: restrict to one engine serial number because of production scatter and degradation. This acknowledges unit-to-unit differences in the engine channels without measuring them.
- Gorinevsky, Matthews, Martin 2012: per-tail fixed effects and persistent per-tail sensor offsets in real A320-family FOQA data; no classifier.
- Bays & Grenn 2026: aircraft-specific performance inference, probably on this dataset; per-tail results unread.
- del Pozo Domínguez 2023 and Jarry et al. 2025: a few percent of fuel flow is tail- or age-specific.
- Practice that presupposes the effect: tail-grouped splits (NGAFID, Basora et al.), withheld asset identifiers (PHM 2024), re-identification bans (Science Data Bank).
- Machine-identity leakage is quantified for bearings (95 % to 53 %), not for aircraft.

Missing from the literature: a tail-identity classifier on real same-type recorder data with a reported accuracy; attribution of separability to specific cues; a random-split versus tail-grouped gap on airliner data; any re-identification analysis of de-identified recorder data; any statement on tail separability in the papers that use this dataset.

How hard: 18 general web searches before the budget ran out; arXiv, OpenAIRE, Crossref, NTRS and PHM Society archive queries on tail classification, fingerprinting, leave-one-aircraft-out, domain shift between tails, federated learning across tails; citation lists of Bleu-Laine 2021, Baumann & Klingauf 2019, Kong 2022 and Scarso 2022 scanned (113 citing works by title). Citation chasing on Gorinevsky 2012 was not done and is the most likely place for a missed report.

### (c) Has anyone compared a physics engine simulation with the engine channels of this dataset?

**PARTLY DONE.**

- Arias Chao et al. 2021 (N-CMAPSS): the dataset's flight conditions drive C-MAPSS. Outputs are not compared with the recorded N1, N2, EGT or fuel flow, and the paper says no real data was available to characterise sensor noise.
- Weiss et al. 2022a: Mach, total pressure, total temperature and recorded N1 drive an NPSS turbofan model. No comparison of model outputs with recorded N2, EGT or fuel flow is reported.
- Weiss et al. 2022b: model-generated fault deltas from a calibrated regional-jet engine model are added to the real engine channels. The baseline is a neural network trained on the real channels; the physics model is not compared with them in the paper.
- Scarso et al. 2022 (abstract only): 1 Hz data from the dataset plus unmeasured quantities generated by an engine model. This is the item most likely to contain a model-versus-measurement check, and it could not be read.
- Scarso et al. 2024: missions used as boundary conditions for a CFM56-like digital twin; no comparison.
- Bays & Grenn 2026: physics-based aerodynamic and propulsion models fitted to cruise data, probably from this dataset, with fuel-flow deviation per engine as an inferred quantity. A fit of a performance model, not a comparison of an independent engine simulation with the channels; unread beyond the abstract.

So engine models have been driven by, and overlaid on, this dataset, but an explicit simulated-versus-recorded comparison of the engine channels was not found in anything readable. Searched: Semantic Scholar and CORE for "DASHlink" (14 and 8 hits), NTRS, Europe PMC, DataCite, Zenodo, the Stuttgart and Darmstadt repositories, and the citing works above.

---

## 8. Reference list

Depth: FT = full text, AB = abstract only, SM = secondary mention. "(s)" = read by a sub-review.

### Dataset and primary pages
- NASA / DASHlink. "Flight Data For Tail 652" … "Flight Data For Tail 687" (35 entries; issued 2012-12-03/04). https://data.nasa.gov/dataset/flight-data-for-tail-652 and siblings. Catalogue metadata read in full.
- NASA / DASHlink. "FAQ" (DASHLINK_901, issued 2014-02-11). https://data.nasa.gov/dataset/faq. Metadata read; documents not opened.
- Matthews, B. (2012). "Sample Flight Data". NASA DASHlink project 85. https://c3.nasa.gov/dashlink/projects/85/. Not reachable; SM.
- Matthews, B. "Sample Flight Data – Curated 4 Class Anomaly Detection Data Set". DASHlink resource 1018. https://c3.nasa.gov/dashlink/resources/1018/. Not reachable; SM.
- Bays, L. (2025). "Cruise Segment Data from the NASA DASHlink Dataset Extracted and Processed by the Initial Release of SCOOP (v1.0.0)". Zenodo. DOI 10.5281/zenodo.15626545. Record read.
- Bays, L. (2025). "Synthetic Operational Cruise Dataset from SOAP V2.0". Zenodo. DOI 10.5281/zenodo.17211416. Record read.

### Works using or discussing the dataset
- Arias Chao, M., Kulkarni, C., Goebel, K., Fink, O. (2021). "Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics". Data 6(1):5. DOI 10.3390/data6010005. FT.
- Weiss, M., Staudacher, S., Becchio, D., Keller, C., Mathes, J. (2022). "Steady-State Fault Detection with Full-Flight Data". Machines 10(2):140. DOI 10.3390/machines10020140. FT.
- Weiss, M., Staudacher, S., Mathes, J., Becchio, D., Keller, C. (2022). "Uncertainty Quantification for Full-Flight Data Based Engine Fault Detection with Neural Networks". Machines 10(10):846. DOI 10.3390/machines10100846. FT.
- Scarso, S., Staudacher, S., Keller, C., Mathes, J. (2022). "Mission Severity Assessment Based on 1Hz Engine Data". ASME Turbo Expo, GT2022-80923. DOI 10.1115/gt2022-80923. AB.
- Scarso, S., Staudacher, S., Mathes, J., Schwarz, N. (2024). "A model to assess the importance of runway and taxiway particles to aircraft engine compressor deterioration". Frontiers in Mechanical Engineering. DOI 10.3389/fmech.2024.1420472. FT.
- Bleu-Laine, M.-H., Puranik, T. G., Mavris, D. N., Matthews, B. (2021). "Predicting Adverse Events and their Precursors in Aviation Using Multi-Class Multiple-Instance Learning". AIAA SciTech; arXiv:2103.06244. FT.
- Memarzadeh, M., Matthews, B., Templin, T. "Multi-Class Anomaly Detection in Flight Data using Semi-Supervised Explainable Deep Learning Model". NASA NTRS 20205009941 (journal version: Aerospace 9(8):437, 2022, details from memory). FT of the NTRS version.
- Kong, Y., Zhang, X., Mahadevan, S. (2022). "Bayesian Deep Learning for Aircraft Hard Landing Safety Assessment". IEEE Trans. Intelligent Transportation Systems. DOI 10.1109/TITS.2022.3162566. AB.
- Lee, H., Puranik, T. G., Mavris, D. N. (2021). "Deep Spatio-Temporal Neural Networks for Risk Prediction and Decision Support in Aviation Operations". J. Comput. Inf. Sci. Eng. DOI 10.1115/1.4049992. AB.
- Song, J., Hou, F., Wang, X., Yue, X. (2026). "A mechanism-aided transformer may transform in-flight aviation safety". PNAS Nexus. DOI 10.1093/pnasnexus/pgag154. FT (data sections).
- Öztürk, G., Erol, B. (2026). "Anomaly Analysis for ILS Final Approach Using Clustering and LSTM-VAE". RAST conference. DOI 10.1109/RAST69551.2026.11672584. AB.
- Bays, L. V., Grenn, M. W. (2026). "A Framework for Extracting Stable Cruise Segments From Operational Performance Data". AIAA AVIATION 2026 Forum. DOI 10.2514/6.2026-4238. Title only.
- Bays, L. V., Grenn, M. W. (2026). "An Open Synthetic Operational Aircraft Performance Model (SOAP)". IEEE Aerospace Conference. DOI 10.1109/AERO66936.2026.11520096. AB.
- Bays, L. V., Grenn, M. W. (2026). "Hierarchical Bayesian Aircraft Performance Monitoring". J. Aerospace Information Systems. DOI 10.2514/1.I011757. AB.
- Asghar, T., Mufti, B., Zaheer, S. Q., Ahmed, L. (2026). "Hybrid Machine Learning for Imbalanced Landing-Phase Safety Event Prediction from Flight Data". arXiv:2611.08386. FT (s).
- Akbari Asanjan, A., Memarzadeh, M., Matthews, B., Oza, N. (2026). "Improving Variational Autoencoder using Random Fourier Transformation: An Aviation Safety Anomaly Detection Case-Study". arXiv:2601.01016. FT (s).
- Dudukcu, H. V., Taşkıran, M., Kahraman, N. (2025). "AnoSense: Edge computing for real-time flight anomaly detection by using embedded deep neural networks". Gümüşhane Univ. J. Science. DOI 10.17714/gumusfenbil.1676270. AB.
- Lee, J. M., Choi, D. (2026). "Characterizing Operational-Mechanism Signatures of Hard Landings using Autoencoder Reconstruction Errors". J. Korean Soc. Aviation and Aeronautics. DOI 10.12985/ksaa.2026.34.3.222. AB.
- Milton, K., Zhou, G. (2026). "Resource-Aware Model Comparison for DASHlink Multi-Class Flight-Anomaly Screening". PHM Society Conference. DOI 10.36001/phmconf.2026.v18i1.5060. Title only.
- Lu, J. et al. (2026). "A High-Fidelity Multi-Model Benchmark Dataset for General Aviation Anomaly Detection Generated via Physics-Based Fault Injection". Scientific Data. DOI 10.1038/s41597-026-07733-y. FT (relevant passages).
- Baumann, S., Gnisia, M., Feifel, P., Klingauf, U. (2018). "Identifikation und Behandlung von Ausreißern in Flugbetriebsdaten für Machine Learning Modelle". Deutscher Luft- und Raumfahrtkongress 2018, Friedrichshafen. SM.
- Baumann, S., Klingauf, U. (2019/2020). "Modeling of aircraft fuel consumption using machine learning algorithms". CEAS Aeronautical Journal. DOI 10.1007/s13272-019-00422-0. AB.
- Baumann, S. (2019). "Using Machine Learning for Data-Based Assessing of the Aircraft Fuel Economy". IEEE Aerospace Conference. DOI 10.1109/AERO.2019.8742011. AB.
- Baumann, S., Neidhardt, T., Klingauf, U. (2021). "Evaluation of the aircraft fuel economy using advanced statistics and machine learning". CEAS Aeronautical Journal. DOI 10.1007/s13272-021-00508-8. FT (does not use the dataset).
- Lee, H., Li, G., Rai, A., Chattopadhyay, A. (2020). "Real-time anomaly detection framework using a support vector regression for the safety monitoring of commercial aircraft". Advanced Engineering Informatics 44:101071. DOI 10.1016/j.aei.2020.101071. AB.
- Li, G., Lee, H., Rai, A., Chattopadhyay, A. (2020). "Analysis of operational and mechanical anomalies in scheduled commercial flights using a logarithmic multivariate Gaussian model". Transportation Research Part C. DOI 10.1016/j.trc.2019.11.011. AB.
- Sheridan, K. et al. (2020). "An Application of DBSCAN Clustering for Flight Anomaly Detection During the Approach Phase". AIAA SciTech. DOI 10.2514/6.2020-1851. SM.
- Mangortey, E. et al. (2020). "Application of Machine Learning Techniques to Parameter Selection for Flight Risk Identification". AIAA SciTech. DOI 10.2514/6.2020-1850. AB.
- Ackley, J. L., Puranik, T. G., Mavris, D. (2020). "A Supervised Learning Approach for Safety Event Precursor Identification in Commercial Aviation". AIAA AVIATION. DOI 10.2514/6.2020-2880. SM.
- Lee, H. et al. (2020). "Critical Parameter Identification for Safety Events in Commercial Aviation Using Machine Learning". Aerospace 7(6):73. FT (does not use the dataset).
- Memarzadeh, M., Matthews, B., Avrekh, I. (2020). "Unsupervised Anomaly Detection in Flight Data Using Convolutional Variational Auto-Encoder". Aerospace 7(8):115. FT (does not use the dataset).

### Synthetic data and evaluation (sub-review unless noted)
- Olive, X., Sun, J., Murça, M. C. R., Krauth, T. (2021). "A Framework to Evaluate Aircraft Trajectory Generation Methods". 14th USA/Europe ATM R&D Seminar. FT (s).
- Krauth, T., Morio, J., Olive, X., Figuet, B., Monstein, R. (2021). "Synthetic Aircraft Trajectories Generated with Multivariate Density Models". Eng. Proc. 13(1):7. DOI 10.3390/engproc2021013007. FT (s).
- Krauth, T., Lafage, A., Morio, J., Olive, X., Waltert, M. (2023). "Deep generative modelling of aircraft trajectories in terminal maneuvering areas". Machine Learning with Applications 11:100446. FT (s, checked).
- Barratt, S., Kochenderfer, M., Boyd, S. (2018). "Learning Probabilistic Trajectory Models of Aircraft in Terminal Airspace from Position Data". arXiv:1810.09568. FT (s).
- Jarry, G., Couellan, N., Delahaye, D. (2019). "On the Use of Generative Adversarial Networks for Aircraft Trajectory Generation and Atypical Approach Detection". EIWAC 2019. DOI 10.1007/978-981-33-4669-7_13. FT (s).
- Jung, S., Hardy, J., Kochenderfer, M. (2023). "Inferring Traffic Models in Terminal Airspace from Flight Tracks and Procedures". arXiv:2303.09981. FT (s).
- Wijnands, Sharpanskykh, A., Aly (2024). "Generation of Synthetic Aircraft Landing Trajectories Using Generative Adversarial Networks". SESAR Innovation Days 2024, paper 054. FT (s).
- Murad, A., Ruocco, M. (2025). "Synthetic Aircraft Trajectory Generation Using Time-Based VQ-VAE". arXiv:2504.09101. FT (s).
- Yoon, Lee (2025). "Aircraft Trajectory Dataset Augmentation in Latent Space". arXiv:2506.07585. FT (s).
- Larsen et al. (2025). "Learning to Land Anywhere: Transferable Generative Models for Aircraft Trajectories". arXiv:2511.04155. FT (s).
- Matsuda, Takeishi, Yairi (2026). "High-fidelity Aircraft Trajectory Generation Using a Flow-based Generative Model". Trans. JSASS 69(1):9–18. DOI 10.2322/tjsass.69.9. FT (s).
- Yoon et al. (2026). "DiTSG: Context-Aware Air Traffic Scene Generation with Multi-Agent Diffusion Transformers". arXiv:2610.16959. FT (s, checked).
- Underhill, N., Weinert, A. (2021). "Applicability and Surrogacy of Uncorrelated Airspace Encounter Models at Low Altitudes". arXiv:2103.04753. FT (s).
- Campbell, Ilangovan, Gregory, Mikaelian. "Data Augmentation for Intelligent Contingency Management Using Generative Adversarial Neural Networks". NASA NTRS 20210025103. FT (s).
- Aly, Sharpanskykh, A. (2025). "Synthetic Flight Data Generation Using Generative Models". ICNS 2025. DOI 10.1109/ICNS65417.2025.10976960. FT (s).
- Esteve, Zanin, M. (2026). "Generation of synthetic delay time series for air transport applications". arXiv:2601.04279. FT (s).
- Patent EP 4365790 A1 / US 12492010, "Synthetic flight performance data generation". SM (s).
- Xiong, Fink, O., Zhou, Ma (2023). "Controlled physics-informed data generation for deep learning-based remaining useful life prediction under unseen operation conditions". arXiv:2304.11702. FT (s).
- Ren, Wang, Laili (2024). "Diff-MTS: Temporal-Augmented Conditional Diffusion-based AIGC for Industrial Time Series". arXiv:2407.11501. FT (s).
- Wang et al. (2026). "Physics-informed Diffusion Generative Model for Time-Series Data Synthesis in Dynamic Systems". arXiv:2608.10941. FT (s).
- Joubaud, Zotov, Bektas, Kubler, Le Traon (2024). "CycleGAN-Based Data Augmentation for Enhanced Remaining Useful Life Prediction under Unsupervised Domain Adaptation". PHM Society Conference 2024. FT (s).
- Mora-de-León et al. (2025). "Text-Conditioned Diffusion-Based Synthetic Data Generation for Turbine Engine Sensor Analysis and RUL Estimation". Machines 13(5):374. DOI 10.3390/machines13050374. FT (s).
- Do, Lin, Lai (2023). "Validation of the Flight Dynamics Engine of the X-Plane Simulator in Comparison with the Real Flight Data of the Quadrotor UAV Using CIFER". Drones 7(9):548. DOI 10.3390/drones7090548. FT (s).
- Wang et al. (2023). "RflyMAD: A Dataset for Multicopter Fault Detection and Health Assessment". arXiv:2311.11340. FT (s).
- Tong et al. (2023). "Machine Learning for UAV Propeller Fault Detection based on a Hybrid Data Generation Model". arXiv:2302.01556. FT (s).
- Zinnecker, Chapman, Lavelle (2014). "Development of a Twin-Spool Turbofan Engine Simulation Using T-MATS". NASA NTRS 20140016530. FT (s).
- EASA (2024). "Concept Paper: guidance for Level 1 & 2 machine learning applications, Issue 02". https://www.easa.europa.eu/en/downloads/139504/en. FT of relevant sections (s).
- NASA (2024). NASA-STD-7009B, "Standard for Models and Simulations". FT of relevant sections (s).
- Yoon, J., Jarrett, D., van der Schaar, M. (2019). "Time-series Generative Adversarial Networks". NeurIPS. FT (s).
- Esteban, C., Hyland, S., Rätsch, G. (2017). "Real-valued (Medical) Time Series Generation with Recurrent Conditional GANs". arXiv:1706.02633. FT (s).
- Lopez-Paz, D., Oquab, M. (2017). "Revisiting Classifier Two-Sample Tests". ICLR; arXiv:1610.06545. FT (s).
- Ang et al. (2023). "TSGBench: Time Series Generation Benchmark". VLDB; arXiv:2309.03755. FT (s).
- Stenger et al. (2025). "STEB: In Search of the Best Evaluation Approach for Synthetic Time Series". arXiv:2505.21160. FT (s).
- Platzer, M., Reutterer, T. (2021). "Holdout-Based Empirical Assessment of Mixed-Type Synthetic Data". Frontiers in Big Data; arXiv:2104.00635. FT (s).
- Ramesh, H. N. et al. (2026). "Conditional Diffusion Models for Energy-Efficient Driving". arXiv:2608.28142. FT (s, checked).
- Özaytaç, M., Karadağ Ataş, Ö. (2026). "Marginal Calibration Masks Generator Differences in Held-Out Evaluation of Multivariate Time Series, with an Application to ERA5 Weather Sequences". arXiv:2609.33761. FT (s, checked).
- Watt-Meyer et al. (2023). "ACE: A fast, skillful learned global atmospheric model for climate prediction". arXiv:2310.02074. FT (s).
- Montali et al. (2023). "The Waymo Open Sim Agents Challenge". arXiv:2305.12032. FT (s).

### Identifiability and performance monitoring (sub-review unless noted)
- Gorinevsky, D., Matthews, B., Martin, R. (2012). "Aircraft Anomaly Detection using Performance Models Trained on Fleet Data". CIDU 2012. DOI 10.1109/cidu.2012.6382196; NTRS 20130001693. FT (s, checked).
- Chu, E., Gorinevsky, D., Boyd, S. (2010). "Detecting Aircraft Performance Anomalies from Cruise Flight Data". AIAA-2010-3307. FT (s).
- Chu, E., Gorinevsky, D., Boyd, S. (2011). "Scalable Statistical Monitoring of Fleet Data". IFAC World Congress. FT (s).
- Yang, H., LaBella, A., Desell, T. (2021). "Predictive Maintenance for General Aviation Using Convolutional Transformers". arXiv:2110.03757. FT (s).
- Yang, H., Desell, T. (2022). "A Large-Scale Annotated Multivariate Time Series Aviation Maintenance Dataset from the NGAFID". arXiv:2210.07317. FT (s).
- Basora, L., Bry, P., Olive, X., Freeman, F. (2021). "Aircraft Fleet Health Monitoring with Anomaly Detection Techniques". Aerospace 8(4):103. DOI 10.3390/aerospace8040103. FT (s).
- Zhang, Prakash, Tang (2026). "Towards Real-World RUL Prediction for Aircraft Compressors Under Variable Conditions with Physics-Guided Domain Adaptation". arXiv:2607.24809. FT (s).
- Jung et al. (2026). "Toward Generalizable Predictive Health Models for Diverse Turbofan Engines Via Knowledge Transfer". J. Eng. Gas Turbines Power. DOI 10.1115/1.4072627. AB (s).
- Airbus (2004). "Getting to Grips with Fuel Economy", Issue 4. FT (s).
- del Pozo Domínguez (2023). "Modeling Tail-Specific Performance Using Historical Flight Data and Machine-Learning Techniques". MSc thesis, TU Delft. FT (s).
- Jarry, G., Dalmau, R., Very, P., Sun, J. (2025). "Aircraft Fuel Flow Modelling with Ageing Effects". arXiv:2509.15736. FT (s).
- Uzun, M., Demirezen, M. U., Koyuncu, E., Inalhan, G. (2019). "Design of a Hybrid Digital-Twin Flight Performance Model Through Machine Learning". IEEE Aerospace Conf. DOI 10.1109/AERO.2019.8741729. AB (s).
- EASA (2023). TCDS E.004 Issue 07, CFM56-7B. FT (s).
- FAA (2019). AC 91-85B. FT (s).
- Sudolsky (2009). "ARINC 573/717, 767 and 647A: The Logical Choice for Maintenance Recording…". PHM Society. FT (s).
- Simon, D. (2010). "ProDiMES User's Guide". NASA NTRS 20100005639. FT (s).
- Rosa, Braga, Silva (2024). arXiv:2407.14625; Vieira et al. (2025). arXiv:2509.22267 (bearing data leakage). FT (s).

### Other datasets (sub-review; primary pages)
- NGAFID maintenance dataset, Zenodo DOI 10.5281/zenodo.6624956.
- PRC Data Challenge 2025, Zenodo DOI 10.5281/zenodo.19184662; PRC Data Challenge 2024, https://ansperformance.eu/study/data-challenge/dc2024/.
- Pang Bo (2026). "QAR data related to A320 engine operating parameters". Science Data Bank. DOI 10.57760/sciencedb.011os.
- PHM North America 2024 challenge, https://data.phmsociety.org/phm2024-conference-data-challenge/.
- Airbus Helicopter Accelerometer Dataset, DOI 10.3929/ethz-b-000415151; ALFA, DOI 10.1184/R1/12707963; CAFUC1/CAFUC2, Zenodo DOIs 10.5281/zenodo.18537816 and 10.5281/zenodo.19124264.

---

## Could not access / not verified

**Primary pages and documents**
- DASHlink project page `c3.nasa.gov/dashlink/projects/85/` and its resource and discussion pages: host timed out on every attempt. The project description, any usage wording, the member list, and the comment about a download script are known only second-hand.
- The 35 per-tail landing pages (`c3.nasa.gov/dashlink/resources/630/` to `/664/`) and the curated 4-class page (`/resources/1018/`).
- The two FAQ documents (`Sample_Flight_Data_FAQ.doc`, `Sample_Flight_Data_FAQ_2.doc`): .doc files, deliberately not opened.
- Archive sizes per tail, flight counts per tail (except the two secondary figures in 1.3), calendar date ranges, the parameter list with per-parameter sampling rates: none is published on a page I could reach.
- The tail count conflict (35 in the catalogue against 36 in two secondary sources).

**Papers on the dataset**
- Baumann, Gnisia, Feifel, Klingauf 2018 (DGLR): not located online.
- Baumann & Klingauf 2019/2020 (CEAS Aeronaut. J.) and Baumann 2019 (IEEE Aerospace): paywalled; which tails and how many flights were used is not verified.
- Lee et al. 2020 (Adv. Eng. Informatics) and Li et al. 2020 (Transp. Res. C): abstracts only; the abstracts do not name the dataset.
- Scarso et al. 2022 (ASME GT2022-80923): abstract only. This is the single most important unread item for verdict (c).
- Bays & Grenn: SCOOP and SOAP preprints (TechRxiv returned 403), AIAA 2026-4238, the IEEE Aerospace SOAP paper and the JAIS paper beyond their abstracts. Most important unread items for verdict (b) and relevant to (a) and (c).
- Kong, Zhang, Mahadevan 2022; Lee, Puranik, Mavris 2021; Öztürk & Erol 2026; Dudukcu et al. 2025; Lee & Choi 2026: abstracts only. Milton & Zhou 2026: title only.
- Sheridan et al. 2020, Mangortey et al. 2020, Ackley et al. 2020, Wang 2026 (SAE), Alipour & Malaek 2026, Saxena et al. 2025: whether they use this dataset is not confirmed.
- The journal version of Memarzadeh et al. (Aerospace 9(8):437) is cited from memory; I read the NTRS version.
- Whether the PHM North America 2025 challenge data are simulated, and which Tail 687 files it and N-CMAPSS drew on.

**Coverage gaps in the search**
- General web search stopped early (shared budget exhausted); OpenAlex unavailable; Semantic Scholar keyword search mostly rate-limited. A full-text search for the dataset name across the literature was therefore not possible. The list in section 2 is a lower bound.
- Citations of N-CMAPSS (several hundred) were not scanned for work that goes back to the recorded engine channels.
- Citation chasing on Gorinevsky et al. 2012 was not done.
- Not searched: Kaggle, figshare, Chinese-language QAR literature, helicopter HUMS synthesis, military recorder synthesis, MIT Lincoln Laboratory encounter-model validation reports.

**Sub-review items not read**
- Paywalled: Wang et al. 2024 (DiffRUL), Zhang et al. 2021 (IEEE TII), Sisson & Moncayo 2023, Sprockhoff et al. 2024, Murça & de Oliveira 2020, Aksoy et al. 2021, Pepper et al. 2025, Saxena et al. 2008.
- Standards: EUROCAE ED-324 / SAE ARP6983; EASA MLEAP report; 14 CFR Part 60, CS-FSTD(A), ICAO Doc 9625 (described from memory).
- Patent EP 4365790 A1 / US 12492010 (search summary only).
- Airbus "Getting to Grips with Aircraft Performance Monitoring"; any Boeing performance-monitoring document; Li 2013 (MIT thesis); Chati & Balakrishnan 2013; the KLM / TU Delft EGT-margin thesis.
- From memory only: Yale et al. 2020; Birchfield et al. 2017; neuroscience noise-ceiling literature; Hendriks et al. 2022; N1-trim and identification-plug sources.
- Bibliographic details to re-check before citing: venue and DOI of Campbell et al.; author list of RflyMAD; journal versions of Barratt et al., Jung et al. and Xiong et al.; first names and full author lists marked incomplete in section 8.
