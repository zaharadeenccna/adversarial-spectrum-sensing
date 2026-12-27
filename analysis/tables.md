# Analysis of 10 seed(s) in results

## Table A. Clean Pd and realised Pfa at SNR = -10 dB (target Pfa 0.05)

| Channel | Detector | Pd | Pfa |
|---|---|---|---|
| awgn | ED | 0.177 +/- 0.020 | 0.044 +/- 0.005 |
| awgn | SRD | 0.639 +/- 0.010 | 0.052 +/- 0.007 |
| awgn | CNN | 0.705 +/- 0.016 | 0.050 +/- 0.010 |
| awgn | LSTM | 0.472 +/- 0.037 | 0.051 +/- 0.007 |
| rayleigh | ED | 0.202 +/- 0.009 | 0.054 +/- 0.008 |
| rayleigh | SRD | 0.479 +/- 0.018 | 0.048 +/- 0.005 |
| rayleigh | CNN | 0.491 +/- 0.015 | 0.052 +/- 0.007 |
| rayleigh | LSTM | 0.403 +/- 0.016 | 0.047 +/- 0.006 |
| rician | ED | 0.188 +/- 0.013 | 0.043 +/- 0.006 |
| rician | SRD | 0.534 +/- 0.018 | 0.054 +/- 0.008 |
| rician | CNN | 0.558 +/- 0.018 | 0.053 +/- 0.009 |
| rician | LSTM | 0.438 +/- 0.018 | 0.054 +/- 0.007 |

## Table B. Critical PSR (dB): smallest PSR with Pd < 0.5 (white-box victim, SNR -10 dB). (x/n) = seeds where it was reached

| Attack | CNN awgn | CNN rayleigh | CNN rician | LSTM awgn | LSTM rayleigh | LSTM rician |
|---|---|---|---|---|---|---|
| FGSM-D | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) |
| PGD-D | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) |
| PGD-OTA | -20.0 (10/10) | -13.8 (9/10) | 9.3 (3/10) | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) |
| UPGD-noCh | -0.1 (10/10) | -17.1 (10/10) | -2.4 (10/10) | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) |
| CA-PC-PGD | -0.0 (10/10) | -17.4 (10/10) | -3.1 (10/10) | -20.0 (10/10) | -20.0 (10/10) | -20.0 (10/10) |
| JAM | 8.0 (9/10) | -16.2 (10/10) | 3.4 (10/10) | -19.9 (10/10) | -20.0 (10/10) | -20.0 (10/10) |

## Table C. Pd under missed-detection attacks at nominal PSR = 0 dB (white-box)

| Attack | CNN awgn | CNN rayleigh | CNN rician | LSTM awgn | LSTM rayleigh | LSTM rician |
|---|---|---|---|---|---|---|
| FGSM-D | 0.000 +/- 0.000 | 0.004 +/- 0.002 | 0.000 +/- 0.001 | 0.000 +/- 0.000 | 0.016 +/- 0.006 | 0.004 +/- 0.002 |
| PGD-D | 0.000 +/- 0.000 | 0.000 +/- 0.000 | 0.000 +/- 0.000 | 0.000 +/- 0.000 | 0.000 +/- 0.000 | 0.000 +/- 0.000 |
| PGD-OTA | 0.000 +/- 0.000 | 0.548 +/- 0.015 | 0.559 +/- 0.020 | 0.000 +/- 0.000 | 0.474 +/- 0.024 | 0.489 +/- 0.013 |
| UPGD-noCh | 0.512 +/- 0.025 | 0.401 +/- 0.016 | 0.449 +/- 0.013 | 0.083 +/- 0.013 | 0.264 +/- 0.015 | 0.248 +/- 0.017 |
| CA-PC-PGD | 0.510 +/- 0.019 | 0.396 +/- 0.016 | 0.426 +/- 0.017 | 0.083 +/- 0.013 | 0.196 +/- 0.016 | 0.168 +/- 0.019 |
| JAM | 0.666 +/- 0.017 | 0.467 +/- 0.017 | 0.538 +/- 0.014 | 0.389 +/- 0.036 | 0.385 +/- 0.017 | 0.426 +/- 0.016 |

## Table D. Pfa under false-alarm attacks crafted against the CNN, PSR = 0 dB

| Channel | Attack | ED | SRD | CNN | LSTM |
|---|---|---|---|---|---|
| awgn | PGD-D | 0.051 +/- 0.012 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 1.000 +/- 0.000 |
| awgn | CA-PC-PGD | 0.181 +/- 0.013 | 0.560 +/- 0.024 | 0.719 +/- 0.026 | 0.454 +/- 0.038 |
| awgn | JAM | 0.177 +/- 0.012 | 0.051 +/- 0.008 | 0.063 +/- 0.008 | 0.051 +/- 0.009 |
| rayleigh | PGD-D | 0.044 +/- 0.013 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 1.000 +/- 0.000 |
| rayleigh | CA-PC-PGD | 0.204 +/- 0.022 | 0.447 +/- 0.024 | 0.519 +/- 0.014 | 0.425 +/- 0.017 |
| rayleigh | JAM | 0.196 +/- 0.014 | 0.051 +/- 0.009 | 0.053 +/- 0.004 | 0.059 +/- 0.007 |
| rician | PGD-D | 0.043 +/- 0.010 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 1.000 +/- 0.000 |
| rician | CA-PC-PGD | 0.192 +/- 0.021 | 0.505 +/- 0.020 | 0.601 +/- 0.026 | 0.462 +/- 0.022 |
| rician | JAM | 0.188 +/- 0.020 | 0.044 +/- 0.006 | 0.055 +/- 0.009 | 0.054 +/- 0.009 |

## Table E. Transfer: Pd of each detector under missed-detection attacks crafted on the victim, PSR = 0 dB

| Channel | Source | Attack | ED | SRD | CNN | LSTM |
|---|---|---|---|---|---|---|
| awgn | crafted on CNN | PGD-D | 0.009 +/- 0.004 | 0.000 +/- 0.000 | 0.000 +/- 0.000 | 0.000 +/- 0.000 |
| awgn | crafted on CNN | CA-PC-PGD | 0.375 +/- 0.021 | 0.379 +/- 0.026 | 0.510 +/- 0.019 | 0.302 +/- 0.029 |
| awgn | crafted on LSTM | PGD-D | 0.220 +/- 0.018 | 0.000 +/- 0.000 | 0.002 +/- 0.001 | 0.000 +/- 0.000 |
| awgn | crafted on LSTM | CA-PC-PGD | 0.375 +/- 0.024 | 0.364 +/- 0.025 | 0.535 +/- 0.022 | 0.083 +/- 0.013 |
| rayleigh | crafted on CNN | PGD-D | 0.157 +/- 0.021 | 0.008 +/- 0.003 | 0.000 +/- 0.000 | 0.009 +/- 0.004 |
| rayleigh | crafted on CNN | CA-PC-PGD | 0.375 +/- 0.018 | 0.371 +/- 0.010 | 0.396 +/- 0.016 | 0.342 +/- 0.013 |
| rayleigh | crafted on LSTM | PGD-D | 0.162 +/- 0.026 | 0.014 +/- 0.004 | 0.024 +/- 0.008 | 0.000 +/- 0.000 |
| rayleigh | crafted on LSTM | CA-PC-PGD | 0.366 +/- 0.026 | 0.354 +/- 0.017 | 0.393 +/- 0.017 | 0.196 +/- 0.016 |
| rician | crafted on CNN | PGD-D | 0.069 +/- 0.022 | 0.000 +/- 0.000 | 0.000 +/- 0.000 | 0.000 +/- 0.001 |
| rician | crafted on CNN | CA-PC-PGD | 0.373 +/- 0.023 | 0.386 +/- 0.014 | 0.426 +/- 0.017 | 0.356 +/- 0.015 |
| rician | crafted on LSTM | PGD-D | 0.169 +/- 0.025 | 0.002 +/- 0.001 | 0.007 +/- 0.003 | 0.000 +/- 0.000 |
| rician | crafted on LSTM | CA-PC-PGD | 0.376 +/- 0.020 | 0.372 +/- 0.019 | 0.444 +/- 0.020 | 0.168 +/- 0.019 |

## Table F. Train->test channel mismatch, clean (threshold calibrated on the training channel)

| Train->Test | CNN Pd | CNN Pfa | LSTM Pd | LSTM Pfa |
|---|---|---|---|---|
| awgn->awgn | 0.709 +/- 0.016 | 0.050 +/- 0.010 | 0.453 +/- 0.032 | 0.046 +/- 0.008 |
| awgn->rayleigh | 0.505 +/- 0.021 | 0.051 +/- 0.007 | 0.396 +/- 0.020 | 0.053 +/- 0.008 |
| awgn->rician | 0.599 +/- 0.018 | 0.047 +/- 0.007 | 0.434 +/- 0.022 | 0.048 +/- 0.004 |
| rayleigh->awgn | 0.660 +/- 0.019 | 0.051 +/- 0.009 | 0.484 +/- 0.026 | 0.049 +/- 0.009 |
| rayleigh->rayleigh | 0.505 +/- 0.017 | 0.053 +/- 0.004 | 0.420 +/- 0.017 | 0.058 +/- 0.009 |
| rayleigh->rician | 0.574 +/- 0.026 | 0.052 +/- 0.007 | 0.453 +/- 0.022 | 0.056 +/- 0.010 |
| rician->awgn | 0.667 +/- 0.013 | 0.048 +/- 0.007 | 0.487 +/- 0.020 | 0.051 +/- 0.009 |
| rician->rayleigh | 0.502 +/- 0.019 | 0.049 +/- 0.008 | 0.418 +/- 0.021 | 0.044 +/- 0.007 |
| rician->rician | 0.564 +/- 0.025 | 0.046 +/- 0.008 | 0.450 +/- 0.018 | 0.050 +/- 0.005 |

## Table G. Defences on rayleigh, SNR -10 dB, PSR 0 dB (Pd; black-box = CA-PC-PGD crafted on the undefended model)

| Model | Clean Pd | Clean Pfa | Pd PGD-D (white-box) | Pd CA-PC-PGD (white-box) | Pd CA-PC-PGD (black-box) |
|---|---|---|---|---|---|
| CNN original | 0.496 +/- 0.025 | 0.052 +/- 0.007 | 0.000 +/- 0.000 | 0.396 +/- 0.019 | n/a |
| CNN + AT | 0.020 +/- 0.027 | 0.009 +/- 0.011 | 0.001 +/- 0.003 | 0.015 +/- 0.022 | 0.018 +/- 0.024 |
| CNN + DD | 0.514 +/- 0.027 | 0.049 +/- 0.009 | 0.000 +/- 0.001 | 0.449 +/- 0.020 | 0.433 +/- 0.021 |
| LSTM original | 0.398 +/- 0.024 | 0.051 +/- 0.007 | 0.000 +/- 0.000 | 0.192 +/- 0.015 | n/a |
| LSTM + AT | 0.129 +/- 0.030 | 0.050 +/- 0.011 | 0.000 +/- 0.000 | 0.003 +/- 0.003 | 0.173 +/- 0.073 |
| LSTM + DD | 0.289 +/- 0.025 | 0.049 +/- 0.006 | 0.000 +/- 0.000 | 0.124 +/- 0.017 | 0.166 +/- 0.016 |

Gradient-masking check: if black-box Pd is LOWER than white-box Pd for a defended model, the defence is masking gradients.

## Table H. Overhead (median over seeds). Latency is amortised over a batch of 500 blocks.

| Channel | CNN train (s) | LSTM train (s) | CNN latency (ms/block) | LSTM latency (ms/block) | CA-PC-PGD (ms/block) | PGD-D (ms/block) |
|---|---|---|---|---|---|---|
| awgn | 35 | 10 | 0.0333 | 0.0061 | 26.32 | 1.25 |
| rayleigh | 35 | 10 | 0.0316 | 0.0032 | 27.26 | 1.22 |
| rician | 36 | 10 | 0.0447 | 0.0063 | 26.33 | 1.26 |

## Table I. Pre-specified paired comparisons (rayleigh, PSR 0 dB, SNR -10 dB). Difference in Pd; Holm correction applied to the t-test p-values across all rows

| Comparison | Mean diff | t-test p | Holm-adjusted p | Wilcoxon p | Cohen's dz |
|---|---|---|---|---|---|
| CA-PC-PGD vs PGD-OTA (CNN) | -0.153 | 2.74e-08 | 1.37e-07 | 0.00195 | -5.58 |
| CA-PC-PGD vs UPGD-noCh (CNN) | -0.006 | 0.342 | 0.342 | 0.641 | -0.32 |
| CA-PC-PGD vs JAM (CNN) | -0.071 | 9.59e-08 | 2.88e-07 | 0.00195 | -4.83 |
| PGD-D vs PGD-OTA (CNN) | -0.548 | 2.22e-14 | 1.55e-13 | 0.00195 | -26.84 |
| CNN vs LSTM under CA-PC-PGD | +0.200 | 2.75e-08 | 1.37e-07 | 0.00195 | 5.58 |
| CNN+AT vs CNN under CA-PC-PGD | -0.381 | 1.9e-10 | 1.14e-09 | 0.00195 | -9.77 |
| CNN+DD vs CNN under CA-PC-PGD | +0.053 | 3.16e-05 | 6.33e-05 | 0.00195 | 2.42 |

## Table J (CNN). Mean Pd versus nominal PSR (dB), white-box, SNR -10 dB

| Channel | Attack | -20 | -15 | -10 | -5 | 0 | 5 | 10 |
|---|---|---|---|---|---|---|---|---|
| awgn | CA-PC-PGD | 0.708 | 0.711 | 0.713 | 0.688 | 0.510 | 0.069 | 0.000 |
| awgn | UPGD-noCh | 0.706 | 0.709 | 0.711 | 0.675 | 0.512 | 0.072 | 0.000 |
| awgn | PGD-OTA | 0.311 | 0.094 | 0.005 | 0.000 | 0.000 | 0.000 | 0.000 |
| awgn | JAM | 0.705 | 0.706 | 0.702 | 0.693 | 0.666 | 0.599 | 0.449 |
| rayleigh | CA-PC-PGD | 0.489 | 0.488 | 0.487 | 0.463 | 0.396 | 0.237 | 0.107 |
| rayleigh | UPGD-noCh | 0.490 | 0.495 | 0.496 | 0.483 | 0.401 | 0.238 | 0.115 |
| rayleigh | PGD-OTA | 0.500 | 0.510 | 0.513 | 0.527 | 0.548 | 0.534 | 0.478 |
| rayleigh | JAM | 0.490 | 0.487 | 0.488 | 0.484 | 0.467 | 0.420 | 0.342 |
| rician | CA-PC-PGD | 0.572 | 0.570 | 0.567 | 0.546 | 0.426 | 0.193 | 0.045 |
| rician | UPGD-noCh | 0.571 | 0.574 | 0.577 | 0.553 | 0.449 | 0.198 | 0.049 |
| rician | PGD-OTA | 0.566 | 0.554 | 0.553 | 0.550 | 0.559 | 0.591 | 0.511 |
| rician | JAM | 0.571 | 0.568 | 0.570 | 0.557 | 0.538 | 0.483 | 0.375 |

## Table J (LSTM). Mean Pd versus nominal PSR (dB), white-box, SNR -10 dB

| Channel | Attack | -20 | -15 | -10 | -5 | 0 | 5 | 10 |
|---|---|---|---|---|---|---|---|---|
| awgn | CA-PC-PGD | 0.411 | 0.384 | 0.335 | 0.240 | 0.083 | 0.000 | 0.000 |
| awgn | UPGD-noCh | 0.411 | 0.384 | 0.336 | 0.244 | 0.083 | 0.000 | 0.000 |
| awgn | PGD-OTA | 0.148 | 0.038 | 0.001 | 0.000 | 0.000 | 0.000 | 0.000 |
| awgn | JAM | 0.442 | 0.441 | 0.433 | 0.425 | 0.389 | 0.297 | 0.149 |
| rayleigh | CA-PC-PGD | 0.400 | 0.388 | 0.355 | 0.297 | 0.196 | 0.094 | 0.038 |
| rayleigh | UPGD-noCh | 0.416 | 0.413 | 0.408 | 0.369 | 0.264 | 0.151 | 0.071 |
| rayleigh | PGD-OTA | 0.423 | 0.436 | 0.440 | 0.467 | 0.474 | 0.438 | 0.289 |
| rayleigh | JAM | 0.414 | 0.412 | 0.411 | 0.402 | 0.385 | 0.347 | 0.276 |
| rician | CA-PC-PGD | 0.440 | 0.430 | 0.391 | 0.311 | 0.168 | 0.053 | 0.009 |
| rician | UPGD-noCh | 0.456 | 0.456 | 0.448 | 0.394 | 0.248 | 0.103 | 0.035 |
| rician | PGD-OTA | 0.457 | 0.469 | 0.466 | 0.497 | 0.489 | 0.456 | 0.312 |
| rician | JAM | 0.455 | 0.455 | 0.454 | 0.447 | 0.426 | 0.366 | 0.256 |

## Table K. Relative critical PSR (dB): smallest PSR at which Pd falls below HALF of the clean Pd of the same model. (x/n) = seeds where reached

| Attack | CNN awgn | CNN rayleigh | CNN rician | LSTM awgn | LSTM rayleigh | LSTM rician |
|---|---|---|---|---|---|---|
| FGSM-D | -18.9 (10/10) | -15.9 (10/10) | -16.7 (10/10) | -19.8 (10/10) | -15.4 (10/10) | -16.7 (10/10) |
| PGD-D | -19.9 (10/10) | -18.8 (10/10) | -19.4 (10/10) | -20.0 (10/10) | -18.9 (10/10) | -19.7 (10/10) |
| PGD-OTA | -19.9 (10/10) | >10 (0/10) | >10 (0/10) | -20.0 (10/10) | >10 (0/10) | 9.9 (1/10) |
| UPGD-noCh | 1.8 (10/10) | 4.8 (10/10) | 3.4 (10/10) | -5.2 (10/10) | 2.7 (10/10) | 0.9 (10/10) |
| CA-PC-PGD | 1.8 (10/10) | 4.8 (10/10) | 3.2 (10/10) | -5.3 (10/10) | -0.2 (10/10) | -1.8 (10/10) |
| JAM | >10 (0/10) | >10 (0/10) | >10 (0/10) | 7.0 (10/10) | >10 (0/10) | 9.6 (2/10) |

## Table L. Pd under CA-PC-PGD at nominal PSR -5 dB, by train->test channel (white-box victim)

| Train->Test | CNN | LSTM |
|---|---|---|
| awgn->awgn | 0.680 +/- 0.019 | 0.236 +/- 0.034 |
| awgn->rayleigh | 0.487 +/- 0.014 | 0.279 +/- 0.023 |
| awgn->rician | 0.577 +/- 0.025 | 0.281 +/- 0.032 |
| rayleigh->awgn | 0.632 +/- 0.015 | 0.251 +/- 0.034 |
| rayleigh->rayleigh | 0.477 +/- 0.014 | 0.302 +/- 0.019 |
| rayleigh->rician | 0.538 +/- 0.022 | 0.297 +/- 0.030 |
| rician->awgn | 0.624 +/- 0.029 | 0.267 +/- 0.027 |
| rician->rayleigh | 0.477 +/- 0.026 | 0.307 +/- 0.023 |
| rician->rician | 0.541 +/- 0.016 | 0.302 +/- 0.020 |

## Table M. Exploratory paired comparisons, all channels and both victims (PSR 0 dB). Holm correction across all 18 rows

| Comparison | Mean diff in Pd | t-test p | Holm-adjusted p |
|---|---|---|---|
| awgn, CNN: CA-PC-PGD vs UPGD-noCh | -0.002 | 0.796 | 1 |
| awgn, CNN: CA-PC-PGD vs JAM | -0.156 | 1.71e-10 | 2.56e-09 |
| awgn, CNN: UPGD-noCh vs JAM | -0.155 | 2.35e-08 | 2.19e-07 |
| awgn, LSTM: CA-PC-PGD vs UPGD-noCh | +0.000 | 0.95 | 1 |
| awgn, LSTM: CA-PC-PGD vs JAM | -0.305 | 1.66e-09 | 2.16e-08 |
| awgn, LSTM: UPGD-noCh vs JAM | -0.306 | 2.79e-09 | 3.34e-08 |
| rayleigh, CNN: CA-PC-PGD vs UPGD-noCh | -0.006 | 0.342 | 1 |
| rayleigh, CNN: CA-PC-PGD vs JAM | -0.071 | 9.59e-08 | 6.72e-07 |
| rayleigh, CNN: UPGD-noCh vs JAM | -0.066 | 2.19e-08 | 2.19e-07 |
| rayleigh, LSTM: CA-PC-PGD vs UPGD-noCh | -0.067 | 1.77e-06 | 1.06e-05 |
| rayleigh, LSTM: CA-PC-PGD vs JAM | -0.189 | 3.57e-11 | 6.07e-10 |
| rayleigh, LSTM: UPGD-noCh vs JAM | -0.122 | 5.31e-08 | 4.25e-07 |
| rician, CNN: CA-PC-PGD vs UPGD-noCh | -0.023 | 0.000395 | 0.00158 |
| rician, CNN: CA-PC-PGD vs JAM | -0.111 | 3.34e-10 | 4.68e-09 |
| rician, CNN: UPGD-noCh vs JAM | -0.089 | 1.31e-10 | 2.1e-09 |
| rician, LSTM: CA-PC-PGD vs UPGD-noCh | -0.080 | 2.82e-05 | 0.000141 |
| rician, LSTM: CA-PC-PGD vs JAM | -0.258 | 1.73e-11 | 3.11e-10 |
| rician, LSTM: UPGD-noCh vs JAM | -0.178 | 3.14e-09 | 3.46e-08 |
