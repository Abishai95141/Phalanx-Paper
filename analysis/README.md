# Analysis

The code as it was run, with its stored results. Each `paper_*` folder has a README holding the plan, followed by the results.

| Folder | Paper | Question |
|---|---|---|
| `paper_e0/` | Sect. 5.1 | Does the distance measure difference or sample size? |
| `paper_e2/` | Sect. 5.2 | How far apart are real flights? |
| `paper_e3/` | Sect. 5.3 | Which measures notice faults of known size? Also holds the TSTR correction |
| `paper_e4/` | Sect. 5.4 | What do two generators get wrong? |
| `paper_e0c/` | Sects. 5.1–5.4 | Adds the level part B5 (iii). **Its result files are the final ones for E2 (battery), E3 and E4** |
| `settling_experiment_round2/` | Sect. 4.2, 5.4 | Battery statistics (`battery.py`), grey-box model G1 (`ma_model.py`, `synth.py`) and its fitted parameters |
| `settling_experiment/`, `dashlink_texture/` | Sect. 3 | Flight list, file reader, step detection, recorder model |

The last three folders keep names from earlier development. Only the files that the paper needs are here.

## From the raw recordings

1. Download Tail 687, archive 1 and Tail 652, archive 8 from NASA's catalogue
   ([Tail 687](https://data.nasa.gov/dataset/flight-data-for-tail-687),
   [Tail 652](https://data.nasa.gov/dataset/flight-data-for-tail-652)). The files sit on the DASHlink server
   (c3.nasa.gov), which did not answer when we last tried in December 2026.
   Our copy of `Tail_687_1.zip` has SHA-256 `8a8b3f60e53e08fd085edb89ce7266a4c0b745831f6f88f5babfaac70f8f04a5`.
2. Extract the `.mat` files. Put those of Tail 687 in `research_sources/datasets/dashlink_tail687/raw/mat/`.
3. Write the paths of the 491 flights in `settling_experiment/results/splits.csv` to a text file, then:

```bash
python analysis/paper_e2/src/build.py flights.txt research_sources/paper_e2                       # statistics, real flights
python analysis/paper_e3/src/e3_build.py candidate_flights.txt research_sources/paper_e3          # faults (cand_half.txt)
python analysis/paper_e4/src/gen.py analysis/paper_e4/results/gru_weights.npz tail652.txt research_sources/paper_e4/G2
python analysis/paper_e2/src/e2.py research_sources/paper_e2 out/e2
python analysis/paper_e3/src/e3.py research_sources/paper_e2 research_sources/paper_e3 out/e3
```

Building the fault sets takes about 50 minutes on 8 cores. `e3.py` and `e4.py` compute TSTR as published, in single
precision. `paper_e3/src/tstr_double.py` gives the corrected values.

This route was not re-tested from a fresh download for this repository. The route from per-flight statistics
(`reproduce/`) was.
