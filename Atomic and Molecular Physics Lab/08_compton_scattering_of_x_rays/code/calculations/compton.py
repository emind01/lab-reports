"""Run with Python, NumPy and Matplotlib to reproduce the report."""
import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[2]
raw = root / 'data/raw'
angle, percent = np.loadtxt(raw/'transmission.csv', delimiter=',', skiprows=1).T
with (raw/'counts.csv').open(newline='') as source:
    counts = {row['measurement']: int(row['counts']) for row in csv.DictReader(source)}
arrangements = {
    'N2': 'No scatterer',
    'N3': 'Plastic only',
    'N4': 'Foil before plastic',
    'N5': 'Foil after plastic',
}
with (root/'tables/counts.tex').open('w') as table:
    for key, description in arrangements.items():
        print(rf'$N_{key[1]}$ & {description} & {counts[key]}\\', file=table)
n3, n4, n5 = (counts[key] for key in ('N3', 'N4', 'N5'))
t = 100*np.array([n4,n5])/n3
s = t*np.sqrt(1/np.array([n4,n5])+1/n3)
diff = t[0]-t[1]
sd = 100*np.sqrt(n4+n5+(n4-n5)**2/n3)/n3
wave = 402.8*np.sin(np.radians(angle))
with (root/'tables/calibration.tex').open('w') as table:
    rows = [f'{a:.1f} & {w:.2f} & {v:.2f}' for a,w,v in zip(angle,wave,percent)]
    for row in zip(*np.split(np.array(rows), 3)):
        print(' & '.join(row) + r'\\', file=table)
print('T (%), sigma, difference and sigma',t,s,diff,sd)
print('Interpolated angle',np.interp(t[1],percent[::-1],angle[::-1]))
for start,end in [(0,21),(0,11)]:
    m,b = np.polyfit(wave[start:end],percent[start:end],1)
    x = (t-b)/m
    shift = -diff/m
    print(end,m,b,x,shift,sd/abs(m),100*(shift/2.426-1))
    if end==21:
        with (root/'tables/scattering.tex').open('w') as table:
            for position, transmission, wavelength in zip(('Before', 'After'), t, x):
                print(rf'{position} & {transmission:.2f} & {wavelength:.2f}\\', file=table)
        fig,ax=plt.subplots(figsize=(5.4,2.65),layout='constrained')
        ax.plot(wave,percent,'o',ms=4,color='#17384c',label='Measured')
        ax.plot(wave,m*wave+b,color='#16766e',label='Linear fit')
        ax.plot([x[0],wave[0]],[t[0],m*wave[0]+b],'--',color='#16766e',label='Extrapolation')
        for i,(u,v) in enumerate(zip(x,t),1):
            ax.plot([45,u,u],[v,v,17],':',color='#a34522')
            ax.plot(u,v,'D',color='#a34522',mfc='white',ms=6)
            ax.text(u+.55,v+1,rf'$T_{i}$ = {v:.2f}%',color='#883216')
        ax.set(xlim=(45,67),ylim=(17,52),xlabel='Wavelength (pm)',ylabel='Transmission (%)')
        ax.grid(axis='y',alpha=.22)
        ax.legend(frameon=False,fontsize=9)
        fig.savefig(root/'figures/plots/transmission.pdf')
