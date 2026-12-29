# B. Aero-engine PHM benchmarks, engine models and their validation: literature notes

Date of search: 2026-11-21. Scope: questions 1 to 7 of the brief, then verdicts on G1 to G4, then references.

## How to read these notes

- **Reading depth** is given for every source:
  - FULL TEXT (end to end): the whole paper was read.
  - FULL TEXT (targeted): the full text was retrieved and the named sections were read; the rest was only keyword-scanned.
  - ABSTRACT ONLY: only the abstract or a publisher/record page was read.
  - METADATA ONLY: the reference was confirmed to exist (Crossref, OpenAlex or arXiv) but not read.
  - SECONDARY MENTION: known only through another source that cites it.
- Quotes are short (under 15 words) and at most one per source. Everything else is paraphrase.
- Section numbers refer to the cited paper.
- **Search limits.** The shared web-search budget ran out part-way through. After that, only direct fetches of known URLs and the scholarly indexes named in the brief (arXiv, OpenAlex, Crossref) were used. Absence claims below ("not found") are therefore weaker than a systematic review would give; each one says so.
- Temporary copies of open-access PDFs were kept only in the session scratchpad, not in the repository.

---

## 1. The dataset papers: what they claim about realism and validation

### 1.1 C-MAPSS data (Saxena, Goebel, Simon, Eklund 2008). FULL TEXT (end to end)

- **Model used (§III.A).** C-MAPSS, a simulation of a generic large commercial turbofan of the 90,000 lb thrust class, run in closed loop with its built-in controller (fan-speed controller, limit regulators, core-speed acceleration and deceleration limiter).
- **What the data are (§V, §V.B, §V.D).** Each flight contributes one snapshot, taken after the simulated response has reached steady state, at one of six operating conditions. There is no within-flight dynamic content in the original C-MAPSS data.
- **The only check against a real engine (§III.B).** Response surfaces of sensed outputs against flow and efficiency changes were generated and compared with those published for a real engine by Goebel et al. (2007). Units were not expected to match, and the stated expectation was only that "the qualitative response should be similar". No metric, tolerance or acceptance criterion is given.
- **Noise (§V.B).** The authors state that no real data were available to characterise noise, so a mixture of normal distributions was assumed from literature values.
- **Unit-to-unit variation (§V.A, §V.B).** Initial wear from manufacturing and assembly variation is modelled by drawing initial flow and efficiency offsets bounded within 1 % of the healthy condition. Table 3 repeats the wear values of Chatterjee and Litt (2003): for example initial wear of -0.18 % fan efficiency, -1.01 % LPC flow, -0.48 % HPT efficiency.
- **Realism claims.** The paper describes C-MAPSS as a tool for simulating a realistic large commercial turbofan. It makes no claim of validation against recorded engine data.

### 1.2 The C-MAPSS software (Frederick, DeCastro, Litt 2007; Liu et al. 2012). FULL TEXT (targeted: §1.1, §3.0, §4.4 of the 2007 guide; keyword scan of the 2012 guide)

- The guide describes a transient simulation of a generic 90K engine built for controls and diagnostics research. It does not name a real engine and reports no comparison with engine test or flight data.
- §1.1 states that, to keep the model simple and fast, "the sensors and actuators are assumed to be ideal": no dynamics, no delays, no errors or biases. §4.4 explains how a user could add them, and warns that the supplied controller gains were designed without them.
- §3.0 notes that the health-parameter adjustments can also represent engine-to-engine variation.
- The Version 2 guide (2012) repeats the "realistic, non-proprietary" description; the scan found no validation statement.

### 1.3 C-MAPSS40k (May, Csank, Lavelle, Litt, Guo 2010). FULL TEXT (targeted: abstract, §1, §2.1.2, §2.1.3, §2.2, §3, §4)

This is a different, later model from the one that produced the benchmark datasets. It matters here because it is the only member of the family with a stated link to real data.

- §1 says the model was developed to match steady-state and transient data from a flight test of a highly instrumented engine, with those data "serving as validation". The paper shows no model-versus-data plot, error figure or tolerance; the data are not public.
- It lists the mechanisms the 90K model lacks (see section 6 below): sensor and actuator dynamics, fuel-metering valve with rate limits, hysteresis and a 40 ms transport delay, variable bleed valve and variable stator vane actuators with backlash, acceleration schedule, a minimum Wf/Ps3 limit for decelerations, ground and flight idle schedules, heat transfer and tip-clearance effects on stall margin.
- It states that surge-margin debits from engine-to-engine variation are the one effect it does not model.

### 1.4 N-CMAPSS (Arias Chao, Kulkarni, Goebel, Fink 2021). FULL TEXT (end to end)

**What was taken from real flight data.**

- §2.2 and reference [22]: the source is "DASHlink - Flight Data For Tail 687" (c3.nasa.gov/dashlink/resources/664), accessed January 2019. Only one tail is named.
- Table 1 lists the flights of Tail 687 by length: 18 flights of 1 to 3 h (class 1), 149 of 3 to 5 h (class 2), 185 of more than 5 h (class 3); 352 in total. The table is introduced as an example, and the paper does not say which flights were assigned to which simulated unit.
- Table 4 and Fig. 3: four variables were taken as the scenario descriptor w: altitude, flight Mach number, throttle-resolver angle (TRA, in %) and total temperature at the fan inlet (T2). Only the part of each flight above 10,000 ft was used (climb, cruise, descent).
- The paper does not say how the recorded lever angle was mapped to the C-MAPSS TRA scale.
- Recorded engine channels (N1, N2, EGT, fuel flow) are not mentioned anywhere in the paper.

**What was simulated.**

- §2.1 and §3 step 3: the engine response comes from the C-MAPSS dynamical model, a 90,000 lb class engine, not the engine type of the recorded aircraft.
- §3.1: degradation is imposed on flow and efficiency of five rotating components. Initial unit-to-unit variation is a uniform draw U(0, 0.01) per component; §3.4.2 describes the result as an engine-to-engine variability of 10 % of the health index. This is an assumption, not a measured spread.
- §3.3: Gaussian noise at a 65 dB signal-to-noise ratio is added to the simulated outputs because "there were no real data available to characterize true noise levels". The paper notes that the inputs w already contain real sensor noise.

**Validation (§3.4 "Technical Validation").** Three checks, none against recorded engine data:
1. flight profiles lie inside the C-MAPSS flight envelope (§3.4.1);
2. degradation trajectories show the intended shapes (§3.4.2, §3.4.3);
3. model outputs follow expected behaviour and stay within physically meaningful bounds.

Plus the observation that two subsets had already been used in the authors' own papers.

**Realism claims and stated limits.** The abstract and §5 describe two fidelity improvements over C-MAPSS (real flight conditions; degradation linked to operating history). §5 lists limits: accelerated ageing, and faults limited to flow and efficiency changes. §1 criticises the original C-MAPSS data for a fidelity gap (six cruise snapshots, onset independent of history).

**Points for the coordinator.**

- N-CMAPSS used Tail 687, the tail whose second archive is the reserved holdout in this project. N-CMAPSS publishes only altitude, Mach, TRA and T2 above 10,000 ft for an unstated subset of flights, not the engine channels, so the engine-channel holdout is not exposed. It is still worth recording in the pre-registration.
- Table 1 reports 185 flights longer than 5 h and §3.4.1 describes class 3 as 5 to 7 h. For a regional jet this is surprising. I could not check it; it can be checked against the local copy of the first archive.

### 1.5 PHM Society 2021 data challenge. FULL TEXT (short description document)

Uses N-CMAPSS and describes it as synthetic run-to-failure trajectories under real flight conditions. No added validation.

### 1.6 Later synthetic turbofan datasets, 2022 to 2026

| Dataset | Engine model | Flight conditions | Validation against recorded engine data | Reading depth |
|---|---|---|---|---|
| PHM North America 2025 data challenge (eight engines, ESN101 to ESN108) | NASA AGTF30 per Mauthe et al. (2026), who list the creators as unknown | Not stated on the challenge page; the page shows a DASHlink profile only as an illustration | None stated | Challenge page: ABSTRACT-level page read. Mauthe et al.: FULL TEXT (targeted) |
| Yasantha, Thibbotuwawa, Nielsen (2026), "Run-to-failure simulations of 480 geared turbofan engines under recorded flight conditions" (Zenodo code record v1.1, data descriptor in preparation) | NASA AGTF30 (C build) | "recorded N-CMAPSS flights", so again the Tail 687 conditions | None; verification is bit-level agreement with MATLAB | Zenodo record and repository README read; no paper yet |
| Kaggle "AGTF30 Turbofan Engine Degradation Dataset" (2026) | AGTF30 with T-MATS | Not verified | Not verified | Search summary only |
| Leyli-Abadi et al. (2026) | OpenDeckSMR, a steady-state turbofan simulator | Synthetic scenarios with maintenance events | None; simulator-only | FULL TEXT (targeted: §2.4, §3) |
| Cheng and Miao (2026), CruiseBench | N-CMAPSS, cruise segments only | Inherited from N-CMAPSS | None. "Real-flight-aligned" refers to the inputs | Abstract and targeted scan |

Notes:
- AGTF30 is a concept engine (an advanced geared turbofan as envisaged in 2016), so there is no real engine it could be validated against (Chapman and Litt 2017; ABSTRACT ONLY).
- Leyli-Abadi et al. (§2.4) say C-MAPSS "assumes a non-realistic and specific degradation pattern", that N-CMAPSS still has fast degradation and no maintenance, and that the PHM 2025 data have few examples and fixed degradation rates.

### 1.7 Did anyone compare C-MAPSS or N-CMAPSS outputs with recorded engine data?

- **For the benchmark datasets: nothing found.** No paper was found that compares C-MAPSS or N-CMAPSS dataset outputs with recorded engine channels, with or without an acceptance criterion. (Searches: general web, arXiv, OpenAlex; budget-limited.)
- **For the model family: one case, and it reports mismatch.** Simon and Rinehart (2015; FULL TEXT, targeted) built a piecewise-linear model from C-MAPSS40k and applied it to ground-test data from Pratt & Whitney F117 engines (the NASA VIPR tests). They state that "C-MAPSS40k is not the same engine and therefore notable engine-to-model mismatches exist". With the original model it was not possible to tell normal from anomalous behaviour; the model had to be re-trimmed with curve fits to the engine's own steady-state data. This is a comparison of a different model with a different engine for a diagnostics purpose, not a realism test of the PHM benchmarks.
- **Same flight data used as input only, by a second group.** Weiss et al. (2022a; FULL TEXT, targeted §3.4) took Mach number, total pressure, total temperature and relative fan speed from 100 flights of the same NASA sample flight data (Matthews and Oza 2012) to drive an NPSS transient model of a 140 kN two-spool turbofan. They also did not compare simulated outputs with the recorded engine channels. They prescribed N1 rather than throttle, which sidesteps the control law.

---

## 2. Published critiques of C-MAPSS-style benchmarks

| Source | Critique | Reading depth |
|---|---|---|
| Ramasso and Saxena (2014) | Survey of 70 papers. Dataset FD001 was used most (55 %); only a few papers used the official test sets, and mixed datasets and metrics made results hard to compare. Proposes usage guidelines. It does not question realism. | FULL TEXT (targeted §3, §5, conclusions) |
| Arias Chao et al. (2021) §1 | States that available prognostics datasets lack complexity present in real systems and that algorithms developed on them are often not transferable to real applications. | FULL TEXT |
| Mauthe et al. (2026, v3) | Of 110 public degradation datasets, five concern aircraft engines and that application "entails only simulated data sets". | FULL TEXT (targeted: §2, Tables 1 and 2) |
| Lin et al. (2026), Pneuma | Aviation prognostics benchmarks rely mainly on simulated degradation or controlled experiments; real public flight logs are limited to small general-aviation fleets. Releases real airline bleed-air system data for four aircraft types. Not engine gas-path data. | Abstract, introduction, §2.2 |
| Fink et al. (2020) | Fleet variability is the main difficulty in fleet PHM; transfer from simulation to real systems is listed as an open direction. | FULL TEXT (targeted §5.2, §6) |
| Fink et al. (2026) | Review section on the simulation-to-real gap; says "Even high-fidelity simulations cannot perfectly capture real-world variability". General statement, no engine measurement. | FULL TEXT (targeted §3.2, conclusions) |
| Shamim et al. (2026) | Train/test splitting of sliding windows can inflate or collapse reported scores on C-MAPSS and two other datasets. Preprint. | ABSTRACT ONLY |
| Cheng and Miao (2026) | N-CMAPSS's realism reduces evaluation control: many preprocessing choices make results hard to compare. | Abstract and targeted scan |
| Su and Lee (2024) | Review of PHM data challenges; limits listed are about modality and method reuse, not simulator realism. | FULL TEXT (targeted §4.3) |
| Vollert and Theissler (2021) | Review of machine-learning RUL work on C-MAPSS; lists challenges such as interpretability, uncertainty and domain adaptation. | ABSTRACT ONLY |
| Eker, Camci, Jennions (2012) | Examines published prognostic datasets for suitability. | ABSTRACT ONLY |

**What is missing from the critiques.** Every critique found is about degradation realism, label design, evaluation protocol or transferability in general terms. None measures the simulator's healthy-engine sensor behaviour against recordings. That gap is the opening for the paper.

---

## 3. Sim-to-real evidence in engine PHM

**Train on simulated turbofan data, test on real engine data.** No study was found that trains on C-MAPSS or N-CMAPSS and reports a measured gap on real engine data. (Budget-limited search; treat as "not found", not "does not exist".) The domain-adaptation review by Wang et al. (2025; targeted scan) covers transfers between simulated subsets; its "real-world case studies" section describes applications in general terms and the scan found no measured sim-to-real result.

**Model-based work that met real engine data.**

- Volponi (2008), eSTORM, NASA/CR-2008-215272. FULL TEXT (targeted §1, §2.2, §2.4). A physics-based on-board model is assumed to match the monitored engine, but "this assumption is seldom satisfied due to engine-to-engine variation", model simplicity and unrecorded configuration changes. On PW6000 flight data, the report finds a steady-state mismatch between engine and model that it calls considerable; residuals at a stable cruise point vary by a couple of percent and have non-zero means. A simulated example shows tuners wandering by up to ±10 % to absorb mismatch. The remedy is a hybrid model: physics plus a neural network trained on the residuals.
- Simon and Rinehart (2015) and Rinehart and Simon (2014): see 1.7. An unmatched generic model was unusable for anomaly detection on real engine test data until re-trimmed.
- Borguet (2012 thesis; keyword scan only) also proposes a hybrid model to handle modelling errors in gas-path estimation.

**Learned or synthetic-fault work on real flight data.**

- Weiss, Staudacher, Mathes (2022b). FULL TEXT (targeted §2.3, §3.1). Uses the same NASA sample flight data (35 aircraft, three years; gas-path channels N1, N2, EGT, fuel flow). Because measurements vary with production scatter and degradation, "only data of an individual engine serial number were extracted": 300 consecutive flights, 100 for training and validation, 200 for test. A dilated-convolution network maps corrected N1, Mach, inlet correction factors, bleed, pack and anti-ice settings and flight phase to corrected N2, EGT and fuel flow. Test errors (their Table 3, headed mean squared error but given in K and %): EGT 3.8 K in climb, 5.1 K in cruise, 9.6 K in descent; N2 0.16 % to 0.80 %; fuel flow 0.78 % to 2.55 %. Descent is worst, attributed to controller hysteresis; anti-ice states that are rare in training are predicted poorly. Faults are synthetic deviations superimposed on the real measurements.
- Weiss et al. (2022a): synthetic data from an NPSS model driven by the recorded flight profiles, plus a proof-of-concept of the steady-state filter on real measurements.
- Zaidan et al. (2015, 2016; ABSTRACT ONLY) and Zaidan's thesis (2014; table of contents and introduction scanned): Bayesian hierarchical prognostics on real in-service turbine gas temperature margin data from a civil engine fleet, built to handle a heterogeneous fleet.
- Lacaille and Langhendries (2022; scanned): Safran, real in-service snapshot data from 32 engines, corrosion risk.
- Kefalas et al. (2022; abstract and data section): symbolic regression of EGT on real continuous engine data from four flights of one airline.

**PHM Society data challenges.**

| Year | Subject | Real or simulated | Source |
|---|---|---|---|
| 2008 | Turbofan RUL | Simulated (C-MAPSS) | Saxena et al. 2008 |
| 2021 | Turbofan RUL | Simulated (N-CMAPSS) | Challenge document |
| 2024 (North America) | Helicopter turbine engine torque margin, seven engines of one make and model, four for training, three held out | Measured data according to participant papers (Han et al. 2024; Romano et al. 2024). The challenge page does not say "real" or "simulated". Algorithms had to generalise to engines not seen in training. | Challenge page read; two participant papers scanned |
| 2025 (North America) | Commercial jet engine maintenance events | Simulated (AGTF30) per Mauthe et al. (2026); the page does not say | Challenge page read |

**Gap figures available from neighbouring work.**

- Jarry et al. (2024; abstract): a fuel-flow network has below 1 % error on aircraft types seen in training and 2 % to 10 % on unseen but similar types.
- Lin et al. (2026): on real airline data even strong current models struggle with subtle faults.

---

## 4. Unit-to-unit variability in real fleets

### 4.1 Published magnitudes found

| Quantity | Magnitude | Kind of evidence | Source and depth |
|---|---|---|---|
| Initial component wear from manufacturing and assembly (flow, efficiency) | Bounded at 1 %; examples -0.18 % to -1.01 % | Modelling assumption taken from a NASA report | Saxena et al. 2008 Table 3, citing Chatterjee and Litt 2003 (SECONDARY MENTION for the latter) |
| Wear after 3,000 cycles | -0.54 % to -2.63 % efficiency; flow changes up to about 2 % | Same | Same |
| Sensor noise, one standard deviation as % of reading | Fan speed 0.25, core speed 0.17, T48 0.50, fuel flow 0.60, Ps30 0.20 | Benchmark assumption | Simon 2010 (ProDiMES) Table 1; FULL TEXT (targeted §2.1, Table 1) |
| Engine-to-model residuals on a real engine in stable cruise | A couple of percent, with non-zero means | Measured, PW6000, one flight; axis values removed as proprietary | Volponi 2008 §2.4 |
| EGT margin, new 24,000 lb class engine | About 100 °C initial; 10 to 15 °C lost in the first 1,000 cycles, then 4 to 5 °C per 1,000 cycles; a wash can recover up to 15 °C and 1.2 % fuel | Industry primer, illustrative figures | Ackert (2011); FULL TEXT (targeted §5.4, §8.1) |
| Fuel flow, same aircraft type, nine airframes of different age | Nominal model underestimates fleet fuel by 4.8 %; ageing effect up to about 6 % at 20 years; mean absolute error about 100 kg/h for the nominal model, about 45 kg/h for a fleet-trained network | Measured on airline recorder data | Jarry et al. 2025; FULL TEXT (targeted §II, §V) |
| Per-aircraft tuning of thrust and fuel coefficients | Fuel error falls from about 3 % to under 1 % | Measured | Uzun et al., SECONDARY MENTION in Jarry et al. 2025 |
| Same-engine learned model on the NASA sample flight data | EGT 4 to 10 K, N2 below 1 %, fuel flow 1 % to 2.5 % on held-out flights | Measured; this is a within-unit floor, not a between-unit spread | Weiss et al. 2022b Table 3 |
| Production scatter in pass-off tests | A feature-based model explained over 90 % of measured scatter; absolute values not published | Measured against proprietary delivery-test data | Spieler et al. 2006 (German conference paper; FULL TEXT, targeted); Spieler et al. 2008 (ABSTRACT ONLY) |

**What was not found:** an openly published table of between-engine or between-aircraft spread for N1, N2, EGT and fuel flow at matched conditions on a real fleet. The numbers above are either modelling assumptions, single-engine observations, or fuel-flow-only. A measured between-tail spread on the 35-tail public set would therefore be new data, not a repeat.

### 4.2 Who treats unit-to-unit variability as real

- Engine makers and NASA diagnostics work treat it as a main cause of model mismatch (Volponi 2008; Simon and Rinehart 2015).
- ProDiMES builds "initial engine-to-engine manufacturing variation" into its simulated fleet and references each engine to a fleet-average model (Simon 2010).
- C-MAPSS40k names engine-to-engine variation as a surge-margin debit it does not model (May et al. 2010).
- Weiss et al. (2022b) restrict training to one engine serial number on the same dataset because of production scatter and degradation, and check nominal behaviour by comparing engines mounted on the same aircraft.
- Hierarchical prognostic models give each engine its own parameters drawn from a fleet prior (Zaidan et al. 2015).
- The 2024 data challenge scores generalisation to unseen engines.

### 4.3 Who uses unit-to-unit variability as a tolerance for judging a simulator

**No engine or PHM source was found that does this.** The nearest practices are:

- flight-simulator qualification, which uses fixed tolerances against one reference data set (section 6);
- diagnostics, which treats unit variation as a nuisance to be tuned away, not as a yardstick;
- a possible precedent outside this area (crash-test dummy biofidelity ranking, which scales dummy-to-specimen deviation by specimen-to-specimen variation) that I could not verify in this session and leave to the validation-methods review.

**Cautions if the paper uses it.**

- Between-aircraft distance on recorder data mixes several things: production scatter, deterioration state, sensor bias, installation and bleed or anti-ice configuration, and route and season mix. Weiss et al. (2022b) show anti-ice state alone moves the outputs outside a learned model's ±2σ band. The tolerance should be computed at matched conditions or these factors should be reported.
- A generic model of a different engine type is not expected to fall inside unit-to-unit spread without matching. A propulsion reviewer will read a failure against this bar as "the model was not matched", not as "physics-based models fail".

---

## 5. Data-driven engine models learned from recorder data

### 5.1 What exists

| Source | Data | Inputs to outputs | Evaluation | Accuracy | Depth |
|---|---|---|---|---|---|
| Ma, Wu, Zheng, Gou (2023) | Airline recorder data at 4 Hz, 46 flights of 1.5 to 2 h, 40 train and 6 test; one data source, split by flight; data not public | Altitude, Mach, ambient temperature, lever angle, optionally fuel flow, N1, N2 to EGT | Trained one-step-ahead (series-parallel), tested in free run (parallel) | Normalised RMSE 0.033 for the hybrid; with the four exogenous inputs alone 0.224 ± 0.143, against 0.047 when fuel flow and N1 are also inputs | FULL TEXT (targeted §2 to §4) |
| Weiss, Staudacher, Mathes (2022b) | NASA sample flight data, one engine serial number, 300 flights | Corrected N1, Mach, inlet factors, bleed and anti-ice settings, flight phase to N2, EGT, fuel flow | Direct sequence-to-output mapping with dilated convolutions; later flights of the same engine as test | EGT 4 to 10 K, N2 under 1 %, fuel flow 1 % to 2.5 % | FULL TEXT (targeted) |
| Hong, Wang, Chen, Lu, Xiao (2025) | Flight-test data of one engine type; available on request | Lever angle, altitude, temperature, Mach to N1, N2, EGT | Steady-state model plus NARX dynamic correction plus Kalman filter; judged against the flight-simulator tolerance | Response-time errors under 5 % against a ±10 % limit | FULL TEXT (targeted abstract, §1, §4) |
| Liu, Zhou, Song, Chen, Wu (2024) | Airline recorder data, 4 Hz down-sampled to 1 Hz; not public | Seven flight and gas-path parameters to EGT | Transformer forecasting | Not extracted | FULL TEXT (data section only) |
| Kefalas et al. (2022) | Four flights of continuous engine data, one airline | Symbolic regression for EGT | Small sample | Not extracted | Abstract and data section |
| Jarry et al. (2024, 2025) | Airline recorder data, A320 family and 101 types | Flight state to fuel flow | Held-out aircraft types; age as input | See sections 3 and 4 | Abstract; targeted |
| Asgari et al. (2016); Bahlawan et al. (2018) | Industrial gas turbine start-ups, field data | NARX simulation models | Not read | Not read | METADATA ONLY |

### 5.2 How accuracy is usually judged, and why it matters

- **One-step-ahead against free run.** Ma et al. (2023) state the distinction most clearly: models trained one-step-ahead predict well in that mode, but "significant testing errors still arise under the parallel mode", worst at sudden changes of operating condition, because errors feed back. One-step-ahead scores on 4 Hz data are close to a persistence forecast and say little about a simulator. The system-identification literature makes the same point and offers training on simulation error (Forgione and Piga 2020; Beintema et al. 2021; Ribeiro et al. 2020, METADATA ONLY).
- **Same engine against held-out engine.** Every engine-channel study found splits by flight within one engine or one data source. None tests on a held-out engine or tail. Only the fuel-flow studies hold out aircraft or types.
- **Which inputs.** Most models take N1 or fuel flow as an input. That turns the task into a map from one measured engine state to the others and removes the control law from the problem. With lever angle and flight condition only, Ma et al. (2023) report roughly five times the error.

### 5.3 A fair learned baseline for an input-driven four-channel simulation

Requirements that follow from 5.2:
1. inputs limited to what the physics model gets (lever angle, altitude, Mach, total air temperature; plus bleed and anti-ice discretes only if the physics model also gets them);
2. all four channels predicted jointly in free run over whole flights;
3. training on a multi-step or simulation-error criterion;
4. two test sets: later flights of training tails, and tails never seen in training;
5. scored with the same behavioural tests and the same real-versus-real bar as the physics model.

**Shortlist.**

1. **Neural state-space model trained on simulation error, with an encoder for the initial state (SUBNET).** Beintema, Tóth, Schoukens (2021), arXiv 2012.07697 (ABSTRACT ONLY). Code: github.com/GerbenBeintema/deepSI (repository page read; licence not checked). Built for exactly the input-driven free-run setting.
2. **Neural state-space or input-output model with multi-step simulation-error fitting, optionally with physics structure kept.** Forgione and Piga (2020), arXiv 1911.13034 (ABSTRACT ONLY). Code: github.com/forgi86/sysid-neural-structures-fitting, MIT licence (repository page read). Doubles as the hybrid baseline: the same code fits a network around a known model structure.
3. **Temporal convolutional network mapping the input history to the four outputs,** the form Weiss et al. (2022b) used on this dataset. Bai, Kolter, Koltun (2018), arXiv 1803.01271 (ABSTRACT ONLY). Code: github.com/locuslab/TCN, MIT licence (existence and licence confirmed).

An engine-specific reference point with the same input set is the attention-LSTM NARX of Ma et al. (2023); no public code was found for it.

A hybrid "physics plus learned residual" baseline has the strongest engine pedigree (Volponi 2008; Simon and Rinehart 2015; Arias Chao et al. 2022, evaluated on synthetic data only). No public engine-specific code was found.

---

## 6. How engine models are validated in practice, and what a competent baseline contains

### 6.1 Tolerances with regulatory standing

- **Flight simulator qualification, 14 CFR Part 60, Appendix A, Table A2A, tests 1.f.1 and 1.f.2** (FULL TEXT, targeted). Engine acceleration (idle to go-around power) and deceleration (take-off power to idle) must match the reference data within "±10% Ti or ±0.25 s" and ±10 % Tt or ±0.25 s, where Ti and Tt are response times defined in Appendix F. The tolerance is on the timing of one critical engine parameter in two step manoeuvres. It is not a tolerance on steady-state level, cross-channel structure or whole-flight behaviour.
- Hong et al. (2025) apply this ±10 % or 0.25 s criterion to accept a learned dynamic correction; this shows the criterion in use outside training-device approval.
- **Engine certification, 14 CFR 33.73(b)** (regulation text read): thrust must rise from flight idle to 95 % of rated take-off thrust "in not over 5 seconds". C-MAPSS40k tunes its acceleration schedule to this (May et al. 2010 §2.2).
- **SAE documents** AS681 (steady-state and transient model presentation), ARP1257 (transient presentation), ARP4148 (real-time models), AIR4548 (real-time modelling methods): titles and existence confirmed only. I could not read their scope statements, so I cannot say whether any sets numeric accuracy limits. ICAO Doc 9625 and the EASA simulator standard were not checked.

### 6.2 Model matching and tracking

- Standard practice is a "matched" model: a component-level model whose maps and schedules are adjusted until it reproduces test-cell or flight data for the specific engine type, then per-engine tuners (tracking filters) absorb what remains (Volponi 2008 §1; Simon and Rinehart 2015).
- Generic maps do not match a real engine without modification: Balaghi Enalou and Bozhko (2019; targeted scan) had to modify compressor maps and efficiencies to match a CFM56-3 correlation test report.
- Tuners hide mismatch as well as track health: when the model is wrong they take whatever values close the residuals and stop meaning anything physical (Volponi 2008 §1), which is why hybrid models were introduced.
- Open models are checked against other models, not engines: AGTF30 against concept-engine cycle data (Chapman and Litt 2017, ABSTRACT ONLY); the Zenodo AGTF30 dataset against MATLAB to 1e-6.

### 6.3 What a propulsion engineer would call a competent baseline here

For a simulation driven by lever angle and flight condition, the literature read points to these parts.

**Steady state.**
- Component-level cycle model with compressor and turbine maps matched to the engine type (not generic scaled maps left untouched).
- Bleed, power off-take and anti-ice effects, since these move N2, EGT and fuel flow at fixed N1 (Weiss et al. 2022b).
- Corrected-parameter consistency over the flight envelope.

**Control system, in closed loop.**
- Power management: lever angle to N1 (or pressure-ratio) demand as a function of altitude, Mach and temperature. Without it, lever angle does not determine thrust setting.
- Fan-speed or N1 governor with limit regulators (core speed, temperature, burner pressure) and anti-windup logic (Frederick et al. 2007 §1.1).
- Acceleration schedule (core acceleration or Wf/Ps3 limit) and deceleration limit (minimum Wf/Ps3), ground and flight idle schedules (May et al. 2010 §2.2).
- Variable geometry schedules: variable stator vanes on corrected core speed, variable bleed valves on corrected fan speed (Simon 2010 §2.1; Hashmi et al. 2021 for the importance and scarcity of public schedules).

**Dynamics.**
- Shaft inertias.
- Actuator dynamics: fuel-metering valve rate limits, hysteresis and transport delay; vane backlash (May et al. 2010 §2.1.2).
- Thermal effects: heat soak between gas and metal, tip-clearance change, cooling-flow changes, temperature-sensor response (Hashmi et al. 2021 §2.4, summarising Khalid and Hearne 1980, SECONDARY MENTION).
- Sensor dynamics, above all thermocouple lag on EGT. Volponi (2008 §2.2) notes that a model without thermocouple lags leads the recorded temperature in transients.
- Volume dynamics can be dropped at recorder sampling rates (Weiss et al. 2022a §3.4).

**Per-unit terms.**
- Health offsets per engine (flow and efficiency), sensor biases, and a tracking filter or equivalent calibration.

The original C-MAPSS 90K model has the governor, limiters and acceleration and deceleration limiter, but ideal sensors and actuators and no heat-soak model. An open-loop model with none of the control-system parts is below what this literature treats as a baseline. That is consistent with the project's own round-2 lesson on closed-loop governing.

---

## 7. Pre-registration and negative results on simulator realism in PHM

- **Pre-registration.** One general web search for pre-registered or registered-report studies in PHM or predictive maintenance returned nothing relevant. No such study is cited in any paper read. A single search is thin evidence; the defensible statement is "we are not aware of".
- **Negative results that bear on realism.**
  - Simon and Rinehart (2015): an unmatched generic engine model could not separate normal from anomalous real-engine behaviour.
  - Volponi (2008): a production on-board model showed considerable steady-state mismatch on flight data.
  - Ma et al. (2023): a learned model given only the exogenous inputs performed poorly in free run.
  - None of these is framed as a test of benchmark realism and none uses a pre-stated acceptance criterion.
- **Context from machine learning at large.** Kapoor and Narayanan (2023; ABSTRACT ONLY) survey leakage-driven reproducibility failures across 17 fields and 329 papers. PHM is not known to me to be among the fields listed; I did not read the list.

---

## Verdicts on G1 to G4

### G1. The field depends on synthetic turbofan benchmarks whose outputs were never compared with real recordings using a stated acceptance criterion

**Verdict: SUPPORTED BY LITERATURE as a "none found" claim; the word "never" is not provable.**

- Dependence: Ramasso and Saxena (2014) counted 70 papers by 2014; Mauthe et al. (2026) find every public aircraft-engine degradation dataset is simulated; later datasets (PHM 2025, the AGTF30 sets, OpenDeckSMR) are also simulator-only.
- No acceptance criterion: Saxena et al. (2008 §III.B) compare response surfaces qualitatively; Arias Chao et al. (2021 §3.4) check envelope, degradation shape and plausibility bounds.
- Qualification that must be stated: C-MAPSS40k was built to match proprietary flight-test data (no comparison published), and Simon and Rinehart (2015) compared a C-MAPSS40k-derived model with real F117 test data and found large mismatch.

Defensible wording: "The dataset papers report no quantitative comparison of simulated sensor outputs with recorded engine data, and we found none in later work. The one published comparison of a related model with real engine test data reports substantial mismatch."

Overclaiming: "never validated"; "C-MAPSS is unrealistic"; any statement about C-MAPSS40k's private validation; "the field" without the counts above.

### G2. N-CMAPSS took its flight conditions from the same public flight data, so a comparison was possible but not reported

**Verdict: SUPPORTED BY LITERATURE for the facts; "was possible" needs limits.**

- Facts: source is Tail 687 of the NASA DASHlink data (§2.2, ref. [22]); variables taken are altitude, Mach, TRA and T2 above 10,000 ft (Table 4, Fig. 3); no comparison with recorded engine channels is reported (§3.4); §3.3 says no real data were available for noise levels.
- The same pattern recurs: Weiss et al. (2022a) and the 2026 AGTF30 dataset also use these flights as inputs only.
- Limits on "possible": the simulated engine is a 90,000 lb class generic turbofan and the recorded aircraft is a de-identified four-engine regional jet, so only a normalised or structural comparison (corrected parameters, lead-lag, response shape) could have been made, on the overlapping channels N1, N2, EGT and fuel flow. The mapping from recorded lever angle to TRA is not documented.

Defensible wording: "N-CMAPSS drew altitude, Mach number, throttle and inlet temperature from one aircraft of the public set we analyse. The recordings also hold fan speed, core speed, EGT and fuel flow for each engine. The dataset paper reports no comparison with them."

Overclaiming: "the authors could have validated N-CMAPSS and chose not to"; implying an absolute-value comparison was meaningful; saying N-CMAPSS used "the 35-tail set" (it cites one tail).

Not confirmed by me: that DASHlink resource 664 belongs to the same project page as the 35-tail set (the NASA pages would not load). Weiss et al. cite the project as Matthews and Oza (2012), project 85.

### G3. Units of one type differ measurably, and that variability is the natural tolerance for judging a simulator

**Verdict: first half SUPPORTED BY LITERATURE (qualitatively; few open numbers). Second half NOT ESTABLISHED.**

- Supported: Volponi (2008), Simon (2010), May et al. (2010), Spieler et al. (2008), Weiss et al. (2022b), Jarry et al. (2025), Zaidan et al. (2015). See 4.1 and 4.2.
- Not established: no engine or PHM source was found that uses between-unit distance as the acceptance bar for a simulator. Practice uses fixed tolerances against one reference (Part 60) or tunes unit differences away.

Defensible wording: "Engine-to-engine and aircraft-to-aircraft differences are well documented but rarely published as numbers. We measure them on 35 aircraft and propose the between-aircraft distance as a tolerance: a simulator that is further from every real aircraft than real aircraft are from each other cannot be said to behave like one of the fleet."

Overclaiming: "the natural tolerance" or "the standard tolerance" as if established; presenting the between-tail spread as pure production scatter (it includes deterioration, sensor bias, configuration and route mix).

### G4. A physics-based engine model driven open-loop by recorded inputs does not reproduce recorded dynamics within that tolerance

**Verdict: the qualitative finding is SUPPORTED BY LITERATURE and partly ALREADY KNOWN; the quantified test against a real-versus-real bar was NOT found elsewhere.**

- Already known in substance: unmatched physics models mismatch real engines (Volponi 2008; Simon and Rinehart 2015); lever angle and flight condition alone under-determine engine outputs for a learned model (Ma et al. 2023); published models that succeed either prescribe N1 or fuel flow (Weiss et al. 2022a, 2022b) or add a data-fitted dynamic correction (Hong et al. 2025).
- New: a pre-registered, multi-test comparison on public data with a between-aircraft bar.

Defensible wording: "An open-loop grey-box model of the form used for [state it], driven by recorded throttle and flight condition, failed all six tests. This agrees with reports that unmatched models need closed-loop control logic and engine-specific matching before they track real engines."

Overclaiming: "physics-based models cannot reproduce real engine dynamics"; "simulators fail"; any transfer of the result to C-MAPSS or N-CMAPSS, which run closed-loop with a controller and were not tested here. A reviewer will ask for the closed-loop matched model and a learned baseline (5.3) before accepting a general claim.

---

## References

Reading depth is repeated here for convenience.

**Dataset and simulator papers**

1. Saxena, A., Goebel, K., Simon, D., Eklund, N. (2008). Damage propagation modeling for aircraft engine run-to-failure simulation. Int. Conf. on Prognostics and Health Management (PHM 2008). https://ntrs.nasa.gov/citations/20090029214. FULL TEXT (end to end).
2. Frederick, D. K., DeCastro, J. A., Litt, J. S. (2007). User's Guide for the Commercial Modular Aero-Propulsion System Simulation (C-MAPSS). NASA/TM-2007-215026. https://ntrs.nasa.gov/citations/20070034949. FULL TEXT (targeted).
3. Liu, Y., Frederick, D. K., DeCastro, J. A., Litt, J. S., Chan, W. W. (2012). User's Guide for C-MAPSS: Version 2. NASA/TM-2012-217432. https://ntrs.nasa.gov/citations/20120003211. Keyword scan.
4. May, R. D., Csank, J., Lavelle, T. M., Litt, J. S., Guo, T.-H. (2010). A high-fidelity simulation of a generic commercial aircraft engine and controller. NASA/TM-2010-216810 (AIAA 2010-6630). https://ntrs.nasa.gov/citations/20100037767. FULL TEXT (targeted).
5. Arias Chao, M., Kulkarni, C., Goebel, K., Fink, O. (2021). Aircraft engine run-to-failure dataset under real flight conditions for prognostics and diagnostics. Data 6(1), 5. https://doi.org/10.3390/data6010005. FULL TEXT (end to end).
6. PHM Society (2021). 2021 PHM Conference Data Challenge description. https://data.phmsociety.org/wp-content/uploads/sites/9/2021/08/2021_Data_Challenge.pdf. FULL TEXT.
7. Chapman, J. W., Litt, J. S. (2017). Control design for an advanced geared turbofan engine. NASA/TM-2017-219569 (AIAA 2017-4820). https://ntrs.nasa.gov/citations/20170008458. ABSTRACT ONLY.
8. Yasantha, W. D. D., Thibbotuwawa, A., Nielsen, P. (2026). AGTF30 run-to-failure dataset: generation code, v1.1. Zenodo. https://doi.org/10.5281/zenodo.24235139; https://github.com/dasunyasantha-netizen/agtf30-run-to-failure. Record and README read.
9. Leyli-Abadi, M., Thil, L., Razakarivony, S., Doquet, G., Read, J. (2026). A machine learning framework for turbofan health estimation via inverse problem formulation. arXiv:2604.08460. FULL TEXT (targeted).
10. Cheng, P., Miao, Q. (2026). CruiseBench: a real-flight-aligned N-CMAPSS benchmark for engine RUL prediction. arXiv:2607.19380. Abstract and targeted scan.
11. PHM Society. PHM North America 2024 and 2025 conference data challenge pages. https://data.phmsociety.org/phm2024-conference-data-challenge/; https://data.phmsociety.org/phm-north-america-2025-conference-data-challenge/. Pages read.
12. Goebel, K., Qiu, H., Eklund, N., Yan, W. (2007). Modeling propagation of gas path damage. IEEE Aerospace Conference. https://doi.org/10.1109/AERO.2007.352835. METADATA ONLY.

**Critiques and reviews**

13. Ramasso, E., Saxena, A. (2014). Review and analysis of algorithmic approaches developed for prognostics on CMAPSS dataset. Annual Conf. of the PHM Society. https://doi.org/10.36001/phmconf.2014.v6i1.2512. FULL TEXT (targeted).
14. Mauthe, F., Braun, C., Raible, J., Zeiler, P., Huber, M. F. (2026). Overview of publicly available degradation data sets for tasks within prognostics and health management. arXiv:2403.13694v3. FULL TEXT (targeted).
15. Lin, J., Zhang, Y., Zhang, H., et al. (2026). Pneuma: a large-scale real-world time series benchmark for commercial aircraft predictive maintenance. arXiv:2610.37563. Abstract, introduction, §2.2.
16. Fink, O., Wang, Q., Svensén, M., Dersin, P., Lee, W.-J., Ducoffe, M. (2020). Potential, challenges and future directions for deep learning in prognostics and health management applications. Eng. Appl. Artif. Intell. 92, 103678. https://doi.org/10.1016/j.engappai.2020.103678 (arXiv:2005.02144). FULL TEXT (targeted).
17. Fink, O., Nejjar, I., Sharma, V., et al. (2026). From physics to machine learning and back: Part II. Reliab. Eng. Syst. Saf. 274, 112376. https://doi.org/10.1016/j.ress.2026.112376 (arXiv:2509.21207). FULL TEXT (targeted).
18. Su, H., Lee, J. (2024). Machine learning approaches for diagnostics and prognostics of industrial systems using open source data from PHM data challenges: a review. Int. J. Progn. Health Manag. 15(2). https://doi.org/10.36001/ijphm.2024.v15i2.3993. FULL TEXT (targeted).
19. Wang, Y., Ragab, M., Hou, Y., Chen, Z., Wu, M., Li, X. (2025). Deep domain adaptation for turbofan engine remaining useful life prediction: methodologies, evaluation and future trends. arXiv:2510.03604. Targeted scan.
20. Shamim, M. M. R., et al. (2026). Leakage-robust evaluation and data-scale sensitivity of attention-enhanced multi-task learning for joint fault diagnosis and RUL estimation. arXiv:2607.16493. ABSTRACT ONLY.
21. Vollert, S., Theissler, A. (2021). Challenges of machine learning-based RUL prognosis: a review on NASA's C-MAPSS data set. IEEE ETFA 2021. https://doi.org/10.1109/ETFA45728.2021.9613682. ABSTRACT ONLY.
22. Eker, O. F., Camci, F., Jennions, I. K. (2012). Major challenges in prognostics: study on benchmarking prognostics datasets. PHM Society European Conference. https://doi.org/10.36001/phme.2012.v1i1.1409. ABSTRACT ONLY.
23. Kapoor, S., Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804 (arXiv:2207.07048). ABSTRACT ONLY.

**Real engine data, model mismatch, unit-to-unit variation**

24. Simon, D. L., Rinehart, A. W. (2015). A model-based anomaly detection approach for analyzing streaming aircraft engine measurement data. NASA/TM-2015-218454 (ASME GT2014-27172). https://ntrs.nasa.gov/citations/20150000721. FULL TEXT (targeted).
25. Rinehart, A. W., Simon, D. L. (2014). An integrated architecture for aircraft engine performance monitoring and fault diagnostics: engine test results. AIAA Joint Propulsion Conference. https://ntrs.nasa.gov/citations/20140017055. Abstract and introduction.
26. Volponi, A. (2008). Enhanced Self Tuning On-Board Real-Time Model (eSTORM) for aircraft engine performance health tracking. NASA/CR-2008-215272. https://ntrs.nasa.gov/citations/20080032604. FULL TEXT (targeted).
27. Simon, D. L. (2010). Propulsion Diagnostic Method Evaluation Strategy (ProDiMES) user's guide. NASA/TM-2010-215840. https://ntrs.nasa.gov/citations/20100005639. FULL TEXT (targeted).
28. Weiss, M., Staudacher, S., Becchio, D., Keller, C., Mathes, J. (2022a). Steady-state fault detection with full-flight data. Machines 10(2), 140. https://doi.org/10.3390/machines10020140. FULL TEXT (targeted).
29. Weiss, M., Staudacher, S., Mathes, J. (2022b). Uncertainty quantification for full-flight data based engine fault detection with neural networks. Machines 10(10), 846. https://doi.org/10.3390/machines10100846. FULL TEXT (targeted).
30. Spieler, S., Staudacher, S., Fiola, R., Sahm, P., Weißschuh, M. (2008). Probabilistic engine performance scatter and deterioration modeling. J. Eng. Gas Turbines Power 130(4). https://doi.org/10.1115/1.2800351. ABSTRACT ONLY.
31. Spieler, S., Staudacher, S., Fiola, R., Sahm, P. (2006). Merkmalsbasierte Modellierung von Produktionsschwankungen bei Flugzeugtriebwerken. DGLR-2006-159. https://www.fzt.haw-hamburg.de/pers/Scholz/dglr/dlrk2006/pdf/jt2006-159.pdf. FULL TEXT (targeted; in German).
32. Ackert, S. (2011). Engine maintenance concepts for financiers: elements of turbofan shop maintenance costs. Second edition, September 2011. Aircraft Monitor. https://www.aircraftmonitor.com/uploads/1/5/9/9/15993320/engine_mx_concepts_for_financiers___v2.pdf. FULL TEXT (targeted). Industry primer, not peer reviewed.
33. Jarry, G., Dalmau, R., Very, P., Sun, J. (2025). Aircraft fuel flow modelling with ageing effects: from parametric corrections to neural networks. arXiv:2509.15736. FULL TEXT (targeted).
34. Jarry, G., Dalmau, R., Very, P., Sun, J. (2024). On the generalization properties of deep learning for aircraft fuel flow estimation models. arXiv:2410.07717. ABSTRACT ONLY.
35. Zaidan, M. A., Harrison, R. F., Mills, A. R., Fleming, P. J. (2015). Bayesian hierarchical models for aerospace gas turbine engine prognostics. Expert Syst. Appl. 42, 539-553. https://doi.org/10.1016/j.eswa.2014.08.007. ABSTRACT ONLY. Also Zaidan, M. A. (2014), PhD thesis, University of Sheffield, https://etheses.whiterose.ac.uk/id/eprint/5451/ (contents and introduction scanned).
36. Han, P., Liang, Q., Vanem, E., Knutsen, K. E., Zhang, H. (2024). Assessing helicopter turbine engine health: a simple yet robust probabilistic approach. Annual Conf. of the PHM Society. https://papers.phmsociety.org/index.php/phmconf/article/view/4186. Scanned.
37. Romano, T., Siegel, N., Willis, S. T., Henn, W., Seshadri, R. (2024). Estimating the health of helicopter turbine engines by means of regression and classification using a probabilistic neural network. Annual Conf. of the PHM Society. https://papers.phmsociety.org/index.php/phmconf/article/view/4196. Scanned.
38. Lacaille, J., Langhendries, R. (2022). Corrosion risk estimation and cause analysis on turbine stator blades of turbofan engine. Annual Conf. of the PHM Society. https://doi.org/10.36001/phmconf.2022.v14i1.3254. Scanned.
39. Borguet, S. (2012). Variations on the Kalman filter for enhanced performance monitoring of gas turbine engines. PhD thesis, University of Liège. https://orbi.uliege.be/bitstream/2268/120067/1/manuscript.pdf. Keyword scan.
40. Balaghi Enalou, H., Bozhko, S. (2019). Performance improvement of the CFM56-3 aircraft engine by electric power transfer. European Turbomachinery Conference, paper ETC2019-004. https://www.euroturbo.eu/paper/ETC2019-004.pdf. Targeted scan.

**Learned engine models and system identification**

41. Ma, S., Wu, Y., Zheng, H., Gou, L. (2023). A hybrid of NARX and moving average structures for exhaust gas temperature prediction of gas turbine engines. Aerospace 10(6), 496. https://doi.org/10.3390/aerospace10060496. FULL TEXT (targeted).
42. Hong, J., Wang, H., Chen, Z., Lu, J., Xiao, G. (2025). Dynamic modeling of aeroengine rotor speed based on data fusion method. Aerospace 12(4), 322. https://doi.org/10.3390/aerospace12040322. FULL TEXT (targeted).
43. Liu, S., Zhou, N., Song, C., Chen, G., Wu, Y. (2024). Exhaust gas temperature prediction of aero-engine via enhanced scale-aware efficient transformer. Aerospace 11(2), 138. https://doi.org/10.3390/aerospace11020138. Data section only.
44. Kefalas, M., de Santiago Rojo, J., Apostolidis, A., van den Herik, D., van Stein, B., Bäck, T. (2022). Explainable artificial intelligence for exhaust gas temperature of turbofan engines. arXiv:2203.13108. Abstract and data section.
45. Arias Chao, M., Kulkarni, C., Goebel, K., Fink, O. (2022). Fusing physics-based and deep learning models for prognostics. arXiv:2003.00732. Targeted scan (evaluation is on synthetic data).
46. Beintema, G., Tóth, R., Schoukens, M. (2021). Nonlinear state-space identification using deep encoder networks. arXiv:2012.07697. ABSTRACT ONLY. Code: https://github.com/GerbenBeintema/deepSI.
47. Forgione, M., Piga, D. (2020). Model structures and fitting criteria for system identification with neural networks. arXiv:1911.13034. ABSTRACT ONLY. Code: https://github.com/forgi86/sysid-neural-structures-fitting (MIT).
48. Bai, S., Kolter, J. Z., Koltun, V. (2018). An empirical evaluation of generic convolutional and recurrent networks for sequence modeling. arXiv:1803.01271. ABSTRACT ONLY. Code: https://github.com/locuslab/TCN (MIT).
49. Ribeiro, A. H., Tiels, K., Umenberger, J., Schön, T. B., Aguirre, L. A. (2020). On the smoothness of nonlinear system identification. Automatica 121, 109158. https://doi.org/10.1016/j.automatica.2020.109158. METADATA ONLY.
50. Asgari, H., Chen, X., Morini, M., Pinelli, M., Sainudiin, R., Spina, P. R. (2016). NARX models for simulation of the start-up operation of a single-shaft gas turbine. Appl. Therm. Eng. 93, 368-376. https://doi.org/10.1016/j.applthermaleng.2015.09.074. METADATA ONLY.
51. Bahlawan, H., Morini, M., Pinelli, M., Spina, P. R., Venturini, M. (2018). Development of reliable NARX models of gas turbine cold, warm, and hot start-up. J. Eng. Gas Turbines Power. https://doi.org/10.1115/1.4038838. METADATA ONLY (author list beyond the third name not checked).

**Validation standards and transient modelling**

52. US Federal Aviation Administration. 14 CFR Part 60, Appendix A, Attachment 2, Table A2A, tests 1.f.1 and 1.f.2; Appendix F definitions. https://www.faa.gov/sites/faa.gov/files/about/initiatives/nsp/14CFR60_Searchable_Version.pdf. FULL TEXT (targeted).
53. 14 CFR 33.73, Power or thrust response. https://www.law.cornell.edu/cfr/text/14/33.73. Regulation text read.
54. Hashmi, M. B., Lemma, T. A., Ahsan, S., Rahman, S. (2021). Transient behavior in variable geometry industrial gas turbines: a comprehensive overview of pertinent modeling techniques. Entropy 23(2), 250. https://doi.org/10.3390/e23020250. FULL TEXT (targeted §1, §2.4).

---

## Could not access / not verified

**Sources I could not read**

- NASA DASHlink project and resource pages (c3.nasa.gov/dashlink/projects/85/, /resources/664/): would not load. Not confirmed from the source: number of tails, years, de-identification wording, and that resource 664 (Tail 687) belongs to the 35-tail project. The 35 aircraft and three-year figures come from Weiss et al. (2022b).
- Yang, Nikolaidis, Jafari, Pilidis (2024), review of gas turbine transient performance and heat-transfer modelling, Appl. Therm. Eng. 236, 121523: publisher redirect blocked.
- NATO RTO-TR-044, Performance Prediction and Simulation of Gas Turbine Engine Operation: download failed on two hosts.
- SAE AS681, ARP1257, ARP4148, AIR4548: scope pages did not load. Whether any sets numeric accuracy limits is unknown.
- ICAO Doc 9625 and the EASA simulator standard: not checked.
- Airbus, Getting to Grips with Aircraft Performance Monitoring: only document-sharing copies found; per-tail scatter figures not verified.
- Baumann and Klingauf (2020), Modeling of aircraft fuel consumption using machine learning algorithms, CEAS Aeronaut. J. 11, 277-287: publisher login redirect. Whether it uses the NASA sample flight data and how it splits aircraft is not verified.
- Chati and Balakrishnan, recorder-based engine performance and fuel-flow papers (2013 to 2018): not retrieved.
- Vollert and Theissler (2021); Eker et al. (2012); Spieler et al. (2008); Zaidan et al. (2015, 2016): abstracts only.
- Khalid and Hearne (1980) on transient thermal effects; Chatterjee and Litt (2003) on engine wear; Uzun et al. on per-aircraft tuning; Eklund (2006) on synthetic training data for real fault detection: secondary mentions only.
- Florent Forest's 2021 thesis on Safran engine data; Janikovič's Cranfield thesis on transient modelling; the GPPS 2022 paper on module variations in a V2500: downloads failed.
- Kaggle AGTF30 dataset page: content did not load; generation details come from a search summary.
- A 2026 Production & Manufacturing Research paper reported in a search summary as finding synthetic fault data statistically unlike real data: not opened.
- A vendor claim of up to 6 % fuel-burn variation between identical airframes: seen only in a search summary; not used.

**Claims that rest on limited searching**

- "No published comparison of C-MAPSS or N-CMAPSS outputs with recorded engine data": general and index searches only; citing-paper lists for the two dataset papers were not walked.
- "No study trains on C-MAPSS-family data and tests on real engine data with a reported gap": same limitation.
- "No pre-registered PHM study": one search.
- "No engine or PHM source uses unit-to-unit variability as a simulator tolerance": no dedicated search was possible after the budget ran out. The crash-test biofidelity precedent is from memory and unverified.

**Details not extracted**

- Accuracy figures of Liu et al. (2024) and Kefalas et al. (2022).
- Licence of the deepSI repository.
- Whether the PHM 2024 challenge data are flight or test-cell measurements.
- N-CMAPSS: which Tail 687 flights were used, and how lever angle was scaled to TRA (not stated in the paper).
- The N-CMAPSS flight-length classes (many flights over 5 h) look long for a regional jet; not checked against the data.
