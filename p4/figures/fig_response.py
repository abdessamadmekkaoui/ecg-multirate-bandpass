r"""
P4 Gate B (2026-11-27): frequency response + group-delay variation of the three band-pass forms of the paper.
  Kaiser 1057 FIR   : exact (freqz of the project taps, stages_bandpass.fir_taps), group delay 528 samples
  multirate (prop.) : sines through the bit-exact INTEGER model (codes\29_multirate_bpf\mr_int.py = board)
  IIR baseline      : sines through the bit-exact INTEGER model (..\iir_baseline\iir_int.py = gate-level netlist)
Gain = amplitude of a least-squares sine fit on the steady part; group delay = -dphase/domega from two sines at
f +- df (central difference), so it is measured on the same integer models as the hardware.
    python fig_response.py        -> fig_response.pdf / .png, fig_response_data.csv
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.signal import freqz  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "codes", "29_multirate_bpf"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "codes", "10_filter_study", "bench"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "iir_baseline"))
import mr_int  # noqa: E402
import stages_bandpass as SB  # noqa: E402
import iir_int  # noqa: E402

FS = 360.0
AMP = 12000.0
# P4 palette (one style for the whole paper)
C_KAI, C_MR, C_IIR = "0.72", "#2e7d32", "#c62828"
plt.rcParams.update({"font.size": 8, "font.family": "serif", "font.serif": ["Times New Roman", "Times"],
                     "mathtext.fontset": "stix", "axes.linewidth": 0.6, "pdf.fonttype": 42})


def fit(model, f):
    """amplitude gain and phase (rad) of model for a sine at f (least squares on the steady part)"""
    secs = max(60.0, 25.0 / f)
    n = int(secs * FS)
    t = np.arange(n) / FS
    x = np.round(AMP * np.sin(2 * np.pi * f * t)).astype(np.int64)
    y = model(x).astype(float)
    sl = slice(int(min(n // 3, 4000 + 3 * FS / f)), n)
    A = np.c_[np.sin(2 * np.pi * f * t[sl]), np.cos(2 * np.pi * f * t[sl])]
    s, c = np.linalg.lstsq(A, y[sl], rcond=None)[0]
    return np.hypot(s, c) / AMP, np.arctan2(c, s)


def measure(model, freqs):
    g, gd = [], []
    for f in freqs:
        a, _ = fit(model, f)
        # step: < FS / (4 * 588) = 0.153 Hz so the phase difference of a 588-sample delay stays below pi;
        # >= 20 % of f at low f so the phase difference is well above the fit noise of an attenuated sine
        df = min(0.05, 0.2 * f)
        _, p1 = fit(model, f - df)
        _, p2 = fit(model, f + df)
        dp = np.angle(np.exp(1j * (p2 - p1)))             # wrapped difference, |dp| < pi by choice of df
        g.append(20 * np.log10(a + 1e-12))
        gd.append(-dp / (2 * np.pi * 2 * df) * FS)       # samples
    return np.array(g), np.array(gd)


def main():
    f = np.unique(np.round(np.concatenate([np.linspace(0.1, 3, 59), np.geomspace(3.2, 135, 25),
                                           np.arange(136, 166, 1.0), np.geomspace(168, 178, 4)]), 4))
    hk = SB.fir_taps("kaiser", 1057, 0.5, 150.0)
    gk = 20 * np.log10(np.abs(freqz(hk, 1, worN=f, fs=FS)[1]) + 1e-12)
    gdk = np.full_like(f, (len(hk) - 1) / 2)
    gm, gdm = measure(mr_int.model, f)
    gi, gdi = measure(iir_int.model_fast, f)
    np.savetxt(os.path.join(HERE, "fig_response_data.csv"), np.c_[f, gk, gm, gi, gdk, gdm, gdi], delimiter=",",
               fmt="%.6g", header="f_hz,kaiser_db,multirate_int_db,iir_int_db,kaiser_gd_samples,"
               "multirate_gd_samples,iir_gd_samples", comments="")
    i10 = int(np.argmin(np.abs(f - 10)))
    fig, axs = plt.subplots(1, 3, figsize=(7.16, 2.15), gridspec_kw={"width_ratios": [1, 1.25, 1.25]})
    # (a) low edge
    ax = axs[0]
    m = f <= 3
    ax.plot(f[m], gk[m], color=C_KAI, lw=3.2, label="Kaiser 1057-tap FIR", solid_capstyle="butt")
    ax.plot(f[m], gm[m], color=C_MR, lw=1.1, label="multirate (proposed)")
    ax.plot(f[m], gi[m], color=C_IIR, lw=1.0, ls="--", label="IIR (Butterworth)")
    ax.axvline(0.5, color="k", lw=0.5, ls=":")
    ax.set(xlim=(0, 3), ylim=(-40, 3), xlabel="frequency (Hz)", ylabel="gain (dB)")
    ax.set_title("(a) low edge", fontsize=8)
    # (b) full band
    ax = axs[1]
    ax.plot(f, gk, color=C_KAI, lw=3.2, solid_capstyle="butt")
    ax.plot(f, gm, color=C_MR, lw=1.1)
    ax.plot(f, gi, color=C_IIR, lw=1.0, ls="--")
    ax.axvline(150, color="k", lw=0.5, ls=":")
    ax.set(xscale="log", xlim=(0.1, 180), ylim=(-40, 3), xlabel="frequency (Hz)")
    ax.set_title("(b) full band", fontsize=8)
    # (c) group-delay variation (ms) relative to 10 Hz
    ax = axs[2]
    ms = 1000 / FS
    ax.plot(f, (gdk - gdk[i10]) * ms, color=C_KAI, lw=3.2, solid_capstyle="butt")
    ax.plot(f, (gdm - gdm[i10]) * ms, color=C_MR, lw=1.1)
    ax.plot(f, (gdi - gdi[i10]) * ms, color=C_IIR, lw=1.0, ls="--")
    ax.set(xscale="log", xlim=(0.1, 180), xlabel="frequency (Hz)", ylabel="group delay $-$ delay at 10 Hz (ms)")
    ax.set_title("(c) delay distortion", fontsize=8)
    ax.text(0.97, 0.93, "linear phase: flat", transform=ax.transAxes, ha="right", va="top", fontsize=7, color=C_MR)
    for a in axs:
        a.grid(alpha=0.25, lw=0.4)
        a.tick_params(labelsize=7, width=0.5, length=2.5)
    axs[0].legend(fontsize=6.5, frameon=False, loc="lower right")
    fig.tight_layout(pad=0.3, w_pad=0.8)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(HERE, f"fig_response.{ext}"), dpi=300)
    plt.close(fig)
    pick = [0.1, 0.5, 0.67, 1.0, 140, 145, 150, 160, 178]
    print("f, kaiser dB, multirate dB, IIR dB, gd kaiser, gd MR, gd IIR (samples)")
    for p in pick:
        k = int(np.argmin(np.abs(f - p)))
        print(f"{f[k]:7.2f} {gk[k]:7.2f} {gm[k]:7.2f} {gi[k]:7.2f} {gdk[k]:7.1f} {gdm[k]:7.1f} {gdi[k]:7.1f}")
    print("gd at 10 Hz:", gdk[i10], round(gdm[i10], 2), round(gdi[i10], 2))
    print("MR gd range over 0.3-140 Hz:", np.round([gdm[(f >= 0.3) & (f <= 140)].min(),
                                                    gdm[(f >= 0.3) & (f <= 140)].max()], 2))


if __name__ == "__main__":
    main()
