# ecg-multirate-bandpass

Code and results for the letter **"A Multirate Linear-Phase ECG Band-Pass on FPGA: the Quality of a 1057-Tap FIR at
3.3 nJ per Sample"** (A. Mekkaoui, A. Hbibi, M. H. El Yousfi Alaoui; submitted to *IEEE Embedded Systems Letters*).

This archive adds the P4-specific parts to the benchmark archive of the same authors,
**ecg-fair-benchmark** (https://doi.org/10.5281/zenodo.24592869), which holds the bit-exact integer model of the
multirate core (`codes/29_multirate_bpf/mr_int.py`), the test cases and the scorer. The VHDL sources of the cores are
not public; their FPGA results (utilisation, timing, power) are included as JSON and Markdown files.

## Repository layout

| Path | Content |
|---|---|
| `p4/iir_baseline/iir_int.py` | single-rate IIR baseline (Butterworth 2nd-order high-pass 0.5 Hz + low-pass 150 Hz): design, Q16 coefficients, bit-exact integer model of the FPGA core |
| `p4/iir_baseline/run_quality.py` | scores the IIR model on the 1440 MIT-BIH cases and compares it with the multirate core and the Kaiser FIR (`QUALITY_1440.md`) |
| `p4/iir_baseline/hw/pw*/power.json` | FPGA results of the IIR core (Vivado 2026.1, XC7A100T, 100 MHz; SAIF-based power from the routed netlist) |
| `p4/gate_st/st_measure.py` | ST-level error per beat (mean R+100..120 ms minus mean R-90..70 ms) on the 48 clean records (`ST_RESULTS.md`, `st_results/`) |
| `p4/figures/` | Fig. 1 (block diagram) and Fig. 2 (magnitude, pass band, group delay from the integer models), with scripts |
| `p4/tables/make_tables.py` | Tables I and II of the letter (`tables/latex/`) and `TABLES_v2.md`, generated from the result files |
| `p4/tables/word_lengths.py` | word lengths used inside the multirate core (`WORD_LENGTHS.md`) |
| `p4/results/` | FPGA and board results of the FIR forms and of the multirate core (board bit-exact test) |
| `codes/29_multirate_bpf/run_full.py` | scores the multirate integer model on the 1440 cases |
| `codes/29_multirate_bpf/hw/pw/power.json`, `codes/30_kaiser_notch/RESULTS.md`, `codes/36_board_new_data/POWER.md`, `codes/41_notch_chains/POWER.md` | FPGA results used by Table I |

The Zenodo archive also holds the per-case result files: IIR (`p4/iir_baseline/results_1440/`), multirate
(`codes/29_multirate_bpf/results/`) and the Kaiser FIR rows of the benchmark run (`codes/22_full_dataset/results/`).

## How to reproduce

1. Get **ecg-fair-benchmark** (GitHub https://github.com/abdessamadmekkaoui/ecg-fair-benchmark or the Zenodo archive)
   and place the data as its README says.
2. Copy the content of this archive into the same folder (it adds `p4/` and a few files under `codes/`; no file of
   ecg-fair-benchmark is replaced).
3. Run, from that folder (Python 3.12, `requirements.txt` of ecg-fair-benchmark):

```bash
python codes/22_full_dataset/make_dataset.py                 # test cases (if not made yet)
python codes/22_full_dataset/run_software.py run 8           # benchmark run, gives the Kaiser FIR rows (8 processes)
python codes/29_multirate_bpf/run_full.py run 8              # multirate core, 1440 cases
python p4/iir_baseline/iir_int.py                            # IIR design -> design.md
python p4/iir_baseline/run_quality.py run 8                  # IIR core, 1440 cases
python p4/iir_baseline/run_quality.py table                  # -> QUALITY_1440.md
python p4/gate_st/st_measure.py run 8                        # ST-level error, 48 clean records
python p4/gate_st/st_measure.py table                        # -> ST_RESULTS.md
python p4/figures/fig_arch.py ; python p4/figures/fig_response.py
python p4/tables/word_lengths.py ; python p4/tables/make_tables.py
```

With the per-case files of the Zenodo archive in place, the scoring runs can be skipped and the tables rebuilt
directly. `fig_response.py` and `word_lengths.py` need only the integer models, no data.

## Licences

Code: MIT. Results, tables and figures: CC BY 4.0. See `LICENSE`. Data: PhysioNet licences (see ecg-fair-benchmark).

## How to cite

See `CITATION.cff`. Please cite the letter and this archive.
