"""Calculate r, B, and e/m from the measurements extracted from the PNG."""

import csv
from math import pi
from pathlib import Path


MU_0 = 4 * pi * 1e-7
COIL_TURNS = 320
COIL_RADIUS_M = 0.068

INPUT_PATH = Path(__file__).resolve().parents[2] / "data" / "raw" / "measurements.csv"
OUTPUT_PATH = Path(__file__).resolve().parents[2] / "data" / "processed" / "em_ratio_results.csv"


def magnetic_field(current_A: float) -> float:
    """Return the Helmholtz-coil field in tesla."""
    coefficient = (4 / 5) ** 1.5 * MU_0 * COIL_TURNS / COIL_RADIUS_M
    return coefficient * current_A


def calculate_row(row: dict[str, str]) -> dict[str, str]:
    """Calculate radius, magnetic field, and e/m for one measurement."""
    current_A = float(row["current_A"])
    voltage_V = float(row["voltage_kV"]) * 1000
    x_m = (float(row["x2_cm"]) - float(row["x1_cm"])) / 100
    y_m = (float(row["y2_cm"]) - float(row["y1_cm"])) / 100

    if y_m <= 0:
        raise ValueError("The y displacement must be positive")

    radius_m = (x_m**2 + y_m**2) / (2 * y_m)
    field_T = magnetic_field(current_A)
    charge_to_mass_C_per_kg = 2 * voltage_V / (field_T**2 * radius_m**2)

    return {
        **row,
        "x_m": f"{x_m:.9f}",
        "y_m": f"{y_m:.9f}",
        "radius_m": f"{radius_m:.9f}",
        "magnetic_field_T": f"{field_T:.12e}",
        "charge_to_mass_C_per_kg": f"{charge_to_mass_C_per_kg:.12e}",
    }


def main() -> None:
    with INPUT_PATH.open(newline="") as input_file:
        results = [calculate_row(row) for row in csv.DictReader(input_file)]

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    mean_em = sum(float(row["charge_to_mass_C_per_kg"]) for row in results) / len(results)
    print(f"Wrote {len(results)} rows to {OUTPUT_PATH}")
    print(f"Mean e/m = {mean_em:.6e} C/kg")


if __name__ == "__main__":
    main()
