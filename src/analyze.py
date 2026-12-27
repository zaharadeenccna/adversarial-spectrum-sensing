#!/usr/bin/env python3
"""Turn results/seed*.json into the tables and figures of Section 4.

Usage:  python analyze.py results --channel rayleigh --psr 0
Outputs (folder 'analysis'): tables.md, fig1_clean.png, fig2_cnn.png, fig2_lstm.png, fig3_fa.png,
                              fig4_cross.png, fig5_defence.png
"""
import argparse, glob, json, math, os
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

KINDS = ['awgn', 'rayleigh', 'rician']
DETS = ['ed', 'edr', 'cnn', 'lstm']
DN = {'ed': 'ED', 'edr': 'SRD', 'cnn': 'CNN', 'lstm': 'LSTM'}
ATT = ['fgsm_d', 'pgd_d', 'pgd_ota', 'upgd_noch', 'capc', 'jam']
AN = {'fgsm_d': 'FGSM-D', 'pgd_d': 'PGD-D', 'pgd_ota': 'PGD-OTA', 'upgd_noch': 'UPGD-noCh', 'capc': 'CA-PC-PGD', 'jam': 'JAM'}


def ci95(v):
    v = np.asarray(v, float)
    n = len(v)
    return v.std(ddof=1) * stats.t.ppf(.975, n - 1) / math.sqrt(n) if n > 1 else float('nan')


def fmt(v):
    v = np.asarray(v, float)
    c = ci95(v)
    return f'{v.mean():.3f}' if math.isnan(c) else f'{v.mean():.3f} +/- {c:.3f}'


def table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    out += ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in rows]
    return '\n'.join(out) + '\n'


def crit_psr(psrs, pds, thr=0.5):
    """Smallest PSR at which Pd falls below thr (linear interpolation). nan if it never does."""
    for i, (p, d) in enumerate(zip(psrs, pds)):
        if d < thr:
            if i == 0:
                return float(p)
            p0, d0 = psrs[i - 1], pds[i - 1]
            return float(p0 + (thr - d0) * (p - p0) / (d - d0))
    return float('nan')


def crit_psr_rel(psrs, pds, clean):
    """Smallest PSR at which Pd falls below half of the clean Pd (linear interpolation). nan if never."""
    return crit_psr(psrs, pds, 0.5 * clean)


def holm(ps):
    order = np.argsort(ps)
    m, adj, run = len(ps), np.zeros(len(ps)), 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--channel', default='rayleigh', help='channel used for the pre-specified paired comparisons')
    ap.add_argument('--psr', type=int, default=0, help='PSR (dB) used for single-point tables and comparisons')
    ap.add_argument('--snr', default='-10')
    ap.add_argument('--out', default='analysis')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    runs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(a.folder, 'seed*.json')))]
    n = len(runs)
    kinds = [k for k in KINDS if k in runs[0]]
    md = [f'# Analysis of {n} seed(s) in {a.folder}\n']
    if n < 10:
        md.append(f'> WARNING: only {n} seeds. Confidence intervals and tests are weak; report the number of seeds.\n')

    # ---------------------------------------------------------------- clean performance
    snrs = sorted(runs[0][kinds[0]]['clean'], key=int)
    rows = []
    for k in kinds:
        for d in DETS:
            pd_ = [r[k]['clean'][a.snr][d]['pd'] for r in runs]
            pf_ = [r[k]['clean'][a.snr][d]['pfa'] for r in runs]
            rows.append([k, DN[d], fmt(pd_), fmt(pf_)])
    md.append(f'## Table A. Clean Pd and realised Pfa at SNR = {a.snr} dB (target Pfa 0.05)\n')
    md.append(table(['Channel', 'Detector', 'Pd', 'Pfa'], rows))

    fig, ax = plt.subplots(1, len(kinds), figsize=(5 * len(kinds), 3.8), sharey=True)
    ax = np.atleast_1d(ax)
    for j, k in enumerate(kinds):
        for d in DETS:
            m = np.array([[r[k]['clean'][s][d]['pd'] for s in snrs] for r in runs])
            mu = m.mean(0)
            c = np.array([ci95(m[:, i]) for i in range(m.shape[1])]) if n > 1 else np.zeros(len(snrs))
            ax[j].plot([int(s) for s in snrs], mu, marker='o', label=DN[d])
            ax[j].fill_between([int(s) for s in snrs], mu - c, mu + c, alpha=0.2)
        ax[j].set_title(k); ax[j].set_xlabel('SNR (dB)'); ax[j].grid(alpha=0.3)
    ax[0].set_ylabel('Pd at Pfa = 0.05'); ax[0].legend()
    fig.tight_layout(); fig.savefig(os.path.join(a.out, 'fig1_clean.png'), dpi=200); plt.close(fig)

    # ---------------------------------------------------------------- attack curves and critical PSR
    keys = runs[0][kinds[0]]['attack']
    psrs = sorted({int(x.split('|')[0]) for x in keys if x.count('|') == 3})
    ginfo = {}
    for victim in ['cnn', 'lstm']:
        fig, ax = plt.subplots(1, len(kinds), figsize=(5 * len(kinds), 3.8), sharey=True)
        ax = np.atleast_1d(ax)
        for j, k in enumerate(kinds):
            for at in ATT:
                m = np.array([[r[k]['attack'][f'{p}|{victim}|{at}|md'][victim] for p in psrs] for r in runs])
                ax[j].plot(psrs, m.mean(0), marker='o', label=AN[at])
                ginfo[(k, victim, at)] = m
            ax[j].axhline(0.5, color='k', ls=':', lw=0.8); ax[j].set_title(f'{k}, victim {DN[victim]}')
            ax[j].set_xlabel('Nominal PSR (dB)'); ax[j].grid(alpha=0.3)
        ax[0].set_ylabel('Pd under missed-detection attack'); ax[0].legend(fontsize=7)
        fig.tight_layout(); fig.savefig(os.path.join(a.out, f'fig2_{victim}.png'), dpi=200); plt.close(fig)

    rows = []
    for at in ATT:
        row = [AN[at]]
        for victim in ['cnn', 'lstm']:
            for k in kinds:
                cs = [crit_psr(psrs, ginfo[(k, victim, at)][s]) for s in range(n)]
                ok = [c for c in cs if not math.isnan(c)]
                row.append(f'>{psrs[-1]} (0/{n})' if not ok else f'{np.mean(ok):.1f} ({len(ok)}/{n})')
        rows.append(row)
    md.append('## Table B. Critical PSR (dB): smallest PSR with Pd < 0.5 (white-box victim, SNR -10 dB). (x/n) = seeds where it was reached\n')
    md.append(table(['Attack'] + [f'{DN[v]} {k}' for v in ['cnn', 'lstm'] for k in kinds], rows))

    rows = []
    for at in ATT:
        row = [AN[at]]
        for victim in ['cnn', 'lstm']:
            for k in kinds:
                row.append(fmt(ginfo[(k, victim, at)][:, psrs.index(a.psr)]))
        rows.append(row)
    md.append(f'## Table C. Pd under missed-detection attacks at nominal PSR = {a.psr} dB (white-box)\n')
    md.append(table(['Attack'] + [f'{DN[v]} {k}' for v in ['cnn', 'lstm'] for k in kinds], rows))

    # ---------------------------------------------------------------- false-alarm attacks
    rows = []
    fig, ax = plt.subplots(1, len(kinds), figsize=(5 * len(kinds), 3.8), sharey=True)
    ax = np.atleast_1d(ax)
    for j, k in enumerate(kinds):
        for at in ['pgd_d', 'upgd_noch', 'capc', 'jam']:
            m = np.array([[r[k]['attack'][f'{p}|cnn|{at}|fa']['cnn'] for p in psrs] for r in runs])
            ax[j].plot(psrs, m.mean(0), marker='o', label=AN[at])
        ax[j].axhline(0.05, color='k', ls=':', lw=0.8); ax[j].set_title(f'{k}, victim CNN'); ax[j].set_xlabel('Nominal PSR (dB)'); ax[j].grid(alpha=0.3)
        for at in ['pgd_d', 'capc', 'jam']:
            rows.append([k, AN[at]] + [fmt([r[k]['attack'][f'{a.psr}|cnn|{at}|fa'][d] for r in runs]) for d in DETS])
    ax[0].set_ylabel('Pfa under false-alarm attack'); ax[0].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(a.out, 'fig3_fa.png'), dpi=200); plt.close(fig)
    md.append(f'## Table D. Pfa under false-alarm attacks crafted against the CNN, PSR = {a.psr} dB\n')
    md.append(table(['Channel', 'Attack'] + [DN[d] for d in DETS], rows))

    # ---------------------------------------------------------------- transfer
    rows = []
    for k in kinds:
        for victim in ['cnn', 'lstm']:
            for at in ['pgd_d', 'capc']:
                rows.append([k, f'crafted on {DN[victim]}', AN[at]] + [fmt([r[k]['attack'][f'{a.psr}|{victim}|{at}|md'][d] for r in runs]) for d in DETS])
    md.append(f'## Table E. Transfer: Pd of each detector under missed-detection attacks crafted on the victim, PSR = {a.psr} dB\n')
    md.append(table(['Channel', 'Source', 'Attack'] + [DN[d] for d in DETS], rows))

    # ---------------------------------------------------------------- cross-channel
    if 'cross' in runs[0]:
        ck = [x for x in runs[0]['cross'][f'{kinds[0]}->{kinds[0]}']['capc'] if x.endswith('|cnn|capc|md')][0]
        cpsr = ck.split('|')[0]
        fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
        for idx, (title, getter) in enumerate([('Clean Pd (CNN)', lambda r, A, B: r['cross'][f'{A}->{B}']['clean']['cnn']['pd']),
                                               ('Clean Pfa (CNN)', lambda r, A, B: r['cross'][f'{A}->{B}']['clean']['cnn']['pfa']),
                                               (f'Pd under CA-PC-PGD, PSR {cpsr} (CNN)', lambda r, A, B: r['cross'][f'{A}->{B}']['capc'][f'{cpsr}|cnn|capc|md']['cnn'])]):
            M = np.array([[np.mean([getter(r, A, B) for r in runs]) for B in kinds] for A in kinds])
            im = ax[idx].imshow(M, vmin=0, vmax=1, cmap='viridis')
            ax[idx].set_xticks(range(len(kinds))); ax[idx].set_xticklabels(kinds); ax[idx].set_yticks(range(len(kinds))); ax[idx].set_yticklabels(kinds)
            ax[idx].set_xlabel('Test channel'); ax[idx].set_ylabel('Train channel'); ax[idx].set_title(title, fontsize=9)
            for i in range(len(kinds)):
                for j in range(len(kinds)):
                    ax[idx].text(j, i, f'{M[i, j]:.2f}', ha='center', va='center', color='w')
        fig.tight_layout(); fig.savefig(os.path.join(a.out, 'fig4_cross.png'), dpi=200); plt.close(fig)
        rows = [[f'{A}->{B}', fmt([r['cross'][f'{A}->{B}']['clean']['cnn']['pd'] for r in runs]), fmt([r['cross'][f'{A}->{B}']['clean']['cnn']['pfa'] for r in runs]),
                 fmt([r['cross'][f'{A}->{B}']['clean']['lstm']['pd'] for r in runs]), fmt([r['cross'][f'{A}->{B}']['clean']['lstm']['pfa'] for r in runs])]
                for A in kinds for B in kinds]
        md.append('## Table F. Train->test channel mismatch, clean (threshold calibrated on the training channel)\n')
        md.append(table(['Train->Test', 'CNN Pd', 'CNN Pfa', 'LSTM Pd', 'LSTM Pfa'], rows))

    # ---------------------------------------------------------------- defences
    if 'defence' in runs[0]:
        dch = runs[0]['defence']['channel']
        rows = []
        for base in ['cnn', 'lstm']:
            for suf, lab in [('', 'original'), ('_at', '+ AT'), ('_dd', '+ DD')]:
                m = base + suf
                row = [f'{DN[base]} {lab}', fmt([r['defence']['clean'][m]['pd'] for r in runs]), fmt([r['defence']['clean'][m]['pfa'] for r in runs])]
                for at in ['pgd_d', 'capc']:
                    row.append(fmt([r['defence']['attack'][f'{a.psr}|{m}|{at}|md'][m] for r in runs]))
                row.append('n/a' if suf == '' else fmt([r['defence']['attack'][f'{a.psr}|{base}|capc|md'][m] for r in runs]))
                rows.append(row)
        md.append(f'## Table G. Defences on {dch}, SNR {a.snr} dB, PSR {a.psr} dB (Pd; black-box = CA-PC-PGD crafted on the undefended model)\n')
        md.append(table(['Model', 'Clean Pd', 'Clean Pfa', 'Pd PGD-D (white-box)', 'Pd CA-PC-PGD (white-box)', 'Pd CA-PC-PGD (black-box)'], rows))
        md.append('Gradient-masking check: if black-box Pd is LOWER than white-box Pd for a defended model, the defence is masking gradients.\n')
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
        for j, base in enumerate(['cnn', 'lstm']):
            for suf, lab in [('', 'original'), ('_at', 'AT'), ('_dd', 'DD')]:
                m = base + suf
                v = np.array([[r['defence']['attack'][f'{p}|{m}|capc|md'][m] for p in psrs] for r in runs])
                ax[j].plot(psrs, v.mean(0), marker='o', label=lab)
            ax[j].set_title(f'{DN[base]}, CA-PC-PGD, {dch}'); ax[j].set_xlabel('Nominal PSR (dB)'); ax[j].grid(alpha=0.3)
        ax[0].set_ylabel('Pd'); ax[0].legend()
        fig.tight_layout(); fig.savefig(os.path.join(a.out, 'fig5_defence.png'), dpi=200); plt.close(fig)

    # ---------------------------------------------------------------- overhead (median across seeds)
    rows = []
    for k in kinds:
        rows.append([k, f"{np.median([r[k]['train_time_s']['cnn'] for r in runs]):.0f}", f"{np.median([r[k]['train_time_s']['lstm'] for r in runs]):.0f}",
                     f"{np.median([r[k]['latency_ms_per_block']['cnn'] for r in runs]):.4f}", f"{np.median([r[k]['latency_ms_per_block']['lstm'] for r in runs]):.4f}",
                     f"{np.median([r[k]['attack'][f'{a.psr}|cnn|capc|md']['attack_ms_per_block'] for r in runs]):.2f}",
                     f"{np.median([r[k]['attack'][f'{a.psr}|cnn|pgd_d|md']['attack_ms_per_block'] for r in runs]):.2f}"])
    md.append('## Table H. Overhead (median over seeds). Latency is amortised over a batch of 500 blocks.\n')
    md.append(table(['Channel', 'CNN train (s)', 'LSTM train (s)', 'CNN latency (ms/block)', 'LSTM latency (ms/block)', 'CA-PC-PGD (ms/block)', 'PGD-D (ms/block)'], rows))

    # ---------------------------------------------------------------- pre-specified paired comparisons with Holm
    ch, P = a.channel, a.psr
    def att(r, victim, at, det=None):
        return r[ch]['attack'][f'{P}|{victim}|{at}|md'][det or victim]
    comps = [('CA-PC-PGD vs PGD-OTA (CNN)', lambda r: att(r, 'cnn', 'capc'), lambda r: att(r, 'cnn', 'pgd_ota')),
             ('CA-PC-PGD vs UPGD-noCh (CNN)', lambda r: att(r, 'cnn', 'capc'), lambda r: att(r, 'cnn', 'upgd_noch')),
             ('CA-PC-PGD vs JAM (CNN)', lambda r: att(r, 'cnn', 'capc'), lambda r: att(r, 'cnn', 'jam')),
             ('PGD-D vs PGD-OTA (CNN)', lambda r: att(r, 'cnn', 'pgd_d'), lambda r: att(r, 'cnn', 'pgd_ota')),
             ('CNN vs LSTM under CA-PC-PGD', lambda r: att(r, 'cnn', 'capc'), lambda r: att(r, 'lstm', 'capc'))]
    if 'defence' in runs[0] and runs[0]['defence']['channel'] == ch:
        d = lambda r, m, at: r['defence']['attack'][f'{P}|{m}|{at}|md'][m]
        comps += [('CNN+AT vs CNN under CA-PC-PGD', lambda r: d(r, 'cnn_at', 'capc'), lambda r: d(r, 'cnn', 'capc')),
                  ('CNN+DD vs CNN under CA-PC-PGD', lambda r: d(r, 'cnn_dd', 'capc'), lambda r: d(r, 'cnn', 'capc'))]
    res = []
    for lab, fa_, fb_ in comps:
        x, y = np.array([fa_(r) for r in runs]), np.array([fb_(r) for r in runs])
        diff = x - y
        tp = stats.ttest_rel(x, y).pvalue if n > 1 and diff.std(ddof=1) > 0 else float('nan')
        try:
            wp = stats.wilcoxon(x, y).pvalue if np.any(diff) else float('nan')
        except ValueError:
            wp = float('nan')
        dz = diff.mean() / diff.std(ddof=1) if n > 1 and diff.std(ddof=1) > 0 else float('nan')
        res.append((lab, diff.mean(), tp, wp, dz))
    pv = np.array([r[2] if not math.isnan(r[2]) else 1.0 for r in res])
    adj = holm(pv)
    md.append(f'## Table I. Pre-specified paired comparisons ({ch}, PSR {P} dB, SNR {a.snr} dB). Difference in Pd; Holm correction applied to the t-test p-values across all rows\n')
    md.append(table(['Comparison', 'Mean diff', 't-test p', 'Holm-adjusted p', 'Wilcoxon p', "Cohen's dz"],
                    [[l, f'{m:+.3f}', f'{t:.3g}', f'{aj:.3g}', f'{w:.3g}', f'{dz:.2f}'] for (l, m, t, w, dz), aj in zip(res, adj)]))


    # ---------------------------------------------------------------- supplementary tables (v2)
    for victim in ['cnn', 'lstm']:
        rows = []
        for k in kinds:
            for at in ['capc', 'upgd_noch', 'pgd_ota', 'jam']:
                rows.append([k, AN[at]] + [f"{ginfo[(k, victim, at)][:, i].mean():.3f}" for i in range(len(psrs))])
        md.append(f'## Table J ({DN[victim]}). Mean Pd versus nominal PSR (dB), white-box, SNR {a.snr} dB\n')
        md.append(table(['Channel', 'Attack'] + [str(p) for p in psrs], rows))

    rows = []
    for at in ATT:
        row = [AN[at]]
        for victim in ['cnn', 'lstm']:
            for k in kinds:
                cs = [crit_psr_rel(psrs, ginfo[(k, victim, at)][s], runs[s][k]['clean'][a.snr][victim]['pd']) for s in range(n)]
                ok = [c for c in cs if not math.isnan(c)]
                row.append(f'>{psrs[-1]} (0/{n})' if not ok else f'{np.mean(ok):.1f} ({len(ok)}/{n})')
        rows.append(row)
    md.append('## Table K. Relative critical PSR (dB): smallest PSR at which Pd falls below HALF of the clean Pd of the same model. (x/n) = seeds where reached\n')
    md.append(table(['Attack'] + [f'{DN[v]} {k}' for v in ['cnn', 'lstm'] for k in kinds], rows))

    if 'cross' in runs[0]:
        ck = [x for x in runs[0]['cross'][f'{kinds[0]}->{kinds[0]}']['capc'] if x.endswith('|cnn|capc|md')][0]
        cpsr = ck.split('|')[0]
        rows = []
        for A in kinds:
            for B in kinds:
                rows.append([f'{A}->{B}'] + [fmt([r['cross'][f'{A}->{B}']['capc'][f'{cpsr}|{v}|capc|md'][v] for r in runs]) for v in ['cnn', 'lstm']])
        md.append(f'## Table L. Pd under CA-PC-PGD at nominal PSR {cpsr} dB, by train->test channel (white-box victim)\n')
        md.append(table(['Train->Test', 'CNN', 'LSTM'], rows))

    fam, labs = [], []
    for k in kinds:
        for victim in ['cnn', 'lstm']:
            for (x_at, y_at) in [('capc', 'upgd_noch'), ('capc', 'jam'), ('upgd_noch', 'jam')]:
                labs.append(f'{k}, {DN[victim]}: {AN[x_at]} vs {AN[y_at]}')
                fam.append((np.array([r[k]['attack'][f'{P}|{victim}|{x_at}|md'][victim] for r in runs]),
                            np.array([r[k]['attack'][f'{P}|{victim}|{y_at}|md'][victim] for r in runs])))
    tps = []
    for x, y in fam:
        d_ = x - y
        tps.append(stats.ttest_rel(x, y).pvalue if n > 1 and d_.std(ddof=1) > 0 else 1.0)
    adj2 = holm(np.array(tps))
    md.append(f'## Table M. Exploratory paired comparisons, all channels and both victims (PSR {P} dB). Holm correction across all {len(fam)} rows\n')
    md.append(table(['Comparison', 'Mean diff in Pd', 't-test p', 'Holm-adjusted p'],
                    [[l, f'{(x - y).mean():+.3f}', f'{t:.3g}', f'{aj:.3g}'] for l, (x, y), t, aj in zip(labs, fam, tps, adj2)]))

    open(os.path.join(a.out, 'tables.md'), 'w').write('\n'.join(md))
    print('\n'.join(md))
    print(f'\nWrote {a.out}/tables.md and the figures.')


if __name__ == '__main__':
    main()
