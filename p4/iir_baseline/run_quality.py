r"""
P4 Gate A (2026-11-27): IIR baseline on the FULL dataset (22_full_dataset, 1440 cases), scored with the SAME code as
the multirate core (codes\29_multirate_bpf\run_full.py -> 22_full_dataset/run_software.score).
The filter = iir_int.model_fast (bit-exact integer model of hw\iir_bpf.vhd). Kaiser and multirate rows are read from
their own result files (22_full_dataset\results, 29_multirate_bpf\results).
    python run_quality.py run [nproc]   -> results_1440\<case>.json
    python run_quality.py summary       -> QUALITY_1440.md
"""
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CODES = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "codes")
FD = os.path.join(CODES, "22_full_dataset")
MRD = os.path.join(CODES, "29_multirate_bpf", "results")
sys.path.insert(0, FD)
sys.path.insert(0, HERE)
import run_software as RS  # noqa: E402
import iir_int as I  # noqa: E402

RES = os.path.join(HERE, "results_1440")
IIR = "IIR Butterworth 0.5-150 (core model)"
MR = "Multirate BPF 0.5-150 (core model)"
KA = "BPF Kaiser 1057 0.5-150"


def worker(name):
    p = os.path.join(RES, name + ".json")
    if os.path.exists(p):
        return name, "cached", 0
    t0 = time.time()
    RS.setup()
    if "iirbpf" not in RS.bench.STAGES:
        RS.bench.register_stage("iirbpf", I.model_fast, I.DELAY)
    RS.METHODS = [(IIR, "band-pass", ["iirbpf"], None)]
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


KEYS = [("snr_imp_db", "SNR_imp", 2), ("out_snr_db", "output SNR", 2), ("prd_pct", "PRD %", 1),
        ("corr", "corr", 3), ("qrs_corr", "QRS corr", 3), ("f1", "R F1", 3), ("p_kept", "P kept", 2),
        ("t_kept", "T kept", 2), ("fid_db", "fidelity dB", 2), ("fid_p", "P kept clean", 3),
        ("fid_t", "T kept clean", 3)]


def summary():
    from scipy.stats import wilcoxon
    iir, mr, ka = {}, {}, {}
    for f in sorted(os.listdir(RES)):
        c = f[:-5]
        iir[c] = json.load(open(os.path.join(RES, f)))[0]
        mr[c] = json.load(open(os.path.join(MRD, f)))[0]
        ka[c] = [r for r in json.load(open(os.path.join(FD, "results", f))) if r["method"] == KA][0]
    cs = sorted(iir)
    noises = ["em", "ma", "bw", "syn"]
    mean = lambda d, k: float(np.nanmean([d[c][k] if d[c][k] is not None else np.nan for c in cs]))  # noqa: E731

    def per_noise(d, n, k="snr_imp_db"):
        recs = sorted({d[c]["record"] for c in cs if d[c]["noise"] == n})
        return float(np.mean([np.mean([d[c][k] for c in cs if d[c]["noise"] == n and d[c]["record"] == r])
                              for r in recs]))
    L = ["# IIR baseline vs multirate vs Kaiser 1057 - FULL dataset (1440 cases, scored like 29_multirate_bpf)", "",
         f"Cases: {len(cs)}. IIR = bit-exact integer model of iir_baseline\\hw\\iir_bpf.vhd. Multirate and Kaiser = "
         "their own result files. em = raw NSTDB em noise without the per-segment offsets (see P5).", "",
         "## SNR improvement per noise (dB, mean over records of the mean over levels)", "",
         "| filter | em | ma | bw | syn | real mean (em, ma, bw) |", "|---|---|---|---|---|---|"]
    for lab, d in ((KA, ka), (MR, mr), (IIR, iir)):
        v = [per_noise(d, n) for n in noises]
        L.append(f"| {lab} | " + " | ".join(f"{x:+.2f}" for x in v) + f" | {np.mean(v[:3]):+.2f} |")
    for lab, d in ((MR, mr), (KA, ka)):
        diff = np.array([iir[c]["snr_imp_db"] - d[c]["snr_imp_db"] for c in cs])
        L += ["", f"Paired IIR - {lab}: mean {diff.mean():+.3f} dB, median {np.median(diff):+.3f}, "
              f"IIR better in {np.mean(diff > 0) * 100:.0f} % of cases, Wilcoxon p = {wilcoxon(diff).pvalue:.2g}."]
    L += ["", "## All measures (mean over all cases)", "", f"| measure | {KA} | {MR} | {IIR} |", "|---|---|---|---|"]
    for k, lab, nd in KEYS:
        L.append(f"| {lab} | {mean(ka, k):.{nd}f} | {mean(mr, k):.{nd}f} | {mean(iir, k):.{nd}f} |")
    L += ["", f"IIR declared delay {I.DELAY} sample(s); delay flags (estimated vs declared off by > tolerance): "
          f"{sum(bool(iir[c]['delay_flag']) for c in cs)} of {len(cs)} cases; estimated delays seen: "
          f"{sorted({iir[c]['delay_est'] for c in cs})}."]
    open(os.path.join(HERE, "QUALITY_1440.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    else:
        summary()
