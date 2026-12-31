# Adversarial robustness of deep learning-based spectrum sensing

Simulation code, per-seed results and analysis scripts for the paper
**"Adversarial Robustness of Deep Learning-Based Spectrum Sensing under Fading Channels and Power-Constrained Attacks:
A Cross-Channel Performance and Security Evaluation"** (manuscript submitted for publication; the full citation and DOI will be added after acceptance).

The study compares CNN and LSTM spectrum sensors with an energy detector (ED) and a classical spectral-ratio detector (SRD)
over AWGN, Rayleigh and Rician channels, under six power-constrained attacks (FGSM-D, PGD-D, PGD-OTA, UPGD-noCh,
CA-PC-PGD, JAM), with adversarial training and defensive distillation as defences. Everything is simulated; no hardware
experiment is included.

## Repository layout

| Path | Content |
|---|---|
| `src/adv_sensing_sim.py` | Simulator: signal and channel models, CNN/LSTM, ED/SRD, attacks, defences, evaluation (`run`, `aggregate`, `compare`) |
| `src/analyze.py` | Turns `results/seed*.json` into the tables and figures of the paper (Holm-corrected paired tests included) |
| `src/check_results.py` | Quick printout of key numbers from one seed file |
| `figures/make_curves.py` | Figures 1 and 3 (curves) from the raw per-seed results |
| `figures/make_figs.py` | Figures 2 and 4-8 (values transcribed from the paper's tables) |
| `results/` | Ten per-seed result files (`seed0.json` ... `seed9.json`) and run metadata (`meta_seed*.json`) |
| `analysis/tables.md` | Output of `analyze.py` for the Rayleigh channel at nominal PSR = 0 dB |

## Setup

Python 3.14.11 was used (3.10 or newer should work). Install the dependencies (the CPU build of PyTorch is enough):

```bash
pip install numpy scipy matplotlib
pip install torch --index-url https://download.pytorch.org/whl/cpu
# or, to match the exact versions of the paper:
pip install -r requirements.txt
```

## Reproducing the paper

All ten seeds were run with the default settings and the extended PSR grid (about 17.1 h in total on a CPU-only personal
computer; the GPU was deliberately not used):

```bash
# Windows (Command Prompt)
for %s in (0 1 2 3 4 5 6 7 8 9) do python src/adv_sensing_sim.py run --seed %s --out results --psrs -20 -15 -10 -5 0 5 10

# Linux / macOS
for s in 0 1 2 3 4 5 6 7 8 9; do python src/adv_sensing_sim.py run --seed $s --out results --psrs -20 -15 -10 -5 0 5 10; done
```

Then analyse and plot:

```bash
python src/analyze.py results --channel rayleigh --psr 0 --out analysis      # tables and figures
python src/adv_sensing_sim.py aggregate --out results                        # mean +/- 95% CI of every metric (summary.csv)
python figures/make_curves.py results figures/output                         # Figures 1 and 3
python figures/make_figs.py figures/output                                   # Figures 2 and 4-8
```

A fast smoke test (about 1 minute): `python src/adv_sensing_sim.py run --quick --seed 0 --out smoke`.
The simulator uses a GPU automatically if PyTorch can see one; the reported results were obtained on the CPU.

## Main settings (see Table 2 of the paper)

QPSK with a root-raised-cosine pulse, N = 256 samples, SNR from -20 to 0 dB (attacks at -10 dB), +/-1 dB noise-power
uncertainty, target false-alarm probability 0.05, Rician K = 3, 30,000 training blocks per channel, 500 test blocks per
hypothesis per seed, attack budgets at nominal PSR in {-20, -15, -10, -5, 0, 5, 10} dB, ten seeds.

## Reproducibility notes

* Results are reproducible in distribution, not bit-for-bit: PyTorch versions, hardware and threading can change low-level
  numerical results. The seed files used in the paper are provided in `results/`.
* `figures/make_figs.py` plots values copied from the paper's tables, so regenerate those tables with `src/analyze.py`
  first if you change any setting.
* Run times in `results/meta_seed*.json` include periods when the machine was used for other work.

## Responsible use

The code simulates attacks on spectrum sensors for research on defences. It does not transmit anything. Do not use it to
interfere with real spectrum users.

## AI assistance

Parts of this code that were not able to run successfully during simulation were carefully selected and re-run by AI assistant guidance. The authors reviewed and tested the code and take responsibility for it.

## Licence and citation

Released under the MIT licence (see `LICENSE`). Please cite the paper and the archived release (see `CITATION.cff`).
