# Project: benford_101

Benford's law (the leading-digit law) built as an ARENA on PLANTED data where the
ground truth is known: which numbers are genuine, which were fabricated, and which
honest data was never supposed to follow the law. 6 notebooks, 1 Streamlit app, a
`src/` library. Runs on 2 CPU / 8 GB, no GPU, no keys.

## Thesis (do not drift from this)
- For data spanning several orders of magnitude, the leading digit follows Benford:
  1 leads about 30%, 9 under 5%. It is NOT uniform (about 11.1% each).
- Fabricated numbers come out too UNIFORM, so the leading-digit test is a cheap fraud
  SCREEN that catches manipulation the eye misses.
- BUT assigned / bounded / few-magnitude data does NOT follow Benford, so testing it
  FALSE-ALARMS on perfectly honest data.
- A departure is a SCREEN that says "investigate here", NOT PROOF of fraud. It is
  measured two-sided: catch-rate on fabrication AND false-alarm-rate on non-applicable
  data, scored against the planted labels, never asserted.

Narrative arc across the notebooks:
the leading digit is not uniform -> why it happens -> catching fabrication ->
WHEN BENFORD DOES NOT APPLY -> THE ARENA (showpiece) -> what to actually do.

## Stack
Python >=3.11. Runtime: numpy, scipy, pandas, matplotlib, plotly, streamlit, pydantic,
pydantic-settings, pyyaml. Optional `extra`: benford-py (reference cross-check only, never
a dependency of `src/`). Dev: pytest, pytest-cov, ruff, ty, vulture, jupyter, ipykernel,
nbconvert, nbclient.
All open-source, CPU-only, fits 2 CPU / 8 GB. Data is synthetic-primary with planted
labels; one optional notebook uses public keyless datasets. NO scraping, NO API keys,
NO registration.

## Package manager: uv ONLY
- Install and manage deps with `uv` (`uv sync --all-extras`, `uv add ...`). NEVER `pip install`.
- Run everything through `uv run ...` (tests, linters, notebooks, app, the arena).
- `uv.lock` is committed; keep it in sync after any dependency change.
- The project is a virtual (non-package) uv project: `src` is imported from the repo
  root, not installed. Run module entrypoints from the root, e.g.
  `uv run python -m src.evaluation.comparison`.

## Structure
```
config/settings.yaml       all tunables: seeds, magnitude span, fabrication rate, tamper type, preconditions
src/
  config.py                pydantic-settings model loaded from config/settings.yaml
  data/
    genuine.py             scale-spanning quantities that DO follow Benford (products of positive factors, exponential growth, cross-scale mixtures)
    fabricate.py           human-invented / tampered rows with a KNOWN fraud label (too-uniform digits, threshold-nudging, rounding, duplication)
    non_applicable.py      HONEST data that does NOT qualify (assigned IDs/zip, bounded ratings/ages, too-few magnitudes)
    applicability.py       the precondition GATE: is_applicable / assert_applicable / applicability_report
  tests/                   LIBRARY code (the Benford tests), NOT the pytest suite
    expected.py            Benford expected frequencies, first / second / first-two digit, FROM SCRATCH
    digit_tests.py         observed digit distributions and departures
    diagnostics.py         chi-square, Nigrini MAD + conformity bands, per-digit z-tests, FROM SCRATCH
  evaluation/
    detection.py           evaluate (raw departure) + screen (gated); catch_rate / false_alarm_rate. References assert_applicable
    comparison.py          the arena harness (entrypoint for `make arena`); writes outputs/
  visualisation.py         house style + colourblind-checked palette; save_figure (PNG) and save_json
app/streamlit_app.py       digit explorer, fraud lab, applicability check, diagnostic board (plotly)
notebooks/01..06           see the narrative arc above; each runs in < 2 min; save PNG + JSON to outputs/
tests/                     the pytest suite (repo root), distinct from src/tests/
tools/                     check_conventions.py, vulture_whitelist.py (ruff-excluded)
outputs/figures/           generated figures (PNG), <= 19 total
outputs/data/              generated numbers and text (JSON)
```
Watch the name clash: `src/tests/` is library code (the digit tests); the repo-root
`tests/` is the pytest suite. Do not put pytest files under `src/tests/`.

## Key math (build from scratch; do not import the formula)
- First digit: P(D1 = d) = log10(1 + 1/d) for d in 1..9. d=1 -> 0.301, d=2 -> 0.176,
  ..., d=9 -> 0.046.
- First-two digits: P(D1D2 = d) = log10(1 + 1/d) for d in 10..99. The second-digit law
  is the analogous marginal sum.
- Why it holds: multiplicative, scale-spanning quantities are roughly log-uniform, so
  their leading digits follow Benford. The mechanism is scale invariance, shown in
  notebook 02 as a demonstration, not a formal proof.
- Diagnostics: chi-square goodness-of-fit; Nigrini mean-absolute-deviation (MAD) with its
  conformity bands (close / acceptable / marginal / nonconforming); per-digit z-tests.
  Validate against references and, optionally, against benford-py.
- The first-two-digits test is the SENSITIVE one. Prefer it plus the MAD conformity bands
  over a bare first-digit chi-square. Round-number fraud slips past the first digit but the
  second-digit test catches it (second digit forced to 0).
- FLAG rule (diagnostics.SUSPICIOUS_BANDS): a value is flagged only on a clear (nonconforming)
  MAD band; "marginal" is borderline, reported to investigate but NOT a flag. detection.evaluate
  is the raw departure; detection.screen puts the gate in front and withholds a flag on
  non-applicable data (strict=True raises ApplicabilityError instead).

## PRECONDITIONS (the entire point of the "danger" half)
Benford applies only to data that: spans several orders of magnitude; is NOT assigned
(IDs, zip codes); is NOT bounded (ages, 1-to-5 ratings); is NOT clustered around a few
round values. Violate any one and a departure says NOTHING about honesty.

## Guardrails (mechanical, enforced, not prose)
- `make lint` = ruff format + ruff check --fix + ty check.
- `make deadcode` = vulture INVENTORY only. Review by hand, never auto-delete; genuine
  false positives go in `tools/vulture_whitelist.py`, hand-checked.
- `make conventions` = `tools/check_conventions.py`, each check zero-finding:
  - NO em dashes anywhere (use "-" or reword). This file obeys the rule too.
  - uv-only: no `pip install` in code, docs, or the Makefile.
  - notebooks named 01..06 only.
  - BENFORD-APPLICABILITY-CHECKED: before any fraud flag, the pipeline MUST assert the
    data meets the preconditions (spans magnitudes, not assigned/bounded). A flag raised
    on non-applicable data is rejected.
- `make guardrails` = deadcode + conventions. `make ci` = sync + lint + guardrails + test.

## Testing and acceptance (behaviour, not mocks)
Tests assert REQUIRED BEHAVIOUR against the planted labels, never that a function was
called a certain way:
- the expected Benford frequencies are correct (first digit 1 ~0.301, 9 ~0.046);
- the genuine generator conforms within tolerance;
- the digit tests flag planted fabrication;
- non-applicable honest data triggers a (false) departure;
- chi-square and MAD match references.
WITHHOLD rule: a fraud flag on data that FAILS the applicability check must FAIL the test.
A Benford conclusion reached without a precondition check is unacceptable anywhere: in
`src/`, in tests, in notebooks, and in the app.

## Notebooks
01 the leading digit is not uniform | 02 why it happens | 03 catching fabrication |
04 when Benford does not apply | 05 the arena (showpiece) | 06 what to actually do.
Each must run in < 2 min on 2 CPU. `make notebooks` executes all of them via nbconvert
with a 120s per-cell timeout.

## Common commands
`make setup` first-time (installs uv, `uv sync --all-extras`, registers the kernel) |
`make arena` the two-sided comparison | `make test` | `make lint` | `make guardrails` |
`make notebooks` | `make run` Streamlit | `make ci` full gate | `make dev` fast lint+test.

## Working style
- Caveman mode: ON. Code-first, minimal prose. State what changed, show the diff, move on.
- `/compact` at notebook boundaries.
- Reach for numpy / scipy / pandas; do not hand-roll what they already do. The ONE
  deliberate exception is the Benford expected frequencies and the diagnostics, which are
  built from scratch on purpose, because that is the teaching point.
- Frame everything as a SCREEN, never as PROOF of fraud. No surveillance or accusation
  framing. Synthetic or public keyless data only.
- Seed every generator; demonstrations and assertions must be reproducible.
