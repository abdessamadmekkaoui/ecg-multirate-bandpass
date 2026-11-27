r"""
Multirate band-pass on the FULL dataset (22_full_dataset: 48 records x em/ma/bw at 8 levels + synthetic at 6 levels
= 1440 cases), scored with the SAME code as the master table (22_full_dataset/run_software.score).
The filter = mr_int.model (bit-exact integer model of hw/mr_bpf.vhd). Kaiser rows are read from 22's results.
    python run_full.py run [nproc]   -> results\<case>.json
    python run_full.py summary       -> full_dataset_results.md
"""
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CODES = os.path.dirname(HERE)
FD = os.path.join(CODES, "22_full_dataset")
sys.path.insert(0, FD)
sys.path.insert(0, HERE)
import run_software as RS  # noqa: E402
import mr_int as I  # noqa: E402

RES = os.path.join(HERE, "results")
MR = "Multirate BPF 0.5-150 (core model)"
KA = "BPF Kaiser 1057 0.5-150"


def worker(name):
    p = os.path.join(RES, name + ".json")
    if os.path.exists(p):
        return name, "cached", 0
    t0 = time.time()
    RS.setup()
    if "mrbpf" not in RS.bench.STAGES:
        RS.bench.register_stage("mrbpf", I.model, I.DELAY)
    RS.METHODS = [(MR, "band-pass", ["mrbpf"], None)]
    rows = RS.score(RS.Case(name))
    json.dump(rows, open(p + ".tmp", "w"))
    os.replace(p + ".tmp", p)
    return name, "done", time.time() - t0


def run(nproc):
    os.makedirs(RES, exist_ok=True)
    todo = [c for c in RS.cases() if not os.path.exists(os.path.join(RES, c + ".json"))]
    print(f"{len(todo)} cases to run, {nproc} processes", flush=True)
    t0 = time.time()
    with Pool(nproc) as pool:
        for i, (name, st, dt) in enumerate(pool.imap_unordered(worker, todo, chunksize=1)):
            el = time.time() - t0
            print(f"[{i + 1}/{len(todo)}] {name} {st} {dt:.0f}s (elapsed {el / 60:.0f} min, "
                  f"left ~{el / (i + 1) * (len(todo) - i - 1) / 60:.0f} min)", flush=True)


KEYS = [("snr_imp_db", "SNR_imp", 2), ("out_snr_db", "output SNR", 2), ("rmse_mv", "RMSE mV", 4),
        ("prd_pct", "PRD %", 1), ("corr", "corr", 3), ("qrs_corr", "QRS corr", 3), ("f1", "R F1", 3),
        ("r_timing_ms", "R timing ms", 2), ("p_kept", "P kept", 2), ("t_kept", "T kept", 2),
        ("fid_db", "fidelity dB", 2), ("fid_p", "P kept clean", 3), ("fid_t", "T kept clean", 3)]


def summary():
    from scipy.stats import wilcoxon
    mr, ka = {}, {}
    for f in sorted(os.listdir(RES)):
        c = f[:-5]
        mr[c] = json.load(open(os.path.join(RES, f)))[0]
        ka[c] = [r for r in json.load(open(os.path.join(FD, "results", f))) if r["method"] == KA][0]
    cs = sorted(mr)
    noises = ["em", "ma", "bw", "syn"]
    mean = lambda d, k, sel: float(np.nanmean([d[c][k] if d[c][k] is not None else np.nan for c in sel]))  # noqa
    # per noise: mean over records of the mean over levels (= 22 analyze / master sheet A)
    def per_noise(d, n, k="snr_imp_db"):
        recs = sorted({d[c]["record"] for c in cs if d[c]["noise"] == n})
        return float(np.mean([np.mean([d[c][k] for c in cs if d[c]["noise"] == n and d[c]["record"] == r])
                              for r in recs]))
    L = ["# Multirate band-pass vs Kaiser 1057 - FULL dataset (software, scored like master sheet A)", "",
         f"Cases: {len(cs)} (48 MIT-BIH records x em / ma / bw at 24, 20, 18, 12, 9, 6, 0, -6 dB + synthetic "
         "24..-6 dB). Multirate = bit-exact integer model of hw/mr_bpf.vhd (RTL = model, 0 mismatches). "
         "Kaiser = 22_full_dataset results (board-verified core).", "",
         "## SNR improvement per noise (dB, mean over records of the mean over levels)", "",
         "| filter | em | ma | bw | syn | real mean (em, ma, bw) | mean all |", "|---|---|---|---|---|---|---|"]
    for lab, d in ((KA, ka), (MR, mr)):
        v = [per_noise(d, n) for n in noises]
        L.append(f"| {lab} | " + " | ".join(f"{x:+.2f}" for x in v) + f" | {np.mean(v[:3]):+.2f} | {np.mean(v):+.2f} |")
    diff = np.array([mr[c]["snr_imp_db"] - ka[c]["snr_imp_db"] for c in cs])
    p = wilcoxon(diff).pvalue
    L += ["", f"Paired difference multirate - Kaiser over all {len(cs)} cases: mean {diff.mean():+.3f} dB, "
          f"min {diff.min():+.3f}, max {diff.max():+.3f}; multirate better in {np.mean(diff > 0) * 100:.0f} % of "
          f"cases; Wilcoxon p = {p:.2g}.", "",
          "## All measures (mean over all cases)", "", "| measure | " + KA + " | " + MR + " |", "|---|---|---|"]
    for k, lab, nd in KEYS:
        L.append(f"| {lab} | {mean(ka, k, cs):.{nd}f} | {mean(mr, k, cs):.{nd}f} |")
    L += ["", "## SNR improvement per level (dB, mean over 48 records)", "",
          "| noise | level dB | Kaiser | Multirate | difference |", "|---|---|---|---|---|"]
    for n in noises:
        for lv in sorted({mr[c]["level_db"] for c in cs if mr[c]["noise"] == n}, reverse=True):
            sel = [c for c in cs if mr[c]["noise"] == n and mr[c]["level_db"] == lv]
            a, b = mean(ka, "snr_imp_db", sel), mean(mr, "snr_imp_db", sel)
            L.append(f"| {n} | {lv} | {a:+.2f} | {b:+.2f} | {b - a:+.3f} |")
    L += ["", f"Delay: multirate {I.DELAY} samples = {I.DELAY / 360:.2f} s; Kaiser 528 samples = 1.47 s.",
          f"Delay flags (estimated vs declared delay off): {sum(mr[c]['delay_flag'] for c in cs)} cases."]
    open(os.path.join(HERE, "full_dataset_results.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    else:
        summary()
