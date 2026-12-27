#!/usr/bin/env python3
"""
Adversarial robustness of DL-based spectrum sensing across AWGN / Rayleigh / Rician channels.

Usage
  python adv_sensing_sim.py run --seed 0 --out results          # one seed (repeat for seeds 0..9)
  python adv_sensing_sim.py aggregate --out results              # mean +/- 95% CI -> results/summary.csv
  python adv_sensing_sim.py compare --out results --a KEY1 --b KEY2   # paired tests over seeds

Requires: numpy, scipy, torch.  NOT executed by the assistant (no torch in its sandbox):
run a quick smoke test first (--quick) before launching the full experiment.

Fixed design (document these in Section 3/4):
  PU waveform : QPSK, RRC pulse (roll-off 0.35), 4 samples/symbol, random timing offset, unit power
  N = 256 complex samples per sensing block, SNR grid -20..0 dB, Pfa = 0.05
  Channels    : AWGN, Rayleigh, Rician (K = 3), block fading, h_p and h_a independent, unit mean power
  Noise       : complex Gaussian, +/-1 dB per-block noise-power uncertainty (applies to every detector)
  Attacks     : FGSM-D / PGD-D (per-sample, digital, added at receiver, idealised upper bound)
                PGD-OTA   (per-sample, channel-ignorant, transmitted through h_a)
                UPGD-noCh (input-agnostic, power-constrained, channel-ignorant, transmitted through h_a)
                CA-PC-PGD (input-agnostic, power-constrained, channel-aware; knows h_a, not x_p, w, h_p)
                JAM       (random Gaussian jamming at equal power; control)
  All attacks use the same average-power ball: ||delta||^2 / N <= Pmax, Pmax = Pp * 10^(PSR_nom/10).
"""
import argparse, json, math, os, time
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F
from scipy.signal import fftconvolve

DEV = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
N, SPS, ROLL, PP, KRIC, NU_DB, PFA = 256, 4, 0.35, 1.0, 3.0, 1.0, 0.05
SC = 0.25  # fixed input scaling inside the models (attack budgets are defined in the raw domain)


# ---------------------------------------------------------------- signal and channel
def rrc(beta, sps, span):
    t = np.arange(-span * sps // 2, span * sps // 2 + 1) / sps
    h = np.zeros_like(t)
    for i, ti in enumerate(t):
        if abs(ti) < 1e-9:
            h[i] = 1 - beta + 4 * beta / np.pi
        elif abs(abs(ti) - 1 / (4 * beta)) < 1e-9:
            h[i] = beta / np.sqrt(2) * ((1 + 2 / np.pi) * np.sin(np.pi / (4 * beta)) + (1 - 2 / np.pi) * np.cos(np.pi / (4 * beta)))
        else:
            h[i] = (np.sin(np.pi * ti * (1 - beta)) + 4 * beta * ti * np.cos(np.pi * ti * (1 + beta))) / (np.pi * ti * (1 - (4 * beta * ti) ** 2))
    return h / np.sqrt(np.sum(h ** 2))


RRC = rrc(ROLL, SPS, 8)


def pu_signal(rng, B):
    nsym = N // SPS + 20
    sym = np.exp(1j * (np.pi / 4 + np.pi / 2 * rng.integers(0, 4, (B, nsym))))
    up = np.zeros((B, nsym * SPS), complex)
    up[:, ::SPS] = sym
    x = fftconvolve(up, RRC[None, :], axes=1)
    idx = rng.integers(40, 60, B)[:, None] + np.arange(N)[None, :]
    x = np.take_along_axis(x, idx, 1)
    return x * np.sqrt(PP / np.mean(np.abs(x) ** 2, 1, keepdims=True))


def draw_h(rng, kind, B):
    if kind == 'awgn':
        return np.ones(B, complex)
    g = (rng.standard_normal(B) + 1j * rng.standard_normal(B)) / np.sqrt(2)
    if kind == 'rayleigh':
        return g
    ph = np.exp(1j * rng.uniform(0, 2 * np.pi, B))
    return np.sqrt(KRIC / (KRIC + 1)) * ph + np.sqrt(1 / (KRIC + 1)) * g


def hmat(h):
    return torch.tensor(np.stack([h.real, h.imag], 1), dtype=torch.float32, device=DEV)


def gen(rng, kind, snr, hyp):
    """Clean received blocks (B,2,N). snr: array of dB values; hyp: array of 0/1."""
    B = len(snr)
    nvar = 10 ** (-np.asarray(snr) / 10) * 10 ** (rng.uniform(-NU_DB, NU_DB, B) / 10)
    w = (rng.standard_normal((B, N)) + 1j * rng.standard_normal((B, N))) * np.sqrt(nvar / 2)[:, None]
    m = np.asarray(hyp) == 1
    if m.any():
        w[m] += draw_h(rng, kind, m.sum())[:, None] * pu_signal(rng, m.sum())
    return np.stack([w.real, w.imag], 1).astype(np.float32)


def tg(*args):
    """Generate clean blocks and move them to the compute device."""
    return torch.tensor(gen(*args), device=DEV)


def cmul(h, d):
    hr, hi = h[:, 0:1], h[:, 1:2]
    return torch.stack([hr * d[:, 0] - hi * d[:, 1], hr * d[:, 1] + hi * d[:, 0]], 1)


# ---------------------------------------------------------------- models
class CNN(nn.Module):
    def __init__(s):
        super().__init__()
        s.c1, s.c2, s.c3 = nn.Conv1d(2, 32, 7, padding=3), nn.Conv1d(32, 32, 7, padding=3), nn.Conv1d(32, 64, 5, padding=2)
        s.fc = nn.Linear(128, 1)

    def forward(s, x):
        x = F.relu(s.c1(x * SC)); x = F.relu(s.c2(x)); x = F.max_pool1d(x, 4); x = F.relu(s.c3(x))
        return s.fc(torch.cat([x.mean(2), x.amax(2)], 1)).squeeze(1)


class LSTM(nn.Module):
    def __init__(s):
        super().__init__()
        s.rnn, s.fc = nn.LSTM(2 * (N // 16), 48, batch_first=True), nn.Linear(48, 1)

    def forward(s, x):
        B = x.shape[0]                                   # 16 patches of N/16 complex samples (32 real features each)
        x = (x * SC).reshape(B, 2, 16, N // 16).permute(0, 2, 1, 3).reshape(B, 16, 2 * (N // 16))
        o, _ = s.rnn(x)
        return s.fc(o.mean(1)).squeeze(1)                # average the outputs over time


def train(model, X, Y, epochs, lr=1e-3, bs=128, adv=None, teacher=None, T=1.0):
    model.to(DEV)
    opt = torch.optim.Adam(model.parameters(), lr)
    Xt, Yt = torch.tensor(X, device=DEV), torch.tensor(Y, device=DEV)
    tp = None
    if teacher is not None:
        with torch.no_grad():
            tp = torch.sigmoid(torch.cat([teacher(Xt[i:i + 512]) for i in range(0, len(Xt), 512)]) / T)
    for _ in range(epochs):
        perm = torch.randperm(len(Xt), device=DEV)
        for i in range(0, len(Xt), bs):
            idx = perm[i:i + bs]
            xb, yb = Xt[idx], Yt[idx]
            if adv is not None:                      # adversarial training: half of each batch is attacked
                h = len(xb) // 2
                xb = torch.cat([adv(model, xb[:h], yb[:h]), xb[h:]])
            tgt = tp[idx] if tp is not None else yb
            loss = F.binary_cross_entropy_with_logits(model(xb) / T, tgt)
            opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
    model.eval()
    return model


# ---------------------------------------------------------------- attacks (all share the power ball)
def project(d, pmax):
    r = math.sqrt(N * pmax)
    n = d.flatten(1).norm(dim=1).clamp_min(1e-12)
    return d * torch.clamp(r / n, max=1.0)[:, None, None]


def grad_y(model, y, t):
    y = y.clone().requires_grad_(True)
    was = model.training; model.train()   # cuDNN LSTM backward needs train mode (no dropout/BN here, so results are identical)
    g = torch.autograd.grad(F.binary_cross_entropy_with_logits(model(y), t, reduction='sum'), y)[0]
    model.train(was)
    return g


def fgsm(model, y, t, pmax):
    return -math.sqrt(pmax / 2) * torch.sign(grad_y(model, y, t))   # 2N entries of +/-sqrt(pmax/2) -> power pmax


def pgd(model, y, t, pmax, T):
    d, mu = torch.zeros_like(y), 2.5 * math.sqrt(N * pmax) / T
    for _ in range(T):
        g = grad_y(model, y + d, t)
        d = project(d - mu * g / g.flatten(1).norm(dim=1).clamp_min(1e-12)[:, None, None], pmax)
    return d


def capc(model, ha, rng, kind, snr, hyp_src, t, pmax, T, S, chan=True):
    """Input-agnostic attack: one perturbation per block, optimised over S surrogate (x_p, w, h_p) draws.
    chan=True -> CA-PC-PGD (back-propagates through h_a); chan=False -> UPGD-noCh ablation."""
    B = len(ha)
    base = tg(rng, kind, np.repeat(snr, S), np.repeat(hyp_src, S))
    hrep, tt = ha.repeat_interleave(S, 0), torch.full((B * S,), float(t), device=DEV)
    d, mu = torch.zeros(B, 2, N, device=DEV), 2.5 * math.sqrt(N * pmax) / T
    for _ in range(T):
        d = d.clone().requires_grad_(True)
        dd = d.repeat_interleave(S, 0)
        y = base + (cmul(hrep, dd) if chan else dd)
        was = model.training; model.train()   # cuDNN LSTM backward needs train mode
        g = torch.autograd.grad(F.binary_cross_entropy_with_logits(model(y), tt, reduction='sum'), d)[0]
        model.train(was)
        d = project(d.detach() - mu * g / g.flatten(1).norm(dim=1).clamp_min(1e-12)[:, None, None], pmax)
    return d.detach()


def craft(attack, mode, victim, y, ha, rng, kind, sn, pmax, a):
    t = 0.0 if mode == 'md' else 1.0
    tt, m, n = torch.full((len(y),), t, device=DEV), victim.model, len(y)
    if attack == 'fgsm_d': return y + fgsm(m, y, tt, pmax)
    if attack == 'pgd_d': return y + pgd(m, y, tt, pmax, a.T)
    if attack == 'pgd_ota': return y + cmul(ha, pgd(m, y, tt, pmax, a.T))
    if attack in ('capc', 'upgd_noch'):
        d = capc(m, ha, rng, kind, np.full(n, sn), np.full(n, 1 if mode == 'md' else 0), t, pmax, a.T, a.S, chan=(attack == 'capc'))
        return y + cmul(ha, d)
    if attack == 'jam': return y + cmul(ha, torch.randn_like(y) * math.sqrt(pmax / 2))
    raise ValueError(attack)


# ---------------------------------------------------------------- detectors, calibration, evaluation
class Det:
    def __init__(s, name, model=None): s.name, s.model = name, model

    def stat(s, y):
        with torch.no_grad():
            out = []
            for i in range(0, len(y), 1024):
                yb = y[i:i + 1024]
                if s.model is not None:
                    out.append(s.model(yb))
                elif s.name == 'edr':                    # spectral-ratio detector: in-band / out-of-band power
                    P = torch.fft.fft(torch.complex(yb[:, 0], yb[:, 1]), dim=1).abs() ** 2
                    inb = torch.fft.fftfreq(yb.shape[2], device=yb.device).abs() < (1 + ROLL) / (2 * SPS)
                    out.append(P[:, inb].mean(1) / P[:, ~inb].mean(1))
                else:
                    out.append(yb.pow(2).sum(1).mean(1))
            return torch.cat(out).cpu().numpy()


def calibrate(dets, kind, snrs, rng, nval=2000):
    thr = {}
    for sn in snrs:
        y = tg(rng, kind, np.full(nval, sn), np.zeros(nval, int))
        for d in dets.values():
            thr[(d.name, sn)] = float(np.quantile(d.stat(y), 1 - PFA))
    return thr


def rate(d, thr, sn, y): return float((d.stat(y) > thr[(d.name, sn)]).mean())


def clean_eval(dets, thr, kind, sn, rng, n):
    y1 = tg(rng, kind, np.full(n, sn), np.ones(n, int))
    y0 = tg(rng, kind, np.full(n, sn), np.zeros(n, int))
    return {dn: {'pd': rate(d, thr, sn, y1), 'pfa': rate(d, thr, sn, y0)} for dn, d in dets.items()}


def run_attacks(dets, victims, thr, kind, sn, psrs, attacks, rng, a):
    y1 = tg(rng, kind, np.full(a.n, sn), np.ones(a.n, int))
    y0 = tg(rng, kind, np.full(a.n, sn), np.zeros(a.n, int))
    res = {}
    for psr in psrs:
        pmax = PP * 10 ** (psr / 10)
        ha_db = 10 * np.log10(np.abs(draw_h(rng, kind, 4000)) ** 2 / np.abs(draw_h(rng, kind, 4000)) ** 2)
        res[f'{psr}|realised_psr_p05_p50_p95'] = {k: float(psr + np.percentile(ha_db, q)) for k, q in (('p05', 5), ('p50', 50), ('p95', 95))}
        res[f'{psr}|pnr_db'] = {'nominal': float(psr + sn)}      # perturbation-to-noise ratio
        for v in victims:
            for at in attacks:
                for mode, y in (('md', y1), ('fa', y0)):
                    t0 = time.time()
                    ya = craft(at, mode, dets[v], y, hmat(draw_h(rng, kind, a.n)), rng, kind, sn, pmax, a)
                    ms = 1000 * (time.time() - t0) / len(y)
                    res[f'{psr}|{v}|{at}|{mode}'] = {dn: rate(d, thr, sn, ya) for dn, d in dets.items()}
                    res[f'{psr}|{v}|{at}|{mode}']['attack_ms_per_block'] = ms
        print(f'    [{kind}] snr={sn} psr={psr} done', flush=True)
    return res


# ---------------------------------------------------------------- experiment driver
ALL_ATT = ['fgsm_d', 'pgd_d', 'pgd_ota', 'upgd_noch', 'capc', 'jam']


def run(a):
    rng = np.random.default_rng(a.seed); torch.manual_seed(a.seed); os.makedirs(a.out, exist_ok=True)
    print('device:', DEV, flush=True)
    out, models, thrs, t0 = {}, {}, {}, time.time()
    snr_tr = np.arange(-20, 1, 2)
    for kind in a.channels:
        X = gen(rng, kind, rng.choice(snr_tr, a.ntrain), np.arange(a.ntrain) % 2)
        Y = (np.arange(a.ntrain) % 2).astype(np.float32)
        tt0 = time.time(); cnn = train(CNN(), X, Y, a.epochs); t_cnn = time.time() - tt0
        tt0 = time.time(); lstm = train(LSTM(), X, Y, a.epochs); t_lstm = time.time() - tt0
        models[kind] = (cnn, lstm, X, Y)
        out[kind] = {'train_time_s': {'cnn': t_cnn, 'lstm': t_lstm}}
        print(f'[{kind}] trained ({t_cnn:.0f}s / {t_lstm:.0f}s)', flush=True)

    for kind in a.channels:                                              # clean curves + attacks (matched)
        cnn, lstm, _, _ = models[kind]
        dets = {'ed': Det('ed'), 'edr': Det('edr'), 'cnn': Det('cnn', cnn), 'lstm': Det('lstm', lstm)}
        snrs = sorted(set(list(a.snrs) + [a.attack_snr]))
        thrs[kind] = calibrate(dets, kind, snrs, rng)
        yl = tg(rng, kind, np.full(500, a.attack_snr), np.ones(500, int))
        out[kind]['latency_ms_per_block'] = {}
        for dn, d in dets.items():
            tl0 = time.time(); d.stat(yl); out[kind]['latency_ms_per_block'][dn] = 1000 * (time.time() - tl0) / 500
        out[kind]['clean'] = {str(sn): clean_eval(dets, thrs[kind], kind, sn, rng, a.n) for sn in snrs}
        out[kind]['attack'] = run_attacks(dets, ['cnn', 'lstm'], thrs[kind], kind, a.attack_snr, a.psrs, ALL_ATT, rng, a)

    out['cross'] = {}                                                    # train channel A -> test channel B
    mid = a.psrs[len(a.psrs) // 2]
    for A in a.channels:
        cnn, lstm, _, _ = models[A]
        dets = {'ed': Det('ed'), 'edr': Det('edr'), 'cnn': Det('cnn', cnn), 'lstm': Det('lstm', lstm)}
        for B in a.channels:
            out['cross'][f'{A}->{B}'] = {
                'clean': clean_eval(dets, thrs[A], B, a.attack_snr, rng, a.n),     # tau calibrated on training channel
                'capc': run_attacks(dets, ['cnn', 'lstm'], thrs[A], B, a.attack_snr, [mid], ['capc'], rng, a)}

    if a.defence:                                                        # defences on one channel
        kind = a.defence_channel
        cnn, lstm, X, Y = models[kind]
        dets = {'ed': Det('ed'), 'edr': Det('edr'), 'cnn': Det('cnn', cnn), 'lstm': Det('lstm', lstm)}
        tr_psr = [-10, -5, 0]
        def at_adv(m, xb, yb):
            return xb + pgd(m, xb, 1 - yb, PP * 10 ** (np.random.choice(tr_psr) / 10), 5)   # digital PGD only (CA-PC-PGD stays unseen)
        for nm, cls in (('cnn', CNN), ('lstm', LSTM)):
            td0 = time.time(); dets[nm + '_at'] = Det(nm + '_at', train(cls(), X, Y, a.epochs, adv=at_adv)); out.setdefault('defence_time_s', {})[nm + '_at'] = time.time() - td0
            td0 = time.time()
            teacher = train(cls(), X, Y, a.epochs, T=a.Td)
            dets[nm + '_dd'] = Det(nm + '_dd', train(cls(), X, Y, a.epochs, teacher=teacher, T=a.Td)); out['defence_time_s'][nm + '_dd'] = time.time() - td0
        thr = calibrate(dets, kind, [a.attack_snr], rng)
        out['defence'] = {'channel': kind, 'clean': clean_eval(dets, thr, kind, a.attack_snr, rng, a.n),
                          'attack': run_attacks(dets, [d for d in dets if d not in ('ed', 'edr')], thr, kind, a.attack_snr, a.psrs, ['capc', 'pgd_d'], rng, a)}
        # masking check: compare white-box key  psr|cnn_dd|capc|md -> cnn_dd   vs   black-box key  psr|cnn|capc|md -> cnn_dd
    json.dump(out, open(os.path.join(a.out, f'seed{a.seed}.json'), 'w'), indent=1)
    import platform, scipy                                                # run metadata for the paper (not aggregated)
    meta = {'seed': a.seed, 'settings': {k: v for k, v in vars(a).items() if k not in ('cmd', 'a', 'b')},
            'device': str(DEV), 'gpu': torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
            'python': platform.python_version(), 'torch': torch.__version__, 'numpy': np.__version__, 'scipy': scipy.__version__,
            'cpu': platform.processor() or platform.machine(), 'runtime_min': (time.time() - t0) / 60}
    json.dump(meta, open(os.path.join(a.out, f'meta_seed{a.seed}.json'), 'w'), indent=1)
    print(f'done in {(time.time() - t0) / 60:.1f} min; metadata written to meta_seed{a.seed}.json')


# ---------------------------------------------------------------- aggregation and paired tests
def flatten(d, p=''):
    o = {}
    for k, v in d.items():
        if isinstance(v, dict): o.update(flatten(v, p + k + '/'))
        elif isinstance(v, (int, float)): o[p + k] = v
    return o


def load(folder):
    return [flatten(json.load(open(os.path.join(folder, f)))) for f in sorted(os.listdir(folder)) if f.startswith('seed') and f.endswith('.json')]


def aggregate(folder):
    from scipy import stats
    runs = load(folder)
    with open(os.path.join(folder, 'summary.csv'), 'w') as f:
        f.write('key,mean,ci95,n\n')
        for k in runs[0]:
            v = np.array([r[k] for r in runs if k in r]); n = len(v)
            ci = stats.t.ppf(.975, n - 1) * v.std(ddof=1) / math.sqrt(n) if n > 1 else float('nan')
            f.write(f'"{k}",{v.mean():.5f},{ci:.5f},{n}\n')
    print('wrote', os.path.join(folder, 'summary.csv'), 'from', len(runs), 'seeds')


def compare(folder, ka, kb):
    from scipy import stats
    runs = load(folder); a_ = np.array([r[ka] for r in runs]); b_ = np.array([r[kb] for r in runs]); d = a_ - b_
    print(f'mean diff {d.mean():+.4f}  paired t p={stats.ttest_rel(a_, b_).pvalue:.4g}  '
          f'Wilcoxon p={stats.wilcoxon(a_, b_).pvalue if np.any(d) else float("nan"):.4g}  Cohen dz={d.mean() / d.std(ddof=1):.2f}  n={len(d)}')
    print('Apply Holm correction across ALL pre-specified comparisons (state them in Section 3 before running).')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('cmd', choices=['run', 'aggregate', 'compare'])
    p.add_argument('--seed', type=int, default=0); p.add_argument('--out', default='results')
    p.add_argument('--channels', nargs='+', default=['awgn', 'rayleigh', 'rician'])
    p.add_argument('--snrs', nargs='+', type=int, default=list(range(-20, 1, 4)))
    p.add_argument('--attack_snr', type=int, default=-10)
    p.add_argument('--psrs', nargs='+', type=int, default=[-20, -15, -10, -5, 0])
    p.add_argument('--n', type=int, default=500); p.add_argument('--ntrain', type=int, default=30000)
    p.add_argument('--epochs', type=int, default=15); p.add_argument('--T', type=int, default=20); p.add_argument('--S', type=int, default=16)
    p.add_argument('--Td', type=float, default=20.0); p.add_argument('--defence', type=int, default=1)
    p.add_argument('--defence_channel', default='rayleigh'); p.add_argument('--quick', action='store_true')
    p.add_argument('--a', default=''); p.add_argument('--b', default='')
    a = p.parse_args()
    if a.quick: a.n, a.ntrain, a.epochs, a.T, a.S, a.psrs, a.snrs = 100, 4000, 3, 5, 4, [-10, 0], [-10, 0]
    if a.cmd == 'run': run(a)
    elif a.cmd == 'aggregate': aggregate(a.out)
    else: compare(a.out, a.a, a.b)
