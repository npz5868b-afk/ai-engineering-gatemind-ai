"""Plot verified aggregate results, with measured mini figures only after scoring."""

import argparse
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
NAMES = ["MobileNetV3\nepoch 23", "Frozen FS-VFM\nepoch 15", "Partial FS-VFM\nepoch 16"]
COLORS = ["#2B6684", "#B26A42", "#527F69"]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def historical(source, output):
    rows = read(source)["models"]
    metrics = ("APCER", "BPCER", "ACER")
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8), sharey=True)
    fig.subplots_adjust(top=.73, bottom=.24, left=.085, right=.985, wspace=.24)
    fig.suptitle("PAD model comparison on historical development data", y=.98, fontsize=16, fontweight="bold")
    fig.text(.5, .84, "50,941 images per model · checkpoint evaluation and selection histories differ",
             ha="center", va="center", color="#374A53", fontsize=10)
    for ax, metric in zip(axes, metrics, strict=True):
        points = [row[metric] * 100 for row in rows]
        bars = ax.bar(range(3), points, color=COLORS, width=.62)
        ax.bar_label(bars, labels=[f"{v:.3f}%" for v in points], fontsize=9, padding=4)
        ax.set_title(metric, fontweight="bold", loc="left")
        ax.set_xticks(range(3), NAMES, fontsize=8)
        ax.set_ylim(0, 1.27)
        ax.grid(axis="y", color="#E0E8ED")
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Error rate (%)")
    fig.text(.085, .045, "Development evidence only. The cohort is excluded from the Topic 5 mini evaluation.",
             fontsize=9, color="#374A53")
    fig.savefig(output, dpi=165, facecolor="white")
    plt.close(fig)


def mini(source, output):
    summary = read(source)
    model_rows = [summary["models"][key] for key in ("mobile23", "frozen15", "partial16")]
    if sum(bool(r["scored"]) for r in model_rows) < 2:
        raise ValueError("Mini-evaluation figures require recorded results from at least two models")
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    fig.suptitle("Topic 5 private mini evaluation", fontweight="bold", fontsize=17)
    for ax, title, keys, labels, factor in (
        (axes[0, 0], "Correct out of planned items (%)", ["correct_over_planned"], ["All planned items"], 100),
        (axes[0, 1], "Error rates among scored items (%)", ["apcer", "bpcer", "acer"], ["APCER", "BPCER", "ACER"], 100),
        (axes[1, 0], "Median successful model forward (ms)", ["median_forward_ms"], ["Forward time"], 1),
    ):
        x = np.arange(len(model_rows))
        width = .72 / len(keys)
        for index, (key, label) in enumerate(zip(keys, labels, strict=True)):
            values = [r[key] * factor if r[key] is not None else np.nan for r in model_rows]
            bars = ax.bar(x + (index - (len(keys) - 1)/2)*width, values, width, label=label, color=COLORS[index])
            ax.bar_label(bars, labels=[f"{v:.1f}" if np.isfinite(v) else "N.V." for v in values], fontsize=8)
        ax.set(title=title, xticks=x, xticklabels=NAMES)
        ax.margins(y=.2)
        if len(keys) > 1:
            ax.legend(frameon=False, fontsize=8)
    ax = axes[1, 1]
    categories = ("bona_fide", "mobile_replay", "display_replay")
    cells = []
    for r in model_rows:
        cells.append([
            (f"{r['by_category'][k]['error_rate_scored']:.0%}" if r["by_category"][k]["scored"] else "N.V.")
            + f"\nn={r['by_category'][k]['scored']}" for k in categories
        ])
    ax.axis("off")
    ax.set_title("Category error and scored support", loc="left")
    table = ax.table(cellText=cells, colLabels=["Bona fide", "Mobile replay", "Display replay"],
                     rowLabels=["Mobile", "Frozen", "Partial"], loc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 3)
    fig.savefig(output, dpi=165, facecolor="white")
    plt.close(fig)
    for filename, title, keys, labels, factor in (
        ("model_comparison.png", "Accuracy on ten external coursework inputs", ["accuracy_scored"], ["Accuracy (%)"], 100),
        ("error_rates.png", "PAD error rates on scored inputs", ["apcer", "bpcer", "acer"], ["APCER (%)", "BPCER (%)", "ACER (%)"], 100),
        ("inference_latency.png", "Median CPU model forward latency", ["median_forward_ms"], ["Median latency (ms)"], 1),
    ):
        fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
        x = np.arange(3)
        width = .72 / len(keys)
        for index, (key, label) in enumerate(zip(keys, labels, strict=True)):
            values = [row[key] * factor if row[key] is not None else np.nan for row in model_rows]
            bars = ax.bar(x+(index-(len(keys)-1)/2)*width, values, width, label=label, color=COLORS[index])
            ax.bar_label(bars, fmt="%.1f", padding=3)
        ax.set(title=title, xticks=x, xticklabels=NAMES, ylabel="Milliseconds" if factor==1 else "Percent")
        ax.set_ylim(0, max(1, max([row[key]*factor for row in model_rows for key in keys if row[key] is not None]))*1.2)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False)
        fig.savefig(output.parent / filename, dpi=165, facecolor="white")
        plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    x = np.arange(3)
    for index, category in enumerate(categories):
        values = [row["by_category"][category]["error_rate_scored"]*100 for row in model_rows]
        bars = ax.bar(x+(index-1)*.24, values, .24, label=category.replace("_", " ")+f" (n={model_rows[0]['by_category'][category]['scored']})", color=COLORS[index])
        ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.set(title="Category error rates and sample supports", xticks=x, xticklabels=NAMES, ylabel="Error rate (%)", ylim=(0,65))
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.savefig(output.parent / "category_performance.png", dpi=165, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mini-summary", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.mini_summary:
        mini(args.mini_summary, args.output)
    else:
        historical(ROOT / "evaluation/week5_historical_evidence.json", args.output)
