# Benford's Law 101

> Real numbers start with 1 far more often than with 9, and the ones that do not might be lying.

Ask anyone which digit most often sits at the front of a real-world number and they will say the
digits are spread evenly, about 11% each. They are not. In data that spans several orders of
magnitude (revenues, populations, river lengths) the leading digit follows **Benford's law**: 1
leads about 30% of the time, 9 under 5%. The pattern is reliable enough that auditors use
departures from it to flag numbers that may have been invented.

This project builds the leading-digit tests from scratch and runs them as a two-sided **arena** on
data we generate, so the ground truth is known: which numbers are genuine, which were fabricated,
and which honest data was never supposed to follow the law. The result is the honest, measured
story, both halves of it.

![Leading digit of scale-spanning data](outputs/figures/01_uniform_vs_benford.png)

## The idea, both halves

- **Power.** Fabricated numbers come out too uniform, so a simple leading-digit test is a cheap
  fraud **screen** that catches manipulation no eyeball would.
- **Danger.** Assigned numbers (IDs, zip codes), bounded ranges (ages, 1-to-5 ratings), and
  quantities spanning too few magnitudes do **not** follow Benford, so testing them **false-alarms
  on perfectly honest data**.
- **The discipline.** A departure is a screen that says "investigate here", never proof of fraud.
  Before any flag, the pipeline checks that the data even qualifies for a Benford test. A flag on
  data that fails those preconditions is withheld.

Everything is measured against the planted labels rather than asserted, and it all runs on 2 CPUs
with free, open-source tools. No GPU, no API keys, no scraping.

## Quickstart

```bash
make setup       # install uv, sync deps, register the Jupyter kernel
make test        # run the test suite
make arena       # the two-sided scoring, writes outputs/data/arena.json and a figure
make notebooks   # execute notebooks 01-06 in place (each runs in under 2 minutes)
make run         # launch the Streamlit app
make ci          # the full gate: lint, guardrails, tests
```

Everything is driven by [`uv`](https://docs.astral.sh/uv/); never `pip`. Run `make help` for the
full list of targets.

## The two-sided result

`make arena` scores both leading-digit tests against the planted labels. Catch-rate is power on
ledgers that hide fabrication; false-alarm-rate is the danger on honest data that never qualified,
measured ungated (the common mistake) and gated (the fix).

| test | catch (fabrication) | false alarm, ungated | false alarm, gated |
|---|---|---|---|
| first digit | 100% | 100% | 0% |
| first two digits | 88% | 100% | 0% |

The screen catches the planted fabrication; on non-applicable honest data it false-alarms every
time when ungated; and the applicability gate pulls that danger to zero without giving up the catch.

![The applicability gate removes the false alarms](outputs/figures/05_per_category.png)

## Notebooks

Run `make notebooks`, or open them under [`notebooks/`](notebooks/). Each saves its figures to
`outputs/figures/` as PNG and its numbers to `outputs/data/` as JSON.

1. **[The leading digit is not uniform](notebooks/01_the_leading_digit_is_not_uniform.ipynb)** -
   the surprise, confirmed on data we generate.
2. **[Why it happens](notebooks/02_why_it_happens.ipynb)** - scale invariance and logarithms, which
   is also what tells you when the law will not apply.
3. **[Catching fabrication](notebooks/03_catching_fabrication.ipynb)** - plant invented rows and
   watch the screen flag them, including the round-number tell the first-digit test misses.
4. **[When Benford does not apply](notebooks/04_when_benford_does_not_apply.ipynb)** - honest data
   that fails the law because it never met the preconditions.
5. **[The arena](notebooks/05_the_arena.ipynb)** - the showpiece: catch-rate and false-alarm-rate,
   power and danger side by side.
6. **[What to actually do](notebooks/06_what_to_actually_do.ipynb)** - the honest checklist.

## Library

```
src/
  config.py              typed settings loaded from config/settings.yaml
  data/
    genuine.py           scale-spanning quantities that DO follow Benford
    fabricate.py         human-invented / tampered rows with a known fraud label
    non_applicable.py    honest data that does not qualify (assigned, bounded, few magnitudes)
    applicability.py     the precondition gate: does the data even qualify for a Benford test?
  tests/
    expected.py          Benford expected frequencies (first, second, first-two), from scratch
    digit_tests.py       observed digit distributions
    diagnostics.py       chi-square, Nigrini MAD with conformity bands, z-tests, from scratch
  evaluation/
    detection.py         screen a column, with the applicability gate in front of any flag
    comparison.py        the arena (python -m src.evaluation.comparison)
  visualisation.py       one house style, a colourblind-checked palette, PNG and JSON savers
app/streamlit_app.py     digit explorer, fraud lab, applicability check, diagnostic board
```

Built from scratch (the teaching point): the expected frequencies `P(first digit = d) =
log10(1 + 1/d)`, the observed distributions, and the chi-square and mean-absolute-deviation
diagnostics. The first-two-digits test and the MAD conformity bands are the sensitive, robust
choice, and round-number fraud that slips past the first digit is caught by the second.

## Reproducibility and stack

Python 3.11+, managed with `uv`. Core: numpy, scipy, pandas, matplotlib, plotly, streamlit,
pydantic. Optional `benford-py` is used only to cross-check the from-scratch tests. Every generator
is seeded from `config/settings.yaml`, and conformity of genuine data, detection of fabrication,
and false alarms on non-applicable data are all asserted against the planted labels.

The project ships mechanical guardrails: `make conventions` forbids em dashes, enforces uv-only,
checks the notebook naming, and enforces the applicability check in front of any flag; `make
deadcode` runs a reviewed vulture inventory; `make ci` runs lint, guardrails, and tests together.

## Related projects

More hands-on, CPU-only data-science projects, with the same uv / Makefile / ruff / ty / pytest
tooling. Closest in spirit to this one:

- [anomaly_detection_arena](https://github.com/Dima806/anomaly_detection_arena) - head-to-head
  comparison of anomaly-detection algorithms. The general detection lens; this project is the
  digit-level forensic screen.
- [outlier_arena](https://github.com/Dima806/outlier_arena) - six outlier-detection methods on
  datasets with planted anomalies.
- [entity_resolution_arena](https://github.com/Dima806/entity_resolution_arena) - the same
  planted-ground-truth method, applied to matching corrupted records of known entities.
- [metrics_101](https://github.com/Dima806/metrics_101) - the evaluation numbers everyone reports
  and few can defend, the honest-evaluation theme behind "a screen is not proof".
- [threshold_lab](https://github.com/Dima806/threshold_lab) - turning a probability into an action,
  the decision step after a screen fires.
- [hypothesis_testing_arena](https://github.com/Dima806/hypothesis_testing_arena) - six ways to ask
  whether two groups really differ, a sibling of the chi-square test used here.
- [information_theory_101](https://github.com/Dima806/information_theory_101) - entropy,
  cross-entropy, and mutual information; the scale-invariance and logarithm intuition behind
  Benford.
- [model_drift_detector](https://github.com/Dima806/model_drift_detector) - detecting when a live
  model's inputs have drifted.

Part of a wider set of `*_arena` head-to-head comparisons (clustering, dimensionality reduction,
scaling, explainability, distance measures, and more) and `*_101` from-scratch introductions
(embeddings, transformers, sampling, recommenders, causal ML, and more) at
[github.com/Dima806](https://github.com/Dima806).

## References

- Benford, F. (1938). "The Law of Anomalous Numbers." *Proceedings of the American Philosophical Society.*
- Hill, T. P. (1995). "A Statistical Derivation of the Significant-Digit Law." *Statistical Science.*
- Nigrini, M. J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection.* Wiley.

## License

[Apache-2.0](LICENSE).
