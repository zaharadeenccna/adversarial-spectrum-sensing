"""Figures 1 and 3 from the per-seed results.  Usage: python figures/make_curves.py results figures/output"""
import json, glob, os, sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['DejaVu Serif', 'Times New Roman'], 'font.size': 9, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.linewidth': 0.8, 'figure.dpi': 300, 'savefig.dpi': 300, 'axes.grid': True, 'grid.alpha': 0.25, 'grid.linewidth': 0.5})
RES = sys.argv[1] if len(sys.argv) > 1 else 'results'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'figures/output'
os.makedirs(OUT, exist_ok=True)
runs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RES, 'seed*.json')))]
n = len(runs); tq = stats.t.ppf(.975, n - 1)
KINDS = ['awgn', 'rayleigh', 'rician']; CH = ['AWGN', 'Rayleigh', 'Rician']
def ms(a):  # a: seeds x points
    a = np.asarray(a); return a.mean(0), tq * a.std(0, ddof=1) / np.sqrt(n)
def save(fig, name): fig.savefig(f'{OUT}/{name}.png', bbox_inches='tight'); fig.savefig(f'{OUT}/{name}.pdf', bbox_inches='tight'); plt.close(fig)

# Figure 1: clean Pd vs SNR
snrs = sorted(runs[0]['awgn']['clean'], key=int); x = [int(s) for s in snrs]
DC = {'ed': ('#7f7f7f', 'ED', 's'), 'edr': ('#E69F00', 'SRD', '^'), 'cnn': ('#0072B2', 'CNN', 'o'), 'lstm': ('#009E73', 'LSTM', 'D')}
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.8), sharey=True)
for a, k, c, t in zip(ax, KINDS, CH, ['(a)', '(b)', '(c)']):
    for d, (col, lab, mk) in DC.items():
        m, e = ms([[r[k]['clean'][s][d]['pd'] for s in snrs] for r in runs])
        a.plot(x, m, color=col, marker=mk, ms=3.5, lw=1.2, label=lab); a.fill_between(x, m - e, m + e, color=col, alpha=0.18, lw=0)
    a.axhline(0.05, color='k', ls=':', lw=.8); a.set_xlabel('SNR (dB)'); a.set_title(f'{t} {c}', loc='left', fontsize=9); a.set_ylim(0, 1.03)
ax[0].set_ylabel('Detection probability at $P_{fa}$ = 0.05'); ax[0].legend(fontsize=7.5, frameon=False, loc='upper left')
fig.tight_layout(); save(fig, 'fig1_clean_curves')

# Figure 3: Pd vs PSR, six attacks
psrs = sorted({int(k.split('|')[0]) for k in runs[0]['awgn']['attack'] if k.count('|') == 3})
AC = {'fgsm_d': ('#999933', 'FGSM-D', '-'), 'pgd_d': ('#332288', 'PGD-D', '-'), 'pgd_ota': ('#882255', 'PGD-OTA', '-'),
      'upgd_noch': ('#44AA99', 'UPGD-noCh', '-'), 'capc': ('#CC3311', 'CA-PC-PGD', '-'), 'jam': ('#888888', 'JAM', '--')}
fig, ax = plt.subplots(2, 3, figsize=(7.2, 5.0), sharex=True, sharey=True)
for i, v in enumerate(['cnn', 'lstm']):
    for j, (k, c) in enumerate(zip(KINDS, CH)):
        a = ax[i, j]
        for at, (col, lab, ls) in AC.items():
            m, e = ms([[r[k]['attack'][f'{p}|{v}|{at}|md'][v] for p in psrs] for r in runs])
            a.plot(psrs, m, color=col, ls=ls, marker='o', ms=2.8, lw=1.2, label=lab); a.fill_between(psrs, m - e, m + e, color=col, alpha=0.15, lw=0)
        clean = np.mean([r[k]['clean']['-10'][v]['pd'] for r in runs]); a.axhline(clean, color='k', ls=':', lw=.9)
        a.set_title(f'({"abcdef"[i*3+j]}) {v.upper()}, {c}', loc='left', fontsize=8.5)
        if i == 1: a.set_xlabel('Nominal PSR (dB)')
        if j == 0: a.set_ylabel('Detection probability')
        a.set_ylim(-0.02, 0.85)
h, l = ax[0, 0].get_legend_handles_labels(); fig.legend(h, l, ncol=6, fontsize=7.5, frameon=False, loc='upper center', bbox_to_anchor=(0.5, 1.04))
fig.tight_layout(); save(fig, 'fig3_pd_vs_psr')
print('ok', psrs)
