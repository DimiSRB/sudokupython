"""Turn the experiments/results.csv into summary tables and plots in report/figures/

Run this after run_experiments.py: python3 experiments/plot_results.py
--> To run this you need pandas and matplotlib: pup install -r requirements.txt
(!) only needed to regenerate the figures, the solver doesn't need extra packages
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg") 
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "report" / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

# load data, one row per run
data = pd.read_csv(Path(__file__).with_name("results.csv"))
data["success"] = data["success"].astype(bool)
data["patience"] = data["patience"].astype(str)

# split into two experiments
grid = data[data["experiment"] == "grid"].copy()
grid["patience"] = pd.to_numeric(grid["patience"]).astype(int)
baseline = data[data["experiment"] == "baseline"]

s_values = sorted(grid["S"].unique())
patience_values = sorted(grid["patience"].unique())
puzzles = sorted(grid["puzzle"].unique())

# Summary table: one row per (puzzle, S, patience)
solved = grid[grid["success"]]
keys = ["puzzle", "S", "patience"]
summary = grid.groupby(keys).agg(runs=("success", "size"), success_rate=("success", "mean"))
# Medians over successful runs only
# Failed runs stop at the iteration cap and show the cap
summary["median_iterations"] = solved.groupby(keys)["iterations"].median()
summary["median_seconds"] = solved.groupby(keys)["seconds"].median()
summary = summary.reset_index()
summary.to_csv(FIGURES / "grid_summary.csv", index=False)

# Same for plain hill climbing per puzzle
baseline_summary = baseline.groupby("puzzle").agg(
    runs=("success", "size"), success_rate=("success", "mean")).reset_index()
baseline_summary.to_csv(FIGURES / "baseline_summary.csv", index=False)

"""Figure 1: heatmaps of success rate (S x patience), 
One panel per puzzle + one that pools all puzzles
"""
fig, axes = plt.subplots(2, 3, figsize=(11, 6.5))
panels = puzzles + ["all puzzles"]
for ax, name in zip(axes.flat, panels):
    part = grid if name == "all puzzles" else grid[grid["puzzle"] == name]
    # table with S as rows, patience as columns mean success as values
    table = part.pivot_table(index="S", columns="patience", values="success", aggfunc="mean")
    image = ax.imshow(table.values, vmin=0, vmax=1, cmap="viridis", aspect="auto")
    ax.set_xticks(range(len(table.columns)), table.columns)
    ax.set_yticks(range(len(table.index)), table.index)
    ax.set_xlabel("patience")
    ax.set_ylabel("S")
    ax.set_title(name)
    # write percentage in every cell
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            value = table.values[i, j]
            ax.text(j, i, f"{value:.0%}", ha="center", va="center",
                    color="white" if value < 0.6 else "black", fontsize=9)
for ax in list(axes.flat)[len(panels):]:
    ax.axis("off")
fig.suptitle("Success rate for every combination of S and patience")
fig.tight_layout()
fig.savefig(FIGURES / "grid_heatmap.png", dpi=200)
plt.close(fig)

def line_plot(vary, lines, title, filename):
    """Success rate pooled over all puzzles with standard error bars
    
    vary: column on the x-axis
    lines: column that gets one line per value
    The dashed gray line is the plain hill-climbing baseline
    """
    fig, ax = plt.subplots(figsize=(6, 4))
    for value in sorted(grid[lines].unique()):
        part = grid[grid[lines] == value]
        stats = part.groupby(vary)["success"].agg(["mean", "size"])
        # standard error of a proportion p measured over n runs: sqrt(p(1-p)/n)
        # shows how uncertain the succesrate is so we do not read meaning into small differences
        error = (stats["mean"] * (1 - stats["mean"]) / stats["size"]) ** 0.5
        ax.errorbar(stats.index.astype(str), stats["mean"], yerr=error,
                    marker="o", capsize=3, label=f"{lines} = {value}")
    ax.axhline(baseline["success"].mean(), color="grey", linestyle="--",
               label="plain hill climbing")
    ax.set_xlabel(vary)
    ax.set_ylabel("success rate (all puzzles)")
    ax.set_ylim(0, 1)
    ax.set_title(title)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=200)
    plt.close(fig)


"""Figures 2 and 3: the two slices through the grid"""
line_plot("patience", "S", "Success rate vs patience, per S", "success_vs_patience.png")
line_plot("S", "patience", "Success rate vs S, per patience", "success_vs_s.png")

"""Figure 4: runtime of successful runs per puzzle"""
fig, ax = plt.subplots(figsize=(6, 4))
solved.boxplot(column="seconds", by="puzzle", ax=ax)
ax.set_title("Runtime of successful runs per puzzle")
plt.suptitle("")
ax.set_ylabel("seconds")
fig.tight_layout()
fig.savefig(FIGURES / "runtime_per_puzzle.png", dpi=200)
plt.close(fig)

"""Printed results for the report"""
# total search time divided by total iterations over all runs
per_iteration = data["seconds"].sum() / data["iterations"].sum() * 1e6
print(f"Average time per iteration: {per_iteration:.1f} microseconds\n")

pooled = grid.pivot_table(index="S", columns="patience", values="success", aggfunc="mean")
print("Success rate over all puzzles (rows S, columns patience):")
print(pooled.round(2).to_string(), "\n")

# for ewach puzzle, the setting with the highest success rate
best = summary.loc[summary.groupby("puzzle")["success_rate"].idxmax()]
print("Best setting per puzzle:")
print(best.to_string(index=False), "\n")
print("Plain hill climbing:")
print(baseline_summary.to_string(index=False))
print(f"\nFigures and summary tables written to {FIGURES}")