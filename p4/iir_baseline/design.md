# IIR band-pass baseline (P4 Gate A) - design report

Butterworth 2nd-order HP 0.5 Hz + 2nd-order LP 150.0 Hz, fs 360 Hz, DF-I biquads, coefficients Q16 (18-bit), states with G = 7 extra fraction bits (25-bit).

| coef | float | Q16 integer |
|---|---|---|
| bH0 | +0.99384833 | 65133 |
| bH1 | -1.98769666 | -130266 |
| bH2 | +0.99384833 | 65133 |
| -aH1 | +1.98765881 | 130263 |
| -aH2 | -0.98773450 | -64732 |
| bL0 | +0.68930617 | 45174 |
| bL1 | +1.37861234 | 90349 |
| bL2 | +0.68930617 | 45174 |
| -aL1 | -1.27963242 | -83862 |
| -aL2 | -0.47759225 | -31299 |

| f Hz | float dB | integer model dB | group delay (samples, float) |
|---|---|---|---|
| 0.05 | -40.00 | -38.97 | 163.8 |
| 0.1 | -27.97 | -27.96 | 168.5 |
| 0.2 | -16.03 | -16.08 | 183.5 |
| 0.3 | -9.40 | -9.44 | 195.3 |
| 0.5 | -3.01 | -3.02 | 162.2 |
| 0.67 | -1.17 | -1.16 | 107.4 |
| 1.0 | -0.26 | -0.25 | 47.9 |
| 5.0 | -0.00 | +0.00 | 1.8 |
| 20.0 | -0.00 | -0.00 | 0.3 |
| 40.0 | -0.00 | -0.00 | 0.2 |
| 100.0 | -0.04 | -0.05 | 0.5 |
| 140.0 | -1.12 | -1.12 | 1.9 |
| 145.0 | -1.82 | -1.82 | 2.4 |
| 150.0 | -3.01 | -3.01 | 2.8 |
| 160.0 | -8.02 | -8.01 | 3.3 |
| 170.0 | -19.49 | -19.49 | 2.9 |
| 178.0 | -47.45 | -47.30 | 2.7 |

Integer vs float cascade on a 20 000-sample test signal: SNR of the integer output = 49.6 dB (max |error| 15.6 LSB). model() == model_fast(): True.
Cross-correlation lag of the output vs the input (test signal): 0 samples; declared DELAY = 0.
