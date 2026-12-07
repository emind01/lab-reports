from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/deneme2-16062025.txt"

# Centers read from the curve. Each window isolates one observed extremum.
MAXIMUM_CENTERS = (12.0, 16.5, 21.1, 25.8, 30.6, 35.6, 40.6, 45.6, 50.7)
MINIMUM_CENTERS = (13.7, 18.7, 23.5, 28.2, 33.0, 38.0, 43.0, 48.0, 53.1)
HALF_WIDTH = 0.7
HC_EV_NM = 1239.841984  # Planck constant times speed of light, in eV nm.


def extrema(readings, centers, select_current):
    points = []
    for center in centers:
        window = [(u, i) for u, i in readings if abs(u - center) <= HALF_WIDTH]
        current = select_current(i for _, i in window)
        voltage = mean(u for u, i in window if i == current)
        points.append((voltage, current))
    return points


def spacings(points):
    return [right[0] - left[0] for left, right in zip(points, points[1:])]


def main():
    with RAW.open() as source:
        readings = [
            tuple(map(float, line.replace(",", ".").split()))
            for line in source
            if line[:1].isdigit()
        ]

    maxima = extrema(readings, MAXIMUM_CENTERS, max)
    minima = extrema(readings, MINIMUM_CENTERS, min)
    minimum_gaps = spacings(minima)
    maximum_gaps = spacings(maxima)
    energy = mean(minimum_gaps)
    wavelength = HC_EV_NM / energy

    table = ROOT / "tables/franck_hertz_extrema.tex"
    with table.open("w") as output:
        for index, ((u_max, i_max), (u_min, i_min)) in enumerate(zip(maxima, minima)):
            gap = f"{minimum_gaps[index]:.2f}" if index < len(minimum_gaps) else "--"
            row = f"{index + 1} & {u_max:.2f} & {i_max:.2f} & {u_min:.2f} & {i_min:.2f} & {gap}"
            output.write(row + r" \\" + "\n")

        output.write(r"\bottomrule" + "\n")

    print(f"{len(readings)} readings, {readings[0][0]:.2f} to {readings[-1][0]:.2f} V")
    print(f"First minimum gap: {minimum_gaps[0]:.2f} V")
    print(f"Minima: {energy:.3f} eV; spacing sample SD: {stdev(minimum_gaps):.3f} V")
    print(f"Maxima cross-check: {mean(maximum_gaps):.3f} eV")
    print(f"Wavelength: {wavelength:.2f} nm")

    with plt.rc_context({"font.family": "DejaVu Serif", "font.size": 10}):
        fig, ax = plt.subplots(figsize=(7.1, 2.8), layout="constrained")
        ax.plot(*zip(*readings), color="#333333", linewidth=1.25, label="Data")
        ax.scatter(*zip(*maxima), marker="^", facecolors="black", edgecolors="black",
                   linewidths=0.7, s=42, zorder=3, label="Maxima")
        ax.scatter(*zip(*minima), marker="v", facecolors="white", edgecolors="black",
                   linewidths=0.85, s=42, zorder=3, label="Minima")
        ax.set(xlabel="Voltage (V)", ylabel="Current (nA)",
               xlim=(0, 60), ylim=(-2, 55),
               xticks=range(0, 61, 10), yticks=range(0, 51, 10))
        for spine in ax.spines.values():
            spine.set_color("#555555")
            spine.set_linewidth(0.8)
        ax.tick_params(length=3, color="#555555")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dddddd", linewidth=0.65)
        ax.legend(loc="upper left", ncols=3, frameon=False, fontsize=9)
        fig.savefig(ROOT / "figures/plots/franck_hertz_curve.pdf")
        plt.close(fig)


if __name__ == "__main__":
    main()
