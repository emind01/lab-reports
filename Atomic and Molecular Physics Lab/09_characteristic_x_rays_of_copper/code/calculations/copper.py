"""Calculate copper line energies and generate the report table using Python 3."""
import csv
from math import radians, sin
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parents[2]
hc = 1239.842  # keV pm
spacing = 201.4  # pm, assumed LiF
with (root / 'data/raw/diffraction.csv').open() as source:
    data = list(csv.DictReader(source))

with (root / 'tables/copper.tex').open('w') as table:
    for line, column, reference in [('beta', 'theta1_deg', 8.905),
                                    ('alpha', 'theta2_deg', 8.038)]:
        energies = []
        for row in data:
            order = int(row['diffraction_order'])
            angle = float(row[column])
            wavelength = 2 * spacing * sin(radians(angle)) / order
            energy = hc / wavelength
            energies.append(energy)
            print(line, order, angle, wavelength, energy)
        average = mean(energies)
        error = 100 * abs(average - reference) / reference
        print('Mean (keV), error (%)', average, error)
        cells = [rf'$K_\{line}$']
        for row, energy in zip(data, energies):
            cells.extend([row[column], f'{energy:.3f}'])
        cells.extend([f'{average:.3f}', f'{reference:.3f}', f'{error:.2f}'])
        print(' & '.join(cells), r'\\', file=table)

# Compare the unlabelled angles with predictions from the manual.
from math import asin, degrees
with (root / 'tables/angles.tex').open('w') as table:
    for row in data:
        n = int(row['diffraction_order'])
        for line, column, energy in [('beta', 'theta1_deg', 8.905),
                                     ('alpha', 'theta2_deg', 8.038)]:
            expected = [degrees(asin(n * hc / (2 * d * energy))) for d in (spacing, 329.0)]
            print(n, rf'& $K_\{line}$ &', row[column],
                  f'& {expected[0]:.2f} & {expected[1]:.2f}', r'\\', file=table)
