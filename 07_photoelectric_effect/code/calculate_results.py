"""Calculate the photoelectric-effect results and save them as CSV files."""

import csv
from collections import defaultdict
from itertools import combinations
from math import radians, sin
from pathlib import Path
from statistics import linear_regression, mean, stdev

DATA = Path(__file__).resolve().parents[1] / "data"
C = 299_792_458
E = 1.602_176_634e-19
H_REFERENCE = 6.626_070_15e-34
GRATING_SPACING = 1e-3 / 600
SIDES = ("Right", "Left")
# UNC Wilmington, The Mercury Spectrum, Table 1.
HG_REFERENCE_NM = {"Violet": (435.8,), "Green": (546.1,), "Yellow": (577.0, 579.1)}


def calculate_lines(readings):
    lines = {}
    for (side, color), measurements in readings.items():
        angles, potentials = zip(*measurements)
        angle = mean(angles)
        wavelength = GRATING_SPACING * sin(radians(angle))
        voltage = mean(potentials)
        lines[side, color] = {
            "side": side, "color": color, "angle_deg": angle,
            "wavelength_nm": wavelength * 1e9, "frequency_Hz": C / wavelength,
            "stopping_potential_V": voltage, "maximum_kinetic_energy_eV": voltage,
            "maximum_kinetic_energy_J": E * voltage,
        }
    return lines


def calculate_pairs(lines):
    colors = sorted(
        (color for side, color in lines if side == SIDES[0]),
        key=lambda color: lines[SIDES[0], color]["frequency_Hz"],
        reverse=True,
    )

    def frequency_gap(side, pair):
        first, second = pair
        return lines[side, first]["frequency_Hz"] - lines[side, second]["frequency_Hz"]

    # Rank common pairs by their smaller gap across the two sides.
    pairs = sorted(
        combinations(colors, 2),
        key=lambda pair: min(abs(frequency_gap(side, pair)) for side in SIDES),
        reverse=True,
    )[:4]
    for side in SIDES:
        for first, second in pairs:
            gap = frequency_gap(side, (first, second))
            voltage_difference = (
                lines[side, first]["stopping_potential_V"]
                - lines[side, second]["stopping_potential_V"]
            )
            yield {
                "side": side, "first_color": first, "second_color": second,
                "frequency_difference_Hz": gap, "voltage_difference_V": voltage_difference,
                "planck_constant_J_s": E * voltage_difference / gap,
            }


def summarize(lines, pairs):
    for side in SIDES:
        estimates = [row["planck_constant_J_s"] for row in pairs if row["side"] == side]
        side_lines = [row for row in lines.values() if row["side"] == side]
        slope, intercept = linear_regression(
            [row["frequency_Hz"] for row in side_lines],
            [row["stopping_potential_V"] for row in side_lines],
        )
        pair_mean = mean(estimates)
        fitted_h = E * slope
        yield {
            "side": side, "pair_mean_J_s": pair_mean,
            "pair_sample_sd_J_s": stdev(estimates),
            "pair_percent_error": 100 * abs(pair_mean / H_REFERENCE - 1),
            "fit_slope_V_s": slope, "fit_intercept_V": intercept,
            "fit_planck_constant_J_s": fitted_h,
            "fit_percent_error": 100 * abs(fitted_h / H_REFERENCE - 1),
            "fit_work_function_eV": -intercept,
            "fit_threshold_frequency_Hz": -intercept / slope,
        }


def save_csv(name, rows):
    path = DATA / "processed" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {path.relative_to(DATA.parent)}")


def compare_wavelengths(lines):
    for line in lines.values():
        measured = line["wavelength_nm"]
        references = HG_REFERENCE_NM.get(line["color"], ())
        reference = min(references, key=lambda value: abs(measured - value), default=None)
        yield {
            "side": line["side"], "color": line["color"], "measured_wavelength_nm": measured,
            "reference_wavelength_nm": reference,
            "measured_minus_reference_nm": None if reference is None else measured - reference,
        }


def main():
    readings = defaultdict(list)
    with (DATA / "raw" / "photoelectric_raw_data.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            readings[row["side"], row["color"]].append(
                (float(row["angle_deg"]), float(row["stopping_potential_V"]))
            )

    lines = calculate_lines(readings)
    pairs = list(calculate_pairs(lines))
    summary = list(summarize(lines, pairs))
    save_csv("spectral_lines.csv", list(lines.values()))
    save_csv("pair_estimates.csv", pairs)
    save_csv("analysis_summary.csv", summary)
    save_csv("wavelength_comparison.csv", list(compare_wavelengths(lines)))


if __name__ == "__main__":
    main()
