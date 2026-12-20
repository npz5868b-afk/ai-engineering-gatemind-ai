"""Rebuild the measured figures and check their plotted values against the CSV."""

import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform

import matplotlib
import matplotlib.figure

import week5_pad_eval as evaluation
import week5_pad_figures as figures


ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "evaluation/week5_evaluation_results.csv"
SUMMARY = ROOT / "evaluation/week5_evaluation_summary.json"
OUTPUT = ROOT / "docs/figures/week5"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    with CSV.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        row["attempted"] = row["attempted"] == "True"
        if row["status"] == "OK":
            row["correct"] = int(row["correct"])
            row["inference_ms"] = float(row["inference_ms"])
            if row["correct"] != int(row["prediction"] == row["ground_truth"]):
                raise ValueError("Correctness flag differs from the recorded prediction")
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    computed = {model: evaluation.metrics([row for row in rows if row["model"] == model])
                for model in evaluation.IDS}
    if computed != summary["models"]:
        raise ValueError("Summary differs from the measured CSV")
    models = [computed[name] for name in evaluation.IDS]
    values = lambda key, factor: [model[key] * factor for model in models]
    errors = [value for key in ("apcer", "bpcer", "acer") for value in values(key, 100)]
    latency = values("median_forward_ms", 1)
    categories = list(evaluation.COUNTS)
    category_values = [model["by_category"][category]["error_rate_scored"] * 100
                       for category in categories for model in models]
    expected = {
        "mini_evaluation.png": [values("correct_over_planned", 100), errors, latency, []],
        "model_comparison.png": [values("accuracy_scored", 100)],
        "error_rates.png": [errors],
        "inference_latency.png": [latency],
        "category_performance.png": [category_values],
    }
    recorded = {}
    original = matplotlib.figure.Figure.savefig

    def checked_savefig(figure, path, *args, **kwargs):
        name = Path(path).name
        observed = [[float(bar.get_height()) for bar in axis.patches] for axis in figure.axes]
        wanted = expected[name]
        if len(observed) != len(wanted):
            raise ValueError("Unexpected number of figure axes")
        for actual, target in zip(observed, wanted, strict=True):
            if len(actual) != len(target) or any(not math.isclose(a, b, abs_tol=1e-9)
                                                for a, b in zip(actual, target, strict=True)):
                raise ValueError("A plotted value differs from the CSV")
        if name == "mini_evaluation.png":
            table = figure.axes[3].tables[0]
            for index, model in enumerate(models, 1):
                for column, category in enumerate(categories):
                    group = model["by_category"][category]
                    target = f"{group['error_rate_scored']:.0%}\nn={group['scored']}"
                    if table[index, column].get_text().get_text() != target:
                        raise ValueError("Category table differs from recorded results")
        recorded[name] = observed
        return original(figure, path, *args, **kwargs)

    before = {"csv": sha(CSV), "summary": sha(SUMMARY)}
    matplotlib.figure.Figure.savefig = checked_savefig
    try:
        figures.mini(SUMMARY, OUTPUT / "mini_evaluation.png")
    finally:
        matplotlib.figure.Figure.savefig = original
    assert set(recorded) == set(expected)
    assert before == {"csv": sha(CSV), "summary": sha(SUMMARY)}
    receipt = {
        "command": "python src/week5_verify_figures.py",
        "generator_cli_equivalent": "python src/week5_pad_figures.py --mini-summary evaluation/week5_evaluation_summary.json --output docs/figures/week5/mini_evaluation.png",
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS",
        "python": platform.python_version(),
        "matplotlib": matplotlib.__version__,
        "inputs": {path.relative_to(ROOT).as_posix(): sha(path) for path in (
            CSV, SUMMARY, ROOT / "src/week5_pad_figures.py", Path(__file__))},
        "outputs": {(OUTPUT / name).relative_to(ROOT).as_posix(): sha(OUTPUT / name) for name in sorted(recorded)},
        "plotted_bar_heights": recorded,
        "checks": ["All summary metrics recomputed from CSV", "Every plotted bar checked",
                   "Combined category table checked", "Input hashes unchanged", "Existing figure code executed"],
    }
    target = ROOT / "evaluation/week5_figure_execution.json"
    target.write_bytes((json.dumps(receipt, indent=2) + "\n").encode("utf-8"))
    print("PASS: regenerated five measured figures and verified every plotted value and category table.")
    print("Recorded command and input/output SHA-256 in", target.relative_to(ROOT))


if __name__ == "__main__":
    main()
