# Vulture whitelist: names that are part of the public API and are exercised by the pytest
# suite, the notebooks, or the Streamlit app (none of which vulture scans), plus framework
# fields vulture cannot see through. Reviewed by hand; regenerate candidates with:
#   uv run vulture src app --min-confidence 60 --make-whitelist
#
# Excluded from ruff via [tool.ruff] extend-exclude, because the entries below reference names
# that are intentionally undefined in this file.

# pydantic Settings fields, read by pydantic at validation time rather than by name in src/.
min_orders_of_magnitude  # src/config.py ApplicabilityConfig
min_distinct_leading_digits  # src/config.py ApplicabilityConfig
fabrication  # src/config.py Settings.fabrication
applicability  # src/config.py Settings.applicability

# DigitTestResult field read by the tests and reported by the app.
significant  # tests/test_fabrication_flagged.py

# Public API exercised by the pytest suite and the notebooks (neither is scanned by vulture).
is_applicable  # tests/test_genuine_conforms.py, tests/test_false_alarm.py
non_applicable_catalog  # tests/test_false_alarm.py, notebooks 04 and 05
z_statistics  # tests/test_diagnostics.py, notebook 03
bars_vs_benford  # notebooks 01, 03, 04
grouped_bars  # notebook 03
