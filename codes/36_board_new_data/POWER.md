# Hardware and power of the board cores (new-dataset switching activity)

Nexys A7-100T (xc7a100t), 100 MHz. Numbers are for the filter core only (the UART and the sample FIFOs of the test top are not counted). Power = Vivado report_power with SAIF from a gate-level simulation of the routed core on new-data input (real = BUT QDB 100001 class-2 segment, synth = all 7 noises mixed at 6 dB) - an ESTIMATE, not a meter reading (the board has no power monitor). Energy per sample = core mW x busy cycles x 10 ns; uW at 360 Hz = energy x 360.

## Each core

| core | LUT | FF | BRAM36 | DSP | WNS ns | busy cycles / sample | core mW real / synth | nJ / sample real / synth | uW at 360 Hz | gate-level mismatches |
|---|---|---|---|---|---|---|---|---|---|---|
| multirate band-pass | 493 | 298 | 0.5 | 1 | +1.056 | 50.36 | 6.609 / 6.49 | 3.328 / 3.27 | 1.198 | 0 |
| LMS 60/120 mu 2^-10 | 440 | 450 | 0 | 0 | +0.319 | 38 | 3.939 / 3.849 | 1.4968 / 1.4626 | 0.539 | 0 |
| ADTF L5 a1/16 | 311 | 277 | 0 | 1 | +1.719 | 14 | 2.405 / 2.498 | 0.3367 / 0.3497 | 0.121 | 0 |
| DWT db4 J4 SURE (sort core) | 2081 | 1940 | 6.5 | 1 | +0.080 | 166 | 20.784 / 20.824 | 34.5014 / 34.8802 | 12.421 | 0 |
| DWT db6 J8 SURE, low band deleted | 2446 | 2444 | 12 | 1 | +0.102 | 182.18 | 33.265 / 33.345 | 60.6022 / 61.1281 | 21.817 | 0 |
| F1 morphological | 743 | 115 | 0 | 0 | +0.409 | 369 | 3.784 / 3.8 | 13.963 / 14.022 | 5.027 | 0 |
| SWT db4 J4 SURE (new core) | 1759 | 1481 | 22.5 | 1 | +0.284 | 650.29 | 51.068 / 51.138 | 332.0901 / 336.5545 | 119.552 | 0 |

## Chains (cores in series: sum of the cores)

| chain | LUT | FF | BRAM36 | DSP | nJ / sample real / synth | uW at 360 Hz (real) |
|---|---|---|---|---|---|---|
| C1 MR -> db4 J4 | 2574 | 2238 | 7 | 2 | 37.829 / 38.150 | 13.619 |
| C2 MR -> LMS | 933 | 748 | 0.5 | 1 | 4.825 / 4.733 | 1.737 |
| C3 MR -> LMS -> db4 J4 | 3014 | 2688 | 7 | 2 | 39.326 / 39.613 | 14.157 |
| C4 MR -> LMS -> SWT db4 J4 | 2692 | 2229 | 23 | 2 | 336.915 / 341.287 | 121.289 |
| C5 MR -> ADTF -> db4 J4 | 2885 | 2515 | 7 | 3 | 38.166 / 38.500 | 13.740 |
| C6 MR -> LMS -> ADTF -> db4 J4 | 3325 | 2965 | 7 | 3 | 39.663 / 39.962 | 14.279 |
