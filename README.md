<div align="center">

# Indistinguishable from *Which* Aircraft?

### Judging synthetic engine telemetry against the difference between real aircraft

Ravi Kumar Tenali · Joel John M · Anitha Potnuri · Abishai K C · Jai Surya R<br>
Saveetha Engineering College, Chennai, India

[**Paper (PDF)**](paper/main.pdf) · [**Supplement**](supplementary/) · [**Errata**](ERRATA.md) · [**Reproduce it**](#reproduce-the-results)

</div>

---

One of these flights was recorded on a real aircraft. The other two were generated.

![One recorded flight and two generated versions of it](assets/fig1_1_trace.png)

By eye they are hard to tell apart. A standard test says both generated versions are fake, with a perfect score. The
trouble is that the same test says *real* flights are fake too, as soon as they come from a second aircraft of the
same type.

**So “indistinguishable from real” has to say which real aircraft.** This repository holds the paper that asks the
question, a test that can answer it, and everything needed to check both.

## The idea

A simulated aircraft is a new aircraft. It should differ from any given real one about as much as another real
aircraft does. We use that difference as the bar:

![Evaluation design: three sets of flights, three measures, one verdict](assets/fig2_2_design.png)

The measure we propose is a battery of nine statistics. Each one looks at a single engine mechanism: do the channels
move together, does fuel flow lead temperature, does the engine respond at the right speed, do the readings obey the
corrected-parameter laws? A failure therefore says *what* is wrong.

## What we found

| Question | Answer |
|---|---|
| Can a classifier separate two **real** aircraft? | Yes. AUC 0.95–1.00, even with sensor offsets and levels removed. |
| Can it separate **one** aircraft from itself, months or years apart? | Often. AUC 0.61–0.94. |
| Were our own earlier realism bars sound? | No. 7–96 % of each was sample-size noise. A cross-validated distance fixes this. |
| Read against the bar, which measures notice 24 sets of injected faults? | Battery 17, train-on-synthetic-test-on-real (TSTR) 1, classifiers 0. |
| Does the battery pass real flights of the same aircraft? | Yes, in the same period and months earlier. |
| Two generators, both with classifier AUC 1.000: any difference? | The physics-based one fails 8 of 9 mechanisms, the neural network 5, and they fail in different places. |

![Verdicts of every measure on real flights and on six graded faults](assets/fig2_4_verdicts.png)

<sub>Rows: real flights, then six kinds of injected fault at four strengths. The battery flags faults and passes
same-aircraft flights. Classifiers read against the bar accept everything; without a bar they reject real flights. This
figure includes the [correction](ERRATA.md) to TSTR.</sub>

> [!IMPORTANT]
> **The paper contains a numerical error that we found afterwards.** TSTR was solved in single precision and came out
> far too low in some draws. Corrected, it flags one of the 24 fault sets where the paper says none. The battery and the
> classifiers are not affected. [ERRATA.md](ERRATA.md) lists every sentence that changes.

## Reproduce the results

No flight recordings are needed: the per-flight statistics behind every result are included.

```bash
git clone https://github.com/Abishai95141/Phalanx-Paper.git && cd Phalanx-Paper
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

| Step | Command | Time | What it shows |
|---|---|---|---|
| 1 | `python reproduce/verify_claims.py` | seconds | 33 numbers quoted in the paper, recomputed from the stored results |
| 2 | `python reproduce/reproduce.py` | about 1 min | the first draws of all experiments, re-run with the original code |
| 3 | `python reproduce/reproduce.py --full` | about 6 min | every draw: 42,060 values |

Times are from a 10-core laptop. On the versions in `requirements.txt`, the battery and classifier values come out
identical to the stored ones. TSTR agrees to rounding.

To start from the raw recordings instead, see [analysis/README.md](analysis/README.md).

## What is in here

| Folder | Contents |
|---|---|
| [`paper/`](paper/) | Manuscript: PDF, Word, LaTeX source, bibliography, figures and the scripts that draw them |
| [`supplementary/`](supplementary/) | **S1** claims and evidence, **S2** analysis plans and deviations, **S3** core code and per-draw data |
| [`ERRATA.md`](ERRATA.md) | Corrections to the paper, sentence by sentence |
| [`reproduce/`](reproduce/) | The two scripts above |
| [`analysis/`](analysis/) | Code and stored results of every experiment (E0, E0c, E2, E3, E4) and both generators |
| [`data/`](data/) | Per-flight statistics: 491 real flights, 24 fault sets, two generators (55 MB) |
| [`plans/`](plans/) | Analysis plans as committed before each result, and the deviation logs |
| [`notes/`](notes/) | Literature notes behind the related-work section |
| [`review1/`](review1/) | College project report and slides based on the paper |

**Where to look first.** Reviewers: [S1](supplementary/S1_Claims_and_Evidence.pdf). To use the method on your own data:
`cv_dist` in [`analysis/paper_e0/src/e0.py`](analysis/paper_e0/src/e0.py) and the statistics in
[`battery.py`](analysis/settling_experiment_round2/src/battery.py).

## Limits

- **One pair of aircraft**, recorded in different years, so aircraft and calendar year cannot be separated.
- **Exploratory.** All flights had been used in earlier development. Plans were committed before results, but in our own
  repository, not a public registry.
- **One part was added late.** The statistic that catches temperature gains was designed after a first run had missed
  them. That result is not a blind test.
- **A pass is not a licence.** It means “as close as another aircraft on these statistics”, not “fit for your use”.

## Data

The recordings are the public NASA DASHlink Sample Flight Data: de-identified flights of regional jets in commercial
service. We use [Tail 687](https://data.nasa.gov/dataset/flight-data-for-tail-687) (2001) and
[Tail 652](https://data.nasa.gov/dataset/flight-data-for-tail-652) (2003 and 2010). The raw files are not copied here. [data/README.md](data/README.md) describes the derived statistics.

## Cite

```bibtex
@unpublished{tenali2026indistinguishable,
  title  = {Indistinguishable from Which Aircraft? Judging Synthetic Engine Telemetry
            Against the Difference Between Real Aircraft},
  author = {Tenali, Ravi Kumar and {Joel John M} and Potnuri, Anitha and {Abishai K C} and {Jai Surya R}},
  year   = {2026},
  note   = {Manuscript}
}
```

## Acknowledgements

We thank NASA Ames Research Center for making the flight data public. An AI assistant (Claude, Anthropic) wrote analysis
code and drafted text under the authors' direction, as the paper states.

No licence has been chosen yet, so all rights are reserved for now.
