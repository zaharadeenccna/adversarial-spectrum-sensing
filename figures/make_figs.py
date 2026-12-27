"""Figures 2 and 4-8. The plotted values are the means and 95% confidence intervals of Tables 3-4 and A1-A7 of the paper
(produced by src/analyze.py). Usage: python figures/make_figs.py figures/output"""
import os, sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams.update({'font.family': 'serif', 'font.serif': ['DejaVu Serif', 'Times New Roman'], 'font.size': 9,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': 0.8,
                     'figure.dpi': 300, 'savefig.dpi': 300, 'axes.grid': True, 'grid.alpha': 0.25, 'grid.linewidth': 0.5})
CH = ['AWGN', 'Rayleigh', 'Rician']
DC = {'ED': '#7f7f7f', 'SRD': '#E69F00', 'CNN': '#0072B2', 'LSTM': '#009E73'}
CC = {'AWGN': '#4C72B0', 'Rayleigh': '#DD8452', 'Rician': '#55A868'}

OUT = sys.argv[1] if len(sys.argv) > 1 else 'figures/output'
os.makedirs(OUT, exist_ok=True)

def save(fig, name):
    fig.savefig(f'{OUT}/{name}.png', bbox_inches='tight'); fig.savefig(f'{OUT}/{name}.pdf', bbox_inches='tight'); plt.close(fig)

# ---- Fig 2: clean Pd and Pfa at -10 dB
pd = {'ED': ([.177, .202, .188], [.020, .009, .013]), 'SRD': ([.639, .479, .534], [.010, .018, .018]),
      'CNN': ([.705, .491, .558], [.016, .015, .018]), 'LSTM': ([.472, .403, .438], [.037, .016, .018])}
pf = {'ED': ([.044, .054, .043], [.005, .008, .006]), 'SRD': ([.052, .048, .054], [.007, .005, .008]),
      'CNN': ([.050, .052, .053], [.010, .007, .009]), 'LSTM': ([.051, .047, .054], [.007, .006, .007])}
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9))
w = 0.2
for j, (d, (m, c)) in enumerate(pd.items()):
    ax[0].bar(np.arange(3) + (j - 1.5) * w, m, w, yerr=c, capsize=2, color=DC[d], label=d, error_kw={'lw': .8})
for j, (d, (m, c)) in enumerate(pf.items()):
    ax[1].bar(np.arange(3) + (j - 1.5) * w, m, w, yerr=c, capsize=2, color=DC[d], label=d, error_kw={'lw': .8})
ax[1].axhline(0.05, color='k', ls='--', lw=.8)
ax[0].set_ylabel('Detection probability'); ax[1].set_ylabel('Realised false-alarm probability')
ax[0].set_ylim(0, 0.85); ax[1].set_ylim(0, 0.1)
for a, t in zip(ax, ['(a)', '(b)']):
    a.set_xticks(range(3)); a.set_xticklabels(CH); a.set_title(t, loc='left', fontsize=9)
ax[0].legend(ncol=4, fontsize=7.5, loc='upper right', frameon=False)
fig.tight_layout(); save(fig, 'fig2_clean_bars')

# ---- Fig 4: retention and critical PSR
att = ['FGSM-D', 'PGD-D', 'PGD-OTA', 'UPGD-noCh', 'CA-PC-PGD', 'JAM']
ret = {'CNN': {'AWGN': [0.00, 0.00, 0.00, 0.73, 0.72, 0.94], 'Rayleigh': [0.01, 0.00, 1.12, 0.82, 0.81, 0.95], 'Rician': [0.00, 0.00, 1.00, 0.80, 0.76, 0.96]},
       'LSTM': {'AWGN': [0.00, 0.00, 0.00, 0.18, 0.18, 0.82], 'Rayleigh': [0.04, 0.00, 1.18, 0.66, 0.49, 0.96], 'Rician': [0.01, 0.00, 1.12, 0.57, 0.38, 0.97]}}
fig = plt.figure(figsize=(7.2, 6.0))
gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])
for k, m in enumerate(['CNN', 'LSTM']):
    a = fig.add_subplot(gs[0, k]); w = 0.26
    for j, c in enumerate(CH):
        b = a.bar(np.arange(6) + (j - 1) * w, ret[m][c], w, color=CC[c], label=c)
        for x, v in zip(np.arange(6) + (j - 1) * w, ret[m][c]):
            a.text(x, v + 0.02, f'{v:.2f}', ha='center', va='bottom', fontsize=5.5, rotation=90)
    a.axhline(1, color='k', ls='--', lw=.8); a.set_ylim(0, 1.5); a.set_xticks(range(6)); a.set_xticklabels(att, rotation=35, ha='right', fontsize=7.5)
    a.set_title(f'({"ab"[k]}) {m}', loc='left', fontsize=9); a.set_ylabel('Retention (attacked / clean $P_d$)' if k == 0 else '')
    if k == 0: a.legend(fontsize=7.5, frameon=False, ncol=3, loc='upper left')
a = fig.add_subplot(gs[1, :])
crit = {'AWGN': [-20, -20, -20, -0.1, 0.0, 8.0], 'Rician': [-20, -20, 9.3, -2.4, -3.1, 3.4]}
y = np.arange(6)[::-1]
for c, mk, off in [('AWGN', 'o', 0.13), ('Rician', 's', -0.13)]:
    for yi, v, an in zip(y, crit[c], att):
        floor = v <= -20
        hollow = (c == 'Rician' and an == 'PGD-OTA')
        a.plot(v, yi + off, mk, color=CC[c], mfc='white' if hollow else CC[c], ms=6, label=c if an == 'FGSM-D' else None)
        if floor: a.annotate('', xy=(-23, yi + off), xytext=(-20.5, yi + off), arrowprops=dict(arrowstyle='->', color=CC[c], lw=1))
        a.text(v + (0.8 if not floor else 0.8), yi + off, ('≤ −20' if floor else f'{v:.1f}') + (' (3/10 seeds)' if hollow else ''), va='center', fontsize=7)
a.set_yticks(y); a.set_yticklabels(att); a.set_xlim(-24, 14); a.set_xlabel('Critical PSR (dB): smallest nominal PSR at which $P_d$ < 0.5 (CNN, SNR = −10 dB)')
a.set_title('(c) CNN critical PSR', loc='left', fontsize=9); a.legend(fontsize=7.5, frameon=False, loc='lower left')
fig.tight_layout(); save(fig, 'fig4_retention_critical')

# ---- Fig 5: false alarms
D = ['ED', 'SRD', 'CNN', 'LSTM']
fa = {'AWGN': {'JAM': ([.177, .051, .063, .051], [.012, .008, .008, .009]), 'CA-PC-PGD': ([.181, .560, .719, .454], [.013, .024, .026, .038]), 'PGD-D': ([.051, 1, 1, 1], [.012, 0, 0, 0])},
      'Rayleigh': {'JAM': ([.196, .051, .053, .059], [.014, .009, .004, .007]), 'CA-PC-PGD': ([.204, .447, .519, .425], [.022, .024, .014, .017]), 'PGD-D': ([.044, 1, 1, 1], [.013, 0, 0, 0])},
      'Rician': {'JAM': ([.188, .044, .055, .054], [.020, .006, .009, .009]), 'CA-PC-PGD': ([.192, .505, .601, .462], [.021, .020, .026, .022]), 'PGD-D': ([.043, 1, 1, 1], [.010, 0, 0, 0])}}
AC = {'JAM': '#BBBBBB', 'CA-PC-PGD': '#CC3311', 'PGD-D': '#332288'}
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.9), sharey=True)
for a, c, t in zip(ax, CH, ['(a)', '(b)', '(c)']):
    for j, at in enumerate(['JAM', 'CA-PC-PGD', 'PGD-D']):
        m, e = fa[c][at]
        a.bar(np.arange(4) + (j - 1) * 0.26, m, 0.26, yerr=e, capsize=1.5, color=AC[at], label=at, error_kw={'lw': .7})
    a.axhline(0.05, color='k', ls='--', lw=.8); a.set_xticks(range(4)); a.set_xticklabels(D, fontsize=8); a.set_title(f'{t} {c}', loc='left', fontsize=9); a.set_ylim(0, 1.08)
ax[0].set_ylabel('False-alarm probability under attack')
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, ncol=3, fontsize=8, frameon=False, loc='upper center', bbox_to_anchor=(0.5, 1.07))
fig.tight_layout(); save(fig, 'fig5_false_alarm')

# ---- Fig 6: transfer heatmaps
rows = ['AWGN, from CNN', 'AWGN, from LSTM', 'Rayleigh, from CNN', 'Rayleigh, from LSTM', 'Rician, from CNN', 'Rician, from LSTM']
capc = np.array([[.375, .379, .510, .302], [.375, .364, .535, .083], [.375, .371, .396, .342], [.366, .354, .393, .196], [.373, .386, .426, .356], [.376, .372, .444, .168]])
pgdd = np.array([[.009, .000, .000, .000], [.220, .000, .002, .000], [.157, .008, .000, .009], [.162, .014, .024, .000], [.069, .000, .000, .000], [.169, .002, .007, .000]])
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True)
for a, M, t in zip(ax, [capc, pgdd], ['(a) CA-PC-PGD', '(b) PGD-D']):
    im = a.imshow(M, vmin=0, vmax=0.6, cmap='viridis', aspect='auto')
    a.set_xticks(range(4)); a.set_xticklabels(D); a.set_yticks(range(6)); a.set_yticklabels(rows); a.set_title(t, loc='left', fontsize=9); a.grid(False)
    for i in range(6):
        for j in range(4):
            a.text(j, i, f'{M[i, j]:.2f}', ha='center', va='center', color='w' if M[i, j] < 0.35 else 'k', fontsize=8)
        a.add_patch(Rectangle((2 + (i % 2) - 0.5, i - 0.5), 1, 1, fill=False, ec='#FF5555', lw=1.6))
    a.set_xlabel('Detector evaluated')
fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02, label='$P_d$')
save(fig, 'fig6_transfer')

# ---- Fig 7: mismatch heatmaps
cnn = np.array([[.709, .505, .599], [.660, .505, .574], [.667, .502, .564]])
lstm = np.array([[.453, .396, .434], [.484, .420, .453], [.487, .418, .450]])
fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.9), sharey=True, gridspec_kw={'wspace': 0.08})
for a, M, t in zip(ax, [cnn, lstm], ['(a) CNN', '(b) LSTM']):
    im = a.imshow(M, vmin=0.35, vmax=0.75, cmap='viridis'); a.grid(False)
    a.set_xticks(range(3)); a.set_xticklabels(CH); a.set_yticks(range(3)); a.set_yticklabels(CH if t.startswith('(a)') else []); a.set_xlabel('Test channel'); a.set_title(t, loc='left', fontsize=9)
    a.set_ylabel('Training channel' if t.startswith('(a)') else '')
    for i in range(3):
        for j in range(3):
            a.text(j, i, f'{M[i, j]:.3f}', ha='center', va='center', color='w' if M[i, j] < 0.55 else 'k', fontsize=8.5)
fig.colorbar(im, ax=ax, fraction=0.035, pad=0.03, label='Detection probability')
save(fig, 'fig7_mismatch')

# ---- Fig 8: defences
cond = ['Clean', 'PGD-D\n(white-box)', 'CA-PC-PGD\n(white-box)', 'CA-PC-PGD\n(black-box)']
V = {'CNN': {'Original': ([.496, .000, .396, np.nan], [.025, .000, .019, 0]), 'AT': ([.020, .001, .015, .018], [.027, .003, .022, .024]), 'DD': ([.514, .000, .449, .433], [.027, .001, .020, .021])},
     'LSTM': {'Original': ([.398, .000, .192, np.nan], [.024, .000, .015, 0]), 'AT': ([.129, .000, .003, .173], [.030, .000, .003, .073]), 'DD': ([.289, .000, .124, .166], [.025, .000, .017, .016])}}
VC = {'Original': '#7f7f7f', 'AT': '#CC3311', 'DD': '#0072B2'}
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
for a, m, t in zip(ax, ['CNN', 'LSTM'], ['(a) CNN', '(b) LSTM']):
    for j, (v, (mu, ci)) in enumerate(V[m].items()):
        a.bar(np.arange(4) + (j - 1) * 0.26, mu, 0.26, yerr=ci, capsize=1.5, color=VC[v], label=v if m == 'CNN' else None, error_kw={'lw': .7})
    a.set_xticks(range(4)); a.set_xticklabels(cond, fontsize=7); a.set_title(t, loc='left', fontsize=9); a.set_ylim(0, 0.65)
ax[0].set_ylabel('Detection probability (Rayleigh, SNR = −10 dB)'); ax[0].legend(fontsize=7.5, frameon=False, ncol=3, loc='upper right')
fig.tight_layout(); save(fig, 'fig8_defences')

print('ok')
