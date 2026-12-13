"""Plot both sides using the outputs of calculate_results.py."""

import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from calculate_results import DATA, SIDES

PLOTS = DATA.parent / "figures" / "plots"
FREQUENCY_SCALE = 1e14


def read_results(name):
    with (DATA / "processed" / name).open(newline="") as source:
        return list(csv.DictReader(source))


def plot_results(lines, summaries):
    fig, ax = plt.subplots(figsize=(6.4, 3.65), layout="constrained")
    for side, color, marker in zip(SIDES, ("#b4472f", "#245a91"), ("o", "s")):
        readings = [row for row in lines if row["side"] == side]
        frequencies = [float(row["frequency_Hz"]) for row in readings]
        summary = summaries[side]
        slope = float(summary["fit_slope_V_s"])
        intercept = float(summary["fit_intercept_V"])
        threshold = float(summary["fit_threshold_frequency_Hz"])
        # The energy in eV is numerically equal to the stopping potential in V.
        ax.plot(
            [threshold / FREQUENCY_SCALE, max(frequencies) / FREQUENCY_SCALE],
            [0, slope * max(frequencies) + intercept],
            color=color, linestyle="--", linewidth=1.3, label=f"{side} fit",
        )
        ax.scatter(
            [frequency / FREQUENCY_SCALE for frequency in frequencies],
            [float(row["stopping_potential_V"]) for row in readings],
            color=color, marker=marker, label=f"{side} readings", zorder=3,
        )
    ax.set(xlabel=r"Light frequency $\nu$ ($10^{14}$ Hz)", ylabel=r"Stopping potential $V_d$ (V)")
    energy_axis = ax.secondary_yaxis("right")
    energy_axis.set_ylabel(r"Maximum kinetic energy $K_{\max}$ (eV)")
    ax.set_xlim(4.4, 7.1)
    ax.set_ylim(-0.15, 5.75)
    ax.set_axisbelow(True)
    ax.grid(alpha=0.25)
    ax.legend(loc="upper left", frameon=False)
    filename = "stopping_potential_vs_frequency.pdf"
    fig.savefig(PLOTS / filename)
    plt.close(fig)
    print(f"Saved figures/plots/{filename}")


if __name__ == "__main__":
    PLOTS.mkdir(parents=True, exist_ok=True)
    plot_results(
        read_results("spectral_lines.csv"),
        {row["side"]: row for row in read_results("analysis_summary.csv")},
    )
