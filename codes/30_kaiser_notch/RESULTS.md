# Kaiser 1057 (0.5-150 Hz) + IIR notch 60/120 Hz: hardware (2026-11-09, simulation only, no board)

Notch = 2 DF1 biquads (Q 30), 18-bit coefficients (F = 17), 8 guard bits, own DSP (notch_df1.vhd),
after the board Kaiser core (fir_bpf_kaiser). Integer notch = float notch within 1 LSB (gen_kn.py).
Vivado 2026.1, xc7a100t, 100 MHz, Flow_AreaOptimized_high + Area_Explore (as 11_bpf_window_compare).

Checks: RTL = model 0 mismatches; routed gate-level netlist = model 0 mismatches (6000 real + 4000 synth samples).

| measure | Kaiser + notch | (Kaiser part / notch part) |
|---|---|---|
| LUT / FF | 360 / 180 | 150 / 104 ; 210 / 76 (100 LUTRAM) |
| BRAM / DSP | 2 RAMB36 / 2 | 2 / 1 ; 0 / 1 |
| WNS | +2.627 ns | |
| busy cycles / sample | 1084 (Kaiser 1066 + notch 18) | |
| core mW, gate SAIF real / synth | 6.599 / 6.672 | 5.811 + 0.787 |
| core mW, vectorless | 9.224 | 5.630 + 3.594 |
| chip mW real / synth | 108.96 / 109.03 (static 97.19) | |
| nJ / sample real / synth | 71.5 / 72.3 | |
| average power at 360 Hz | 25.7 uW | |

Note: u_fir kept as its own hierarchy (KEEP_HIERARCHY) so the netlist keeps the RTL ports; netlist port
`lopt` = CPU_RESET (not rst), driven in tbg_kn.vhd.
Files: gen_kn.py, notch_df1.vhd, fir_bpf_kn.vhd, build_kn.tcl, run_gate1.ps1, power_kn.tcl, kn_*.txt.
