from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

# --- 1. Sabitler (SI Birim Sisteminde) ---
L = 0.0675           # Ampul yarıçapı (m)
h = 6.626e-34        # Planck sabiti (J.s)
m_e = 9.109e-31      # Elektron kütlesi (kg)
e = 1.602e-19        # Elektron yükü (C)

# --- 2. Deneysel Veriler ---
V_kV = np.array([3.5, 4.5, 4.7])
V = V_kV * 1000      # Voltaj (V)

R1_cm = np.array([0.65, 0.60, 0.50])
R2_cm = np.array([1.07, 1.06, 0.87])

# Yarıçapları (cm) Çapa (m) çeviriyoruz (D = 2R)
D1 = 2 * (R1_cm / 100)
D2 = 2 * (R2_cm / 100)

# X ekseni değerleri: 1 / sqrt(V)
x = 1 / np.sqrt(V)

# --- 3. Eğim (Slope) Hesaplama (y = mx + c) ---
# np.polyfit(x, y, 1) bize 1. dereceden doğrunun [eğim, kesişim] değerlerini verir
fit1 = np.polyfit(x, D1, 1)
fit2 = np.polyfit(x, D2, 1)

slope1 = fit1[0]
slope2 = fit2[0]

# --- 4. Eğimden d (Kafes Sabiti) Çıkarımı ---
# d = (2 * L * h) / (slope * sqrt(2 * m_e * e))
constant_factor = (2 * L * h) / np.sqrt(2 * m_e * e)

d1_calc = constant_factor / slope1
d2_calc = constant_factor / slope2

print(f"--- SONUÇLAR ---")
print(f"İç Halka Eğimi (m1): {slope1:.6f}")
print(f"Dış Halka Eğimi (m2): {slope2:.6f}")
print(f"Hesaplanan d1 (İç Halka): {d1_calc * 1e9:.3f} nm (Teorik: 0.213 nm)")
print(f"Hesaplanan d2 (Dış Halka): {d2_calc * 1e9:.3f} nm (Teorik: 0.123 nm)")

# --- 5. Grafiği Çizdirme ---
plt.figure(figsize=(8, 6))

# Veri noktaları
plt.scatter(x, D1, color='blue', label='Inner Ring ($D_1$)')
plt.scatter(x, D2, color='red', label='Outer Ring ($D_2$)')

# Doğrusal regresyon çizgileri
plt.plot(x, np.polyval(fit1, x), 'b--', alpha=0.7, label=f'Fit $D_1$')
plt.plot(x, np.polyval(fit2, x), 'r--', alpha=0.7, label=f'Fit $D_2$')

# Grafik formatlama
plt.xlabel(r'$1/\sqrt{V} \quad (\text{V}^{-1/2})$', fontsize=12)
plt.ylabel(r'Diameter $D \quad (\text{m})$', fontsize=12)
plt.title(r'Diffraction Ring Diameter vs $1/\sqrt{V}$', fontsize=14)
plt.ticklabel_format(style='sci', axis='x', scilimits=(0,0))
plt.legend()
plt.grid(True, linestyle=':', alpha=0.7)

# Grafiği rapor için kaydet
output_path = Path(__file__).resolve().parents[2] / "figures" / "plots" / "diffraction_graph.png"
output_path.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print("\nGrafik 'diffraction_graph.png' adıyla kaydedildi!")

plt.show()