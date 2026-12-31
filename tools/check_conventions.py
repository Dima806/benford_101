"""House and project convention checks.

Mechanical, not prose. Zero findings are required; the script exits non-zero on any finding so
`make conventions` (and therefore `make ci`) fails. Checks:

  - no em dashes anywhere (use '-' or reword);
  - uv-only (no pip-install invocation in code, config, or the Makefile);
  - notebooks are named 01_.. through 06_.. only;
  - benford-applicability-checked: the applicability gate exists and the detection pipeline
    references assert_applicable, so a flag is never raised without a precondition check.

Documentation files (*.md) are exempt from the pip-install check so the rule itself can be
written down; this script is exempt from its own pip-install check for the same reason.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    ".ipynb_checkpoints",
    ".ruff_cache",
    ".mypy_cache",
    ".pytest_cache",
    "outputs",
    ".llm",
}
EM_DASH = "\u2014"
TEXT_SUFFIXES = {".py", ".md", ".toml", ".yaml", ".yml", ".ipynb", ".cfg", ".txt"}
CODE_SUFFIXES = {".py", ".toml", ".yaml", ".yml", ".ipynb", ".sh"}
PIP_INSTALL = re.compile(r"(?<!uv )\bpip[0-9]*\s+install\b")
NOTEBOOK_NAME = re.compile(r"^0[1-6]_[a-z0-9_]+\.ipynb$")


def iter_files() -> list[Path]:
    files: list[Path] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        files.append(path)
    return files


def check_em_dashes(files: list[Path]) -> list[str]:
    findings: list[str] = []
    for path in files:
        if path.suffix not in TEXT_SUFFIXES and path.name != "Makefile":
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), start=1):
            if EM_DASH in line:
                findings.append(
                    f"{path.relative_to(ROOT)}:{lineno}: em dash found; use '-' or reword"
                )
    return findings


def check_uv_only(files: list[Path]) -> list[str]:
    findings: list[str] = []
    this_file = Path(__file__).resolve()
    for path in files:
        if path.resolve() == this_file or path.suffix == ".md":
            continue
        if path.suffix not in CODE_SUFFIXES and path.name != "Makefile":
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), start=1):
            if PIP_INSTALL.search(line):
                findings.append(f"{path.relative_to(ROOT)}:{lineno}: use uv, not a pip install")
    return findings


def check_notebook_names() -> list[str]:
    findings: list[str] = []
    notebook_dir = ROOT / "notebooks"
    if not notebook_dir.exists():
        return findings
    for path in sorted(notebook_dir.glob("*.ipynb")):
        if not NOTEBOOK_NAME.match(path.name):
            findings.append(f"notebooks/{path.name}: notebooks must be named 01_.. through 06_..")
    return findings


def check_applicability_gate() -> list[str]:
    findings: list[str] = []
    gate = ROOT / "src" / "data" / "applicability.py"
    detection = ROOT / "src" / "evaluation" / "detection.py"
    if not gate.exists():
        return ["src/data/applicability.py: the applicability gate is missing"]
    if "def assert_applicable" not in gate.read_text(encoding="utf-8"):
        findings.append("src/data/applicability.py: assert_applicable gate is not defined")
    if not detection.exists():
        findings.append("src/evaluation/detection.py: the detection pipeline is missing")
        return findings
    tree = ast.parse(detection.read_text(encoding="utf-8"))
    referenced = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    if "assert_applicable" not in referenced:
        findings.append(
            "src/evaluation/detection.py: must reference assert_applicable before a flag "
            "(benford-applicability-checked)"
        )
    return findings


def main() -> int:
    files = iter_files()
    findings = (
        check_em_dashes(files)
        + check_uv_only(files)
        + check_notebook_names()
        + check_applicability_gate()
    )
    if findings:
        print(f"check_conventions: {len(findings)} finding(s)")
        for finding in findings:
            print(f"  {finding}")
        return 1
    print("check_conventions: all checks passed (0 findings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
