"""Turn experiments/results.csv into summary tables and plots in report/figures/.

Usage (from the repo root):  python3 experiments/plot_results.py
Needs: pandas, matplotlib  (pip install pandas matplotlib)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg") 
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "report" / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

data = pd.read_csv(Path(__file__).with_name("results.csv"))
data["success"] = data["success"].astype(bool)


def summarise(frame, group_columns):
    """Success rate plus time/iteration statistics per setting."""
    solved = frame[frame["success"]]
    summary = frame.groupby(group_columns).agg(
        runs=("success", "size"),
        success_rate=("success", "mean"),
    )
    # Median over successful runs only (failed runs all hit the iteration cap).
    summary["median_iterations"] = solved.groupby(group_columns)["iterations"].median()
    summary["median_seconds"] = solved.groupby(group_columns)["seconds"].median()
    return summary.reset_index()


def line_plot(summary, x_column, y_column, title, ylabel, filename, log_x=False):
    """One line per puzzle."""
    fig, ax = plt.subplots(figsize=(6, 4))
    for puzzle, part in summary.groupby("puzzle"):
        ax.plot(part[x_column].astype(str), part[y_column], marker="o", label=puzzle)
    ax.set_title(title)
    ax.set_xlabel(x_column)
    ax.set_ylabel(ylabel)
    ax.legend(title="puzzle")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=200)
    plt.close(fig)


# --- Experiment 1: effect of S -------------------------------------------------
s_data = data[data["experiment"] == "s_sweep"]
s_summary = summarise(s_data, ["puzzle", "S"])
s_summary.to_csv(FIGURES / "s_sweep_summary.csv", index=False)
line_plot(s_summary, "S", "success_rate", "Success rate vs S (patience 3)",
          "success rate", "s_sweep_success.png")
line_plot(s_summary, "S", "median_iterations", "Median iterations vs S (solved runs)",
          "median iterations", "s_sweep_iterations.png")

# --- Experiment 2: effect of patience ------------------------------------------
p_data = data[data["experiment"].isin(["patience_sweep", "baseline"])]
p_summary = summarise(p_data, ["puzzle", "patience"])
# Sort patience numerically, with "inf" (plain hill climbing) last.
p_summary["patience"] = p_summary["patience"].astype(str).str.replace(r"\.0$", "", regex=True)
p_summary["sort_key"] = p_summary["patience"].map(lambda v: float("inf") if v == "inf" else float(v))
p_summary = p_summary.sort_values(["puzzle", "sort_key"]).drop(columns="sort_key")
p_summary.to_csv(FIGURES / "patience_summary.csv", index=False)
line_plot(p_summary, "patience", "success_rate",
          "Success rate vs patience (S = 2; inf = plain hill climbing)",
          "success rate", "patience_success.png")

# --- Experiment 3: runtime per puzzle at the best-looking setting --------------
fig, ax = plt.subplots(figsize=(6, 4))
best = s_data[s_data["success"]]
best.boxplot(column="seconds", by="puzzle", ax=ax)
ax.set_title("Runtime of successful runs per puzzle (all S values)")
plt.suptitle("")
ax.set_ylabel("seconds")
fig.tight_layout()
fig.savefig(FIGURES / "runtime_per_puzzle.png", dpi=200)
plt.close(fig)

# Time per iteration, for the efficiency section of the report
per_iteration = (data["seconds"].sum() / data["iterations"].sum()) * 1e6
print(f"Average time per iteration: {per_iteration:.1f} microseconds")
print(s_summary.to_string(index=False))
print(p_summary.to_string(index=False))
print(f"Figures and summary tables written to {FIGURES}")