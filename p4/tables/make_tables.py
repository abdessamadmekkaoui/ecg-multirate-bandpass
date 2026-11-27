r"""
P4 tables v2 (2026-11-27, Gate B), generated from the result files so no number is typed by hand.
Values that exist only in Markdown result files are written here AND checked against the source text (assert).
    python make_tables.py   -> TABLES_v2.md
Sources
  FIR forms (Kaiser, Hamming, firls, LUT-multiplier, bit-serial): codes\15_bpf_board_quality (copy in ..\results)
  Kaiser + notch: codes\30_kaiser_notch\RESULTS.md      multirate + notch (C7): codes\41_notch_chains\POWER.md
  multirate: util codes\29_multirate_bpf\hw\pw\power.json, energy codes\36_board_new_data\POWER.md (3.33 nJ, author
             decision 2026-11-27: same number as P3)
  IIR baseline: ..\iir_baseline\hw\pw\power.json (util) + pw_newdata\power.json (energy on the SAME stimulus as 3.33)
  quality: 1440 cases, ..\iir_baseline\QUALITY_1440.md inputs (22_full_dataset, 29_multirate_bpf, iir_baseline)
  response: ..\figures\fig_response_data.csv
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(HERE)
CODES = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "codes")
FS = 360


def src_has(path, *snips):
    t = open(path, encoding="utf-8").read()
    for s in snips:
        assert s in t, f"{s!r} not found in {path}"


def hw_rows():
    R = []
    j = json.load(open(os.path.join(P4, "results", "15_bpf_board_quality__hw_compare.json")))
    for key, name in (("kaiser", "Kaiser 1057-tap FIR"), ("hamming", "Hamming 1057-tap FIR"),
                      ("firls", "least-squares 1057-tap FIR"), ("lutmul", "LUT-multiplier 1057-tap FIR (0 DSP)"),
                      ("bitserial", "bit-serial 1057-tap FIR (0 DSP)")):
        m = j[key]["implemented"]
        R.append(dict(form=name, lut=m["lut"], ff=m["ff"], bram=f"{m['bram36']:g} RAMB36", dsp=m["dsp"],
                      wns=m["wns_ns"], cyc=j[key]["busy_cycles_per_sample"], mw=m["power_activity_real"]["core_mw"],
                      nj=m["power_activity_real"]["nj_per_sample"], stim="MIT-BIH", delay=528, linear="yes"))
    kn = os.path.join(CODES, "30_kaiser_notch", "RESULTS.md")
    src_has(kn, "| LUT / FF | 360 / 180 |", "| BRAM / DSP | 2 RAMB36 / 2 |", "| WNS | +2.627 ns |",
            "1084 (Kaiser 1066 + notch 18)", "6.599 / 6.672", "| nJ / sample real / synth | 71.5 / 72.3 |")
    R.append(dict(form="Kaiser 1057 + IIR notch 60/120", lut=360, ff=180, bram="2 RAMB36", dsp=2, wns=2.627,
                  cyc=1084, mw=6.599, nj=71.5, stim="MIT-BIH", delay=528, linear="no (notch)"))
    mr = json.load(open(os.path.join(CODES, "29_multirate_bpf", "hw", "pw", "power.json")))
    pn = os.path.join(CODES, "36_board_new_data", "POWER.md")
    src_has(pn, "| multirate band-pass | 493 | 298 | 0.5 | 1 | +1.056 | 50.36 | 6.609 / 6.49 | 3.328 / 3.27 |")
    u = mr["util"]
    R.append(dict(form="multirate (proposed)", lut=u["lut"], ff=u["ff"], bram=f"{u['ramb18']:g} RAMB18", dsp=u["dsp"],
                  wns=mr["wns_ns"], cyc=50.36, mw=6.609, nj=3.328, stim="BUT QDB", delay=588, linear="yes"))
    c7 = os.path.join(CODES, "41_notch_chains", "POWER.md")
    src_has(c7, "| C7 MR -> notch 60/120 | 743 | 596 | 0.5 | 2 | +1.578 | 71.36 | 7.189 / 7.165 | 5.13 / 5.113 |")
    R.append(dict(form="multirate + IIR notch 60/120", lut=743, ff=596, bram="0.5 RAMB36", dsp=2, wns=1.578, cyc=71.36,
                  mw=7.189, nj=5.13, stim="BUT QDB", delay=588, linear="no (notch)"))
    ih = os.path.join(P4, "iir_baseline", "hw")
    a = json.load(open(os.path.join(ih, "pw", "power.json")))
    b = json.load(open(os.path.join(ih, "pw_newdata", "power.json")))
    u = a["util"]
    R.append(dict(form="IIR Butterworth 0.5 + 150 Hz (single rate)", lut=u["lut"], ff=u["ff"], bram="0", dsp=u["dsp"],
                  wns=a["wns_ns"], cyc=b["gate_real"]["busy_cycles_per_sample"], mw=b["power_real"]["core_mw"],
                  nj=b["power_real"]["nj_per_sample"], stim="BUT QDB", delay=0, linear="no"))
    return R


def t1():
    L = ["## Table 1 - every band-pass form on the same FPGA (xc7a100t, 100 MHz, Vivado 2026.1)", "",
         "Core only (UART and FIFOs of the test top not counted). Power = Vivado report_power with SAIF from a "
         "gate-level simulation of the routed core (estimate, chip static power ~97 mW excluded). Energy = core mW x "
         "busy cycles x 10 ns. Stimulus = the input used for the switching activity (MIT-BIH stim_real or BUT QDB "
         "100001 class-2 segment); activity changes the multirate energy by ~2 % (3.25 MIT-BIH vs 3.33 BUT QDB).", "",
         "| form | LUT | FF | BRAM | DSP | WNS ns | busy cycles / sample | core mW | nJ / sample | uW at 360 Hz | "
         "stimulus | delay (samples / s) | linear phase |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in hw_rows():
        nj = r["nj"]
        njs = f"{nj:.0f}" if nj >= 100 else f"{nj:.1f}" if nj >= 10 else f"{nj:.2f}"
        dl = f"{r['delay']} / {r['delay'] / FS:.2f}" if r["delay"] else "0.6 at 10 Hz, 163 at 0.5 Hz (varies)"
        L.append(f"| {r['form']} | {r['lut']} | {r['ff']} | {r['bram']} | {r['dsp']} | {r['wns']:+.3f} | {r['cyc']:g} | "
                 f"{r['mw']:.3f} | {njs} | {nj * 0.36:.2f} | {r['stim']} | {dl} | {r['linear']} |")
    return L


def t3():
    FD = os.path.join(CODES, "22_full_dataset", "results")
    MRD = os.path.join(CODES, "29_multirate_bpf", "results")
    IR = os.path.join(P4, "iir_baseline", "results_1440")
    rows = {"Kaiser 1057-tap FIR": {}, "multirate (proposed)": {}, "IIR Butterworth (integer core)": {}}
    for f in sorted(os.listdir(IR)):
        c = f[:-5]
        rows["Kaiser 1057-tap FIR"][c] = [r for r in json.load(open(os.path.join(FD, f)))
                                          if r["method"] == "BPF Kaiser 1057 0.5-150"][0]
        rows["multirate (proposed)"][c] = json.load(open(os.path.join(MRD, f)))[0]
        rows["IIR Butterworth (integer core)"][c] = json.load(open(os.path.join(IR, f)))[0]
    cs = sorted(rows["multirate (proposed)"])

    def per_noise(d, n):
        recs = sorted({d[c]["record"] for c in cs if d[c]["noise"] == n})
        return np.mean([np.mean([d[c]["snr_imp_db"] for c in cs if d[c]["noise"] == n and d[c]["record"] == r])
                        for r in recs])
    L = ["## Table 3 - quality on the full MIT-BIH dataset (1440 cases, software = bit-exact integer models)", "",
         "SNR gain (dB) per noise = mean over records of the mean over the 8 levels; real mean = em, ma, bw. "
         "em = raw NSTDB noise without the per-segment offsets (P5). Fidelity = filter applied to the clean signal.", "",
         "| filter | em | ma | bw | synthetic | real mean | fidelity dB | P / T kept (clean) | R-peak F1 |",
         "|---|---|---|---|---|---|---|---|---|"]
    for name, d in rows.items():
        v = [per_noise(d, n) for n in ("em", "ma", "bw", "syn")]
        m = lambda k: np.nanmean([d[c][k] for c in cs])  # noqa: E731
        L.append(f"| {name} | " + " | ".join(f"{x:+.2f}" for x in v) + f" | {np.mean(v[:3]):+.2f} | "
                 f"{m('fid_db'):.2f} | {m('fid_p'):.3f} / {m('fid_t'):.3f} | {m('f1'):.3f} |")
    from scipy.stats import wilcoxon
    mr, ka, ii = (rows[k] for k in ("multirate (proposed)", "Kaiser 1057-tap FIR", "IIR Butterworth (integer core)"))
    for lab, other in (("Kaiser", ka), ("IIR", ii)):
        dd = np.array([mr[c]["snr_imp_db"] - other[c]["snr_imp_db"] for c in cs])
        L.append(f"\nPaired multirate - {lab} over {len(cs)} cases: mean {dd.mean():+.3f} dB, multirate better in "
                 f"{np.mean(dd > 0) * 100:.0f} % of cases, Wilcoxon p = {wilcoxon(dd).pvalue:.2g}.")
    return L


def t4():
    d = np.loadtxt(os.path.join(P4, "figures", "fig_response_data.csv"), delimiter=",", skiprows=1)
    L = ["## Table 4 - response points (integer models for multirate and IIR, exact taps for Kaiser)", "",
         "| f (Hz) | Kaiser dB | multirate dB | IIR dB | group delay Kaiser / multirate / IIR (samples) |",
         "|---|---|---|---|---|"]
    for p in (0.1, 0.5, 0.67, 1.0, 10, 140, 145, 150, 160, 178):
        k = int(np.argmin(np.abs(d[:, 0] - p)))
        L.append(f"| {d[k, 0]:g} | {d[k, 1]:+.2f} | {d[k, 2]:+.2f} | {d[k, 3]:+.2f} | "
                 f"{d[k, 4]:.0f} / {d[k, 5]:.1f} / {d[k, 6]:.1f} |")
    s = (d[:, 0] >= 0.3) & (d[:, 0] <= 140)
    L.append(f"\nMultirate group delay over 0.3-140 Hz: {d[s, 5].min():.2f} to {d[s, 5].max():.2f} samples "
             "(linear phase, measured on the integer model).")
    return L


TEXDIR = os.path.join(HERE, "latex")


def tex_num(s):
    """true minus sign for negative numbers in LaTeX text mode"""
    import re
    return re.sub(r"(?:(?<=[\s&(])|(?<=^))-(?=\d)", "$-$", s)


def tex_t1():
    short = {"Kaiser 1057-tap FIR": "Kaiser FIR, 1057 taps", "Hamming 1057-tap FIR": "Hamming FIR, 1057 taps",
             "least-squares 1057-tap FIR": "Least-squares FIR, 1057 taps",
             "LUT-multiplier 1057-tap FIR (0 DSP)": "LUT-multiplier FIR, 1057 taps",
             "bit-serial 1057-tap FIR (0 DSP)": "Bit-serial FIR, 1057 taps",
             "Kaiser 1057 + IIR notch 60/120": "Kaiser FIR + IIR notch 60/120 Hz",
             "multirate (proposed)": "\\textbf{Multirate (proposed)}",
             "multirate + IIR notch 60/120": "Multirate + IIR notch 60/120 Hz",
             "IIR Butterworth 0.5 + 150 Hz (single rate)": "IIR Butterworth (single rate)"}
    L = [r"\begin{table*}[t]", r"\centering",
         r"\caption{Every band-pass form built on the same FPGA (Artix-7 XC7A100T, 100~MHz, Vivado 2026.1), filter "
         r"core only. Energy = core power (Vivado estimate from gate-level switching activity, static power excluded) "
         r"$\times$ busy cycles $\times$ 10~ns; switching activity from MIT-BIH (M) or BUT~QDB (B) input. Delay in "
         r"seconds at 360~Hz.}", r"\label{tab:hw}", r"\footnotesize", r"\setlength{\tabcolsep}{4.5pt}",
         r"\begin{tabular}{lrrrrrrrcc}", r"\toprule",
         r"Form & LUT & FF & BRAM & DSP & Cycles/sample & Core mW & nJ/sample & Delay (s) & Linear phase \\",
         r"\midrule"]
    for r in hw_rows():
        nj = r["nj"]
        njs = f"{nj:.0f}" if nj >= 100 else f"{nj:.1f}" if nj >= 10 else f"{nj:.2f}"
        bram = r["bram"].replace(" RAMB36", "$\\times$36k").replace(" RAMB18", "$\\times$18k")
        bram = "0" if bram == "0" else bram
        dl = f"{r['delay'] / FS:.2f}" if r["delay"] else "varies$^a$"
        lin = "yes" if r["linear"] == "yes" else "no"
        name = short[r["form"]]
        cyc = f"{r['cyc']:g}"
        L.append(f"{name} & {r['lut']} & {r['ff']} & {bram} & {r['dsp']} & {cyc} & {r['mw']:.2f} & "
                 f"{njs}\\,({r['stim'][0]}) & {dl} & {lin} \\\\")
    L += [r"\bottomrule", r"\end{tabular}",
          r"\par\smallskip\footnotesize $^a$ Group delay 0.6 samples at 10~Hz, 163 samples at 0.5~Hz.",
          r"\end{table*}", ""]
    return "\n".join(L)


def tex_t2():
    """quality (1440 cases) + ST distortion (48 clean records) for Kaiser, multirate, IIR"""
    md = t3()
    rows = [l for l in md if l.startswith("| ") and not l.startswith("| filter") and "---" not in l]
    st = {}
    stp = os.path.join(P4, "gate_st", "st_results")
    rs = [json.load(open(os.path.join(stp, f))) for f in sorted(os.listdir(stp))]
    for f in ("Kaiser 1057-tap FIR", "multirate (proposed)", "IIR Butterworth"):
        a = np.array([r[f]["abs_median_uv"] for r in rs])
        w = np.array([r[f]["n"] for r in rs])
        o100 = np.sum([r[f]["pct_over_100uv"] * r[f]["n"] for r in rs]) / w.sum()
        st[f] = (np.median(a), o100)
    names = {"Kaiser 1057-tap FIR": ("Kaiser FIR", "Kaiser 1057-tap FIR"),
             "multirate (proposed)": ("\\textbf{Multirate}", "multirate (proposed)"),
             "IIR Butterworth (integer core)": ("IIR Butterworth", "IIR Butterworth")}
    L = [r"\begin{table}[t]", r"\centering",
         r"\caption{Quality on 1440 MIT-BIH cases (SNR gain in dB against the true clean signal; real = mean of "
         r"electrode motion, muscle and baseline-wander noise) and distortion of the clean signal: fidelity (dB) and "
         r"ST-level error (median over 48 records of the per-record median, $\mu$V; share of 80\,989 beats with an "
         r"error above 100~$\mu$V).}", r"\label{tab:quality}", r"\small", r"\setlength{\tabcolsep}{3.5pt}",
         r"\begin{tabular}{lrrrrr}", r"\toprule",
         r"Filter & Real & Synth. & Fidelity & ST err. & $>$100\,$\mu$V \\", r"\midrule"]
    for l in rows:
        c = [x.strip() for x in l.strip("|").split("|")]
        lab, stk = names[c[0]]
        m, o = st[stk]
        L.append(tex_num(f"{lab} & {c[5]} & {c[4]} & {float(c[6]):.1f} & {m:.1f} & {o:.1f}\\,\\% \\\\"))
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(L)


def main():
    L = ["# P4 tables v2 (generated by make_tables.py, 2026-11-27)", ""] + t1() + [""] + t3() + [""] + t4()
    open(os.path.join(HERE, "TABLES_v2.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    os.makedirs(TEXDIR, exist_ok=True)
    for fn, txt in (("T1_hardware.tex", tex_t1()), ("T2_quality.tex", tex_t2())):
        open(os.path.join(TEXDIR, fn), "w", encoding="utf-8").write(txt)
        print("wrote", fn)


if __name__ == "__main__":
    main()
