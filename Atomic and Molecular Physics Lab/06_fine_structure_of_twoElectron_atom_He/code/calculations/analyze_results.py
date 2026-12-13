from pathlib import Path
import csv
import math

import matplotlib.pyplot as plt
import numpy as np


BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_CSV = BASE_DIR / "data" / "processed" / "first_order_results.csv"
SUMMARY_CSV = BASE_DIR / "data" / "processed" / "calibration_summary.csv"
PLOT_FILE = BASE_DIR / "figures" / "plots" / "calibration_curve.png"

REFERENCE_WAVELENGTHS = {
    "red": 667.8,
    "yellow": 587.6,
    "green": 504.8,
    "blue": 447.1,
    "purple": 388.9,
}

GRATING_SPACING_NM = 1684.0


def analyze():
    PLOT_FILE.parent.mkdir(parents=True, exist_ok=True)
    rows = []

    with INPUT_CSV.open(newline="", encoding="utf-8") as source:
        for raw in csv.DictReader(source):
            theta0 = float(raw["theta0_deg"])
            theta_left = float(raw["theta_left_deg"])
            theta_right = float(raw["theta_right_deg"])

            theta_left_corrected = abs(theta_left - theta0)
            theta_right_corrected = abs(theta_right - theta0)
            theta_ave = (
                theta_left_corrected + theta_right_corrected
            ) / 2.0
            sin_theta_ave = math.sin(math.radians(theta_ave))
            color = raw["color"].lower()
            reference = REFERENCE_WAVELENGTHS[color]
            wavelength = GRATING_SPACING_NM * sin_theta_ave
            grating_check = reference / sin_theta_ave
            absolute_error = abs(wavelength - reference)
            relative_error = 100.0 * absolute_error / reference

            rows.append(
                {
                    "color": color,
                    "theta0_deg": theta0,
                    "theta_left_deg": theta_left,
                    "theta_right_deg": theta_right,
                    "theta_left_corrected_deg": theta_left_corrected,
                    "theta_right_corrected_deg": theta_right_corrected,
                    "theta_ave_deg": theta_ave,
                    "sin_theta_ave": sin_theta_ave,
                    "reference_nm": reference,
                    "wavelength_nm": wavelength,
                    "grating_check_nm": grating_check,
                    "absolute_error_nm": absolute_error,
                    "relative_error_percent": relative_error,
                }
            )

    with INPUT_CSV.open("w", newline="", encoding="utf-8") as destination:
        fieldnames = [
            "color",
            "theta0_deg",
            "theta_left_deg",
            "theta_right_deg",
            "theta_left_corrected_deg",
            "theta_right_corrected_deg",
            "theta_ave_deg",
            "sin_theta_ave",
            "wavelength_nm",
        ]
        writer = csv.DictWriter(destination, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "color": row["color"],
                    "theta0_deg": f'{row["theta0_deg"]:.1f}',
                    "theta_left_deg": f'{row["theta_left_deg"]:.1f}',
                    "theta_right_deg": f'{row["theta_right_deg"]:.1f}',
                    "theta_left_corrected_deg":
                        f'{row["theta_left_corrected_deg"]:.1f}',
                    "theta_right_corrected_deg":
                        f'{row["theta_right_corrected_deg"]:.1f}',
                    "theta_ave_deg": f'{row["theta_ave_deg"]:.2f}',
                    "sin_theta_ave": f'{row["sin_theta_ave"]:.6f}',
                    "wavelength_nm": f'{row["wavelength_nm"]:.1f}',
                }
            )

    with SUMMARY_CSV.open("w", newline="", encoding="utf-8") as destination:
        fieldnames = list(rows[0].keys())
        writer = csv.DictWriter(destination, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    sin_values = np.array(
        [row["sin_theta_ave"] for row in rows], dtype=float
    )
    reference_wavelengths = np.array(
        [row["reference_nm"] for row in rows], dtype=float
    )

    effective_grating_spacing = (
        np.dot(sin_values, reference_wavelengths)
        / np.dot(sin_values, sin_values)
    )
    mean_grating_spacing = np.mean(
        [row["grating_check_nm"] for row in rows]
    )

    fit_sin = np.linspace(sin_values.min(), sin_values.max(), 200)
    manual_fit_wavelength = GRATING_SPACING_NM * fit_sin
    effective_fit_wavelength = effective_grating_spacing * fit_sin

    markers = {
        "red": "o",
        "yellow": "s",
        "green": "^",
        "blue": "D",
        "purple": "v",
    }

    plt.figure(figsize=(7.2, 4.8))
    for row in rows:
        plt.scatter(
            row["sin_theta_ave"],
            row["reference_nm"],
            marker=markers[row["color"]],
            facecolors="white",
            edgecolors="black",
            s=55,
            zorder=3,
        )
        plt.scatter(
            row["sin_theta_ave"],
            row["wavelength_nm"],
            marker="x",
            color="black",
            s=45,
            zorder=4,
        )
    plt.plot(
        fit_sin,
        manual_fit_wavelength,
        "--",
        color="0.55",
        linewidth=1.5,
        label=rf"Manual $d=1684$ nm",
    )
    plt.plot(
        fit_sin,
        effective_fit_wavelength,
        ":",
        color="black",
        linewidth=1.5,
        label=rf"Zero-intercept fit $d={effective_grating_spacing:.1f}$ nm",
    )
    plt.scatter([], [], marker="o", facecolors="white",
                edgecolors="black", s=55,
                label="Reference wavelength")
    plt.scatter([], [], marker="x", color="black", s=45,
                label="Experimental wavelength")
    plt.xlabel(r"$\sin\theta_{\mathrm{ave}}$")
    plt.ylabel(r"$\lambda$ (nm)")
    plt.title(r"He Spectral Lines: First-Order Calibration")
    plt.grid(alpha=0.3)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(PLOT_FILE, dpi=300)
    plt.close()

    print(
        f"Manual grating spacing: d = {GRATING_SPACING_NM:.1f} nm"
    )
    print(
        f"Mean line spacing: d_mean = {mean_grating_spacing:.1f} nm"
    )
    print(
        "Zero-intercept fit: "
        f"d_fit = {effective_grating_spacing:.1f} nm"
    )
    for row in rows:
        print(
            f"{row['color']:7s}: "
            f"theta_ave={row['theta_ave_deg']:6.2f} deg, "
            f"sin={row['sin_theta_ave']:7.6f}, "
            f"lambda={row['wavelength_nm']:7.1f} nm, "
            f"reference={row['reference_nm']:6.1f} nm, "
            f"error={row['relative_error_percent']:5.1f}%"
        )


if __name__ == "__main__":
    analyze()
