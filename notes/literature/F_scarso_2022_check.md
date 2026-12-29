# F. Check of Scarso et al. 2022 and related Stuttgart (ILA) papers on the NASA DASHlink Sample Flight Data

Date: 2026-11-22. Scope: one prior paper (Scarso et al. 2022, ASME GT2022-80923) plus three related papers from the same group, their citing works and the authors' publication lists for 2019–2026.

Question being checked: does any of these papers compare simulated engine channels (N1, N2, EGT, fuel flow) with the recorded channels of this dataset? Does any use aircraft-to-aircraft or engine-to-engine differences as a reference?

## Verdict for the novelty statement (Q6)

**SAFE WITH CHANGE.**

- In everything readable, nobody compares physics-simulated engine channels with the recorded N1, N2, EGT or fuel flow of this dataset, and nobody uses a difference between real aircraft or engines as an acceptance bar.
- Two qualifications force a wording change:
  1. **A learned model has already been compared with the recorded channels.** Weiss et al. 2022b (FULL TEXT, §3.1, Tables 3–4) trains a neural network on one engine of this dataset. It predicts corrected N2, EGT and fuel flow from corrected N1, flight condition and bleed/anti-ice settings, and reports per-phase errors against the recorded channels of 200 held-out flights. If "simulated" is read to include learned-model output, the first half of the statement is not new. The novelty rests on the real-to-real reference.
  2. **Parallel engines have been used, but only as a screen.** Weiss et al. 2022b (§2.3) compares engines mounted on the same aircraft to make sure the training engine is nominal. That is a real-to-real comparison, but it is not quantified and is not used to judge a model.
- **Remaining risk:** Scarso et al. 2022 itself could not be read; only the abstract is accessible (see below). Its abstract mentions an engine model and an engine-against-engine comparison, but of mission severity, not of channel fidelity.

**Proposed wording:**

> "To our knowledge, no published work judges simulated or learned engine channels (N1, N2, EGT, fuel flow) against the recorded channels of this dataset using the difference between real aircraft as the acceptance bar. Earlier work on these data drove engine performance models with the recorded flight conditions without reporting a comparison with the recorded engine channels (Weiss et al. 2022a; Scarso et al. 2024), or fitted a per-engine learned model and reported its residuals without a real-to-real reference (Weiss et al. 2022b)."

- Keep Scarso et al. 2022 out of the "did not compare" list until its full text has been read.
- If it is cited, say only what its abstract states.

## Sources and reading depth

| # | Source | Reading depth |
|---|---|---|
| S1 | Scarso, S., Staudacher, S., Keller, C., Mathes, J. (2022). "Mission Severity Assessment Based on 1Hz Engine Data". Proc. ASME Turbo Expo 2022, Vol. 10B, paper GT2022-80923, V10BT31A007. DOI 10.1115/gt2022-80923 | ABSTRACT ONLY (Crossref, OpenAlex and Semantic Scholar abstract; plus citation contexts in S2) |
| S2 | Scarso, S., Staudacher, S., Mathes, J., Schwarz, N. (2024). "A model to assess the importance of runway and taxiway particles to aircraft engine compressor deterioration". Frontiers in Mechanical Engineering 10:1420472. DOI 10.3389/fmech.2024.1420472 | FULL TEXT (publisher PDF, all 16 pages) |
| S3 | Weiss, M., Staudacher, S., Becchio, D., Keller, C., Mathes, J. (2022a). "Steady-State Fault Detection with Full-Flight Data". Machines 10(2):140. DOI 10.3390/machines10020140 | FULL TEXT (publisher PDF, all 24 pages) |
| S4 | Weiss, M., Staudacher, S., Mathes, J., Becchio, D., Keller, C. (2022b). "Uncertainty Quantification for Full-Flight Data Based Engine Fault Detection with Neural Networks". Machines 10(10):846. DOI 10.3390/machines10100846 | FULL TEXT (publisher PDF, all 17 pages) |
| S5 | Brandes, T., Scarso, S., Koch, C., Staudacher, S. (2021). "Data-Driven Analysis of Engine Mission Severity Using Non-Dimensional Groups". ASME GT2021-58673. DOI 10.1115/gt2021-58673 | ABSTRACT ONLY |
| S6 | Brandes, T., Koch, C., Staudacher, S. (2021). "Estimation of Aircraft Engine Flight Mission Severity Caused by Erosion". J. Turbomach. 143(11). DOI 10.1115/1.4051000 | ABSTRACT ONLY |
| S7 | Varchev, T., Mathes, J., Koch, C., Staudacher, S. (2024). "Fault Detection on Short-Haul or Highly Dynamic Flights Using Transient Flight Segments". J. Eng. Gas Turbines Power, DOI 10.1115/1.4066251 (conference version GT2024-124026, DOI 10.1115/gt2024-124026) | ABSTRACT ONLY |
| S8 | Varchev, T., Poser, R., Späth, H., Daw, Z., Staudacher, S. (2026). "Data-Driven Approaches for Thermocouple Conduction and Inertia Correction to Improve Engine Digital Twin Modeling". J. Eng. Gas Turbines Power, DOI 10.1115/1.4070876 | ABSTRACT ONLY |
| S9 | Varchev, T., Weiß, M., Staudacher, S., Koch, C. (2022). "Transient Engine Condition Monitoring of Micro Gas Turbines in a Highly Dynamic Setting". ASME GT2022-82377. DOI 10.1115/gt2022-82377 | ABSTRACT ONLY |
| S10 | Klein, M., Staudacher, S., Abu-Taa, K., Schwengler, J. (2022). "Digital Service Twin to Assess Engine Deterioration and Remaining Part Life". ASME GT2022-82113. DOI 10.1115/gt2022-82113 | ABSTRACT ONLY |
| S11 | Jahnke, L., Staudacher, S., Mathes, J., Kaiser, S. (2026). "Coupling CAMS Reanalysis and ADS-B Data for Engine Degradation Modeling". ASME GT2026-177007. DOI 10.1115/gt2026-177007 | ABSTRACT ONLY |
| S12 | Varchev, T., Yuan, Y., Schateikis, T., Staudacher, S. (2026). "Exergy-Anergy Representation of Turbomachine Performance Characteristics". arXiv 2609.19816. DOI 10.48550/arxiv.2609.19816 | ABSTRACT ONLY |
| S13 | Weiss, M. C. (2026). *Engine-Fault Detection with Full-Flight Data*. Dissertation, Universität Stuttgart; Verlag Dr. Hut, Reihe Luftfahrt, 132 pp., ISBN 978-3-8439-5788-5. https://www.dr.hut-verlag.de/9783843957885.html | SECONDARY MENTION (publisher blurb only) |
| S14 | Mathioudakis, K., Aretakis, N., Alexiou, A. (2024). "Determining Steady-State Operation Criteria Using Transient Performance Modelling and Steady-State Diagnostics". Applied Sciences 14(7):2863. DOI 10.3390/app14072863 (cites S3) | FULL TEXT, targeted (§5 data source) |
| S15 | Volponi, A. J., Tang, L. (2016). "Improved Engine Health Monitoring Using Full Flight Data and Companion Engine Information". SAE Int. J. Aerospace 9:91–102. DOI 10.4271/2016-01-2024 | SECONDARY MENTION (cited by S3 and S4) |
| S16 | Babbar, A., Ortiz, E. M., Syrmos, V. L., Arita, M. M. (2009). "Advanced diagnostics and prognostics for engine health monitoring". IEEE Aerospace Conf. DOI 10.1109/AERO.2009.4839657 | SECONDARY MENTION (S4's reference [44] for the parallel-engine check) |
| S17 | Spieler, S., Staudacher, S., Fiola, R., Sahm, P., Weißschuh, M. (2008). "Probabilistic engine performance scatter and deterioration modeling". J. Eng. Gas Turbines Power 130:042507. DOI 10.1115/1.2800351 | SECONDARY MENTION (S4's reference [43] for production scatter) |

**Other citing works seen in OpenAlex**, metadata or abstract only. None indicates use of this dataset:
- Sun et al. 2023, RESS, 10.1016/j.ress.2023.109404: no abstract.
- Ma et al. 2023, Sensors, 10.3390/s23156660: "real-world dataset from a typical type of commercial turbofan engine".
- Duan et al. 2025, RESS, 10.1016/j.ress.2025.111278: no abstract.
- Wang et al. 2026, Int. J. Aerospace Eng., 10.1155/ijae/9020422: ACARS data.
- Kuzmenko and Ostroumov 2026, 10.1007/978-3-032-22372-2_40: no abstract.
- Bian et al. 2024, 10.1109/icici62254.2024.00107: dataset not named.

## Q1–Q3: Scarso et al. 2022 (S1), ABSTRACT ONLY

**Access.**
- OpenAlex marks it closed (no repository full text) and Semantic Scholar marks it CLOSED.
- The ASME Digital Collection landing page sits behind a Cloudflare bot-verification page. This was not bypassed.
- No author copy was found in the Stuttgart repository via search-engine results, and no dissertation by Scarso was found.
- Crossref lists 0 deposited references.

**Q1. Data.**
- The abstract says 1 Hz measurements are taken from NASA's DASHlink dataset, and that a severity classification is run "on a sample of flight missions".
- The abstract does not state tails, number of flights or channels.
- It refers to "a particular aircraft" with engines of highest and lowest operating time.
- Secondary evidence: S2 (§2) says the twin's flight conditions come from DASHlink (Mach, ambient static pressure and temperature, altitude). It cites S1 for the claim that the missions represent CFM56-type engine operation. S2 (§10) is consistent with S1 for missions under 1,000 km.

**Q2. Engine model.**
- Yes, an engine model is used. One-sentence quote, abstract: "Other measurements not directly available in the dataset are synthesized through an engine model."
- S2 (§2) says the twin is "documented in Brandes et al. (2021a); Scarso et al. (2022)":
  - performance synthesis run beforehand into non-dimensional tables, for an engine similar to a CFM56;
  - compressor mean-line model;
  - power setting given as non-dimensional low-pressure spool speed, "commanded by an aircraft model".
- Whether S1 drives the model with recorded N1 or with the aircraft model is not determinable from the abstract.
- **Comparison of model outputs with recorded N1, N2, EGT or fuel flow:** not mentioned in the abstract. Not verifiable.
- The accuracy the abstract reports is that of the severity classification (PCA + SVM), not of the engine model.
- No acceptance criterion is mentioned.

**Q3. Aircraft and engine differences.**
- The abstract says the mean mission severity of the engine with the highest operating time is compared with that of the engine with the lowest operating time on one aircraft.
- That is an engine-against-engine comparison of a derived severity parameter, not of channel fidelity.
- Nothing in the abstract indicates unit-to-unit scatter being quantified or used as a tolerance.

## Q4a: Scarso et al. 2024 (S2), FULL TEXT

**Data (§2, §10).**
- DASHlink missions supply Mach, ambient static pressure, ambient static temperature and altitude.
- §10 uses "a sample of 100 flight missions", all operated by the same aircraft in 2002, between US airports, each under 1,000 km. The tail is not stated.
- Sampling rate is not restated.
- Recorded engine channels are not used.

**Engine model (§2).**
- Fast digital twin: tabulated performance synthesis for an engine "similar to a CFM56", plus a compressor mean-line model.
- Driven by DASHlink flight conditions, with power setting (non-dimensional low-pressure spool speed) commanded by an aircraft model.
- The twin is used to compute erosion severity.
- One quote, §2: "The performance synthesis model represents an engine similar to a CFM56 engine."

**Comparison with recorded channels: none.** The only validations are of the intake-flow and particle models:
- Fig. 4A: intake centreline velocity vs. Secareanu et al. 2005.
- Fig. 4B: ground velocity vs. Colehour & Farquhar 1971.
- Fig. 6: detachment vs. MacManus & Slaby 2015 (CFD).
- §5: ingestion fraction 0.032 vs. 0.087 from CFD.

No engine-channel accuracy or acceptance criterion is given.

**Aircraft and engine differences.** Only installation differences between engine and aircraft types:
- §8 and Table 2: F117/C-17A, CFM56-5A3/A320, CFM56-7B26/B737-700.
- Table 3: two nacelle heights.

There is no unit-to-unit scatter and no tail-to-tail comparison.

## Q4b: Weiss et al. 2022a (S3), FULL TEXT

**Data (§3.4).**
- Input time series come from DASHlink, reference [61] Matthews & Oza 2012, project 85.
- Multi-rate parameters are interpolated to 1 Hz.
- Only complete flights are kept, with engine start-up and shut-down cut off.
- Only flights with at least one hour of cruise are kept; 100 flights in total.
- Tails are not stated.
- One quote, §3.4: "the input time series were derived based on published continuously sampled flight data".

**Engine model (§3.4).**
- NPSS transient model of a two-spool turbofan, 140 kN class, with shaft inertia, heat soakage and tip-clearance effects.
- Driven by Mach, total ambient pressure, total ambient temperature and recorded relative fan speed N1/N1max.
- Model outputs are overlaid with Gaussian white noise plus constant bias (Table 4, from Tang/Volponi) and with OBIDICOTE faults (Table 3).
- §3.4 notes the model "is not calibrated" for start-up and shut-down.

**Comparison with recorded channels: none reported for this dataset.**
- The synthesized N2 and EGT (Tt5) are never compared with recorded DASHlink N2 or EGT.
- §4.1.2 verifies the steady-state filter on three 1 Hz flights of a different, medium-range commercial aircraft.
- §4.3 verifies clustering on operational engine-condition-monitoring snapshot residuals (HPC and LPC faults) from an unnamed source.
- Neither is DASHlink data.
- No accuracy metric or acceptance criterion is given for the engine model.

**Aircraft and engine differences.**
- §3.2.1 mentions only, citing Simon & Litt 2011, that the number of detected steady-state points can differ markedly between engines on the same aircraft because of noise.
- This is not quantified and not used as a tolerance.

## Q4c: Weiss et al. 2022b (S4), FULL TEXT

**Data (§2.3).**
- DASHlink, reference [41]: 35 aircraft over three years, anonymised (no aircraft or engine type).
- Only one engine serial number is used: 300 consecutive complete flights, interpolated to 1 Hz.
- More than 180 parameters; the gas-path channels are only N1, N2, EGT and fuel flow.
- **Which tail or engine position is used is not stated.**

**Production-scatter reasoning (§2.3).**
- One quote: "in flight-measurements vary due to production scatter and different degrees of degradation" (citing Spieler et al. 2008). Hence data of one engine serial number only.
- "Nominal engine performance was ensured by comparing parallel mounted engines" (citing Babbar et al. 2009). The comparison is not quantified.
- §4 repeats the point: the model was trained on one engine to avoid production scatter and to account for degradation.

**Model (§2.1, Table 1).**
- Dilated-CNN feature extractor with Gaussian output heads (mean and standard deviation), plus an out-of-distribution confidence score on controller settings.
- Inputs: θ, δ, N1c, Mach, bleed, pack, engine/tail/wing anti-ice, flight phase.
- Outputs: N2c, EGTc, Wfc.
- This is a learned model, not a physics simulation.
- Fault cases are made by superimposing deltas from "a calibrated aircraft engine model of a regional jet" on the recorded measurements. No calibration detail and no physics-model-versus-recorded comparison is reported.

**Comparison with recorded channels: yes, for the learned model (§3.1).**
- Flights 1–100: training and validation, split 85/15. Flights 101–300: test. 100 models were trained.
- Table 3, per-phase error, labelled "mse" but reported in K and %; it is unclear whether this is MSE, RMSE or mean absolute error. Test values:

| Phase | EGT | N2 | Fuel flow |
|---|---|---|---|
| Climb | 3.76 K | 0.16 % | 0.78 % |
| Cruise | 5.06 K | 0.23 % | 0.98 % |
| Descent | 9.57 K | 0.80 % | 2.55 % |

- Table 4 gives the predicted mean σ: about 3 K EGT in climb and cruise, 6.5 K in descent.
- Full-flight, transient-inclusive evaluation. Descent is worst, attributed to controller-setting hysteresis.
- Figs. 4 and 5: anti-ice on puts EGT measurements at or beyond μ ± 2σ.
- **No real-to-real bar.** Detection thresholds come from a grid search under false-positive limits (Fig. 8, Table 5).

## Q5: Other papers by this group, 2019–2026

The following were checked:
- OpenAlex works lists for Scarso (5 works), Weiß (20, mixed with an unrelated namesake) and Staudacher (67 works, 2019–2026).
- OpenAlex cited-by lists of S1 (1 citing work: S2), S2 (1, unrelated), S3 (15) and S4 (8).
- Semantic Scholar citation contexts for S1.
- Web searches for theses.

No group paper was found that compares simulated engine channels with this dataset's recorded channels.

| Source | What its abstract shows |
|---|---|
| S5 (Brandes, Scarso et al. 2021) | Monte Carlo set of 10,000 synthetic 1 Hz missions; abstract shows no recorded-data comparison |
| S6 | Flight-mission simulation plus non-dimensional engine model; no recorded data in abstract |
| S7 | Transient model residuals on a small helicopter engine on a ground test bed, not this dataset |
| S9 | Simulated residuals on a micro gas turbine |
| S8 | Thermocouple lag and bias correction for digital-twin EGT; data source not stated in abstract |
| S10 | EHM, ADS-B or synthetic flights |
| S11 | ADS-B plus CAMS reanalysis |
| S12 | Map representation only |

S13 is Weiss's 2026 dissertation, which consolidates S3 and S4. Its blurb mentions validation with synthetic and operational flight data. Its content is not openly available; it could contain an extended model-versus-recorded section. Not verified.

Outside the group, S14 (a citing work) uses a scaled European-flight dataset, not DASHlink.

## Conflicts with earlier notes (reported, not resolved)

- **`docs/paper/lit/D_flight_data_and_dashlink.md`, row 5 (Scarso 2024): number of flights given as "Not stated".**
  - The full text §10 states 100 missions, one aircraft, 2002, under 1,000 km.
  - The tail is indeed not stated.
- **`docs/paper/lit/B_engine_phm_benchmarks.md` line 169: S4 errors summarised as "EGT 4 to 10 K, N2 below 1 %, fuel flow 1 % to 2.5 %".**
  - Table 3 test values span 3.76–9.57 K, 0.16–0.80 % and 0.78–2.55 %.
  - The metric is labelled "mse", although its units suggest it is not a squared error.
- **S2 assumes a CFM56-like engine for these missions.**
  - The dataset's engine type is anonymised (S4 §2.3).
  - S2 makes no claim that the recorded engines are CFM56. This agrees with note D.

## Process notes

- MDPI HTML pages refused automated fetches (HTTP 403). The S3, S4 and S14 PDFs were taken from MDPI's own file host (mdpi-res.com). The S2 PDF came from Frontiers.
- An attempt to extract PDF text inside the browser pane was refused by the permission system and was not pursued.
- The Stuttgart OPUS/elib repository and the ASME Digital Collection both present bot-verification pages (Anubis and Cloudflare respectively). They were not used.
- No web archives, shadow libraries or datasets were used.

## Could not access / not verified

- **Scarso et al. 2022 (S1) full text.** Not verified:
  - tails, flight count and channels used;
  - whether recorded N1 or an aircraft model drives the engine model;
  - whether any figure or table compares model N2, EGT or fuel flow with recorded values;
  - how "highest/lowest operating time" engines were identified.
- **Brandes, Scarso et al. 2021 (S5) and Brandes et al. 2021 (S6) full texts.** Abstracts only. Whether either uses DASHlink at all is unconfirmed.
- **Varchev et al. 2026 (S8) full text.** The source of the thermocouple and EGT data is unknown.
- **Weiss 2026 dissertation (S13).** Content not available.
- **Which DASHlink tail and engine position S4 used, and which flights S3 and S2 used.** Not stated in the full texts.
- **Wider literature.** Literature outside this group was only spot-checked: an OpenAlex search for "DASHlink engine" (91 hits, titles scanned) and an OpenAlex full-text search for "dashlink exhaust gas temperature" (14 hits). It was not exhaustively reviewed for this check.
