# Merged chains (ONE bitstream per chain): hardware and power

Nexys A7-100T, 100 MHz. u_core = the whole chain (stages + the 128-word FIFOs between them; the UART and the 2048-word FIFOs of the test top are not counted). Power = Vivado report_power with SAIF from a gate-level simulation of the routed chain on new-data raw noisy input - an ESTIMATE, not a meter reading. Energy / sample = u_core mW x clock cycles per sample in the SAIF window x 10 ns.

| chain | LUT | FF | BRAM36 | DSP | WNS ns | cycles / sample | u_core mW real / synth | nJ / sample real / synth | uW at 360 Hz | per stage mW (real) | gate-level mismatches |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C7 MR -> notch 60/120 | 743 | 596 | 0.5 | 2 | +1.578 | 71.36 | 7.189 / 7.165 | 5.13 / 5.113 | 1.847 | mr 5.366, n60 1.626 | 0 |
| C8 MR -> notch 50/100 | 746 | 596 | 0.5 | 2 | +1.126 | 71.36 | 7.172 / 7.161 | 5.118 / 5.11 | 1.842 | mr 5.35, n50 1.636 | 0 |
| C9 MR -> notch 60/120 -> db6 J8 streaming | 1980 | 1710 | 6.5 | 3 | +0.299 | 163.08 | 20.923 / 20.915 | 34.121 / 34.108 | 12.284 | mr 3.178, n60 1.038, db6s 16.394 | 0 |
| C10 MR -> notch 50/100 -> db6 J8 streaming | 1981 | 1710 | 6.5 | 3 | +0.589 | 163.08 | 20.819 / 20.813 | 33.952 / 33.942 | 12.223 | mr 3.127, n50 1.045, db6s 16.35 | 0 |
