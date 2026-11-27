# IIR baseline vs multirate vs Kaiser 1057 - FULL dataset (1440 cases, scored like 29_multirate_bpf)

Cases: 1440. IIR = bit-exact integer model of iir_baseline\hw\iir_bpf.vhd. Multirate and Kaiser = their own result files. em = raw NSTDB em noise without the per-segment offsets (see P5).

## SNR improvement per noise (dB, mean over records of the mean over levels)

| filter | em | ma | bw | syn | real mean (em, ma, bw) |
|---|---|---|---|---|---|
| BPF Kaiser 1057 0.5-150 | +1.92 | +6.77 | +16.13 | +2.51 | +8.27 |
| Multirate BPF 0.5-150 (core model) | +1.96 | +6.82 | +16.14 | +2.58 | +8.31 |
| IIR Butterworth 0.5-150 (core model) | +0.12 | +4.07 | +11.27 | -2.14 | +5.15 |

Paired IIR - Multirate BPF 0.5-150 (core model): mean -3.465 dB, median -2.445, IIR better in 0 % of cases, Wilcoxon p = 6.1e-237.

Paired IIR - BPF Kaiser 1057 0.5-150: mean -3.425 dB, median -2.418, IIR better in 0 % of cases, Wilcoxon p = 6.7e-237.

## All measures (mean over all cases)

| measure | BPF Kaiser 1057 0.5-150 | Multirate BPF 0.5-150 (core model) | IIR Butterworth 0.5-150 (core model) |
|---|---|---|---|
| SNR_imp | 7.12 | 7.16 | 3.70 |
| output SNR | 7.04 | 7.08 | 3.61 |
| PRD % | 85.0 | 84.5 | 100.7 |
| corr | 0.811 | 0.811 | 0.768 |
| QRS corr | 0.963 | 0.963 | 0.956 |
| R F1 | 0.912 | 0.912 | 0.909 |
| P kept | 0.89 | 0.89 | 0.93 |
| T kept | 0.91 | 0.91 | 0.87 |
| fidelity dB | 24.89 | 24.81 | 11.97 |
| P kept clean | 0.997 | 0.996 | 1.020 |
| T kept clean | 0.998 | 0.997 | 0.956 |

IIR declared delay 0 sample(s); delay flags (estimated vs declared off by > tolerance): 0 of 1440 cases; estimated delays seen: [0].
