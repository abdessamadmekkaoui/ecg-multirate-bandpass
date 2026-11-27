# Multirate band-pass 0.5-150 Hz - BOARD run (2026-11-09)

Board: Nexys A7-100T, bitstream `hw\mr.bit` (ecg_mr_top: UART 1 Mbaud, FIFOs 2048, u_fir = mr_bpf), COM4.
Test set = the band-pass bench, same as the other 5 band-pass cores on the board (15_bpf_board_quality):
5 records (100, 118, 119, 124, 200) x 5 noises (real e24 / e18 / e12, synthetic 10 / 0 dB), noisy + clean,
cleaned reference = 49 signals x 650 000 samples = 31.85 million samples.

Procedure (`board_run.py`): 2016 zeros (56 x 36) before each signal + zero tail so each block is a multiple of 36
samples, so every signal starts from the reset state of the integer model. 20 s per signal, 16.8 min in total.
Raw outputs: `board_out\<sha1>.npy`, per-signal log: `board_out\run_log.json`, console: `board_run.log`.

## Result: board = integer model, 0 mismatches on all 49 signals

Scored by the same bench (`score_board.py` -> `board_vs_sim.csv`, `board_vs_sim_summary.json`, `board_table.md`):

| filter | result | SNR_imp all | real / synth | same-chain real / synth | output SNR real / synth | RMSE uV real / synth | PRD % real / synth | corr real / synth | QRS corr | fidelity dB | P / T kept clean | delay |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| multirate | sim integer | 7.581 | 10.007 / 3.943 | 11.20 / 4.77 | 8.82 / 9.21 | 146.4 / 143.2 | 42.18 / 39.73 | 0.9108 / 0.9191 | 0.9871 | 25.75 | 0.985 / 0.998 | 588 |
| multirate | **board** | **7.581** | **10.007 / 3.943** | 11.20 / 4.77 | 8.82 / 9.21 | 146.4 / 143.2 | 42.18 / 39.73 | 0.9108 / 0.9191 | 0.9871 | 25.75 | 0.985 / 0.998 | 588 |
| kaiser 1057 | board (15_bpf_board_quality) | 7.520 | 9.971 / 3.845 | 11.15 / 4.65 | 8.78 / 9.11 | 147.1 / 144.9 | 42.39 / 40.20 | 0.9101 / 0.9176 | 0.9868 | 25.92 | 0.990 / 0.998 | 528 |

- Delay measured on the board output: 588 samples = 1.63 s, as designed.
- Multirate on the board: +0.06 dB vs Kaiser on the board (real +0.04, synth +0.10), fidelity -0.17 dB.
- Power / energy unchanged (Vivado SAIF estimate, RESULTS.md): 3.25 nJ/sample vs 63.8 for the Kaiser.
- Full 1440-case dataset NOT run on the board (user: 5 records only, no time).
