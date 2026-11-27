r"""
P4 Gate A (2026-11-27): cheap SINGLE-RATE baseline = IIR band-pass 0.5-150 Hz, fs 360 Hz, for comparison with the
multirate core (codes\29_multirate_bpf) and the 1057-tap FIRs. Not linear phase (that is the point of the comparison).

Design: 2nd-order Butterworth high-pass 0.5 Hz (-3 dB) then 2nd-order Butterworth low-pass 150 Hz (-3 dB),
bilinear transform (scipy.signal.butter), each a direct-form-I biquad.

INTEGER model = the reference the VHDL core (hw\iir_bpf.vhd) must match bit-exactly. x int16.
Coefficients Q16 in 18-bit signed (|c| < 2). States keep G = 7 extra fraction bits (25-bit signed).
  stage 1 (HP):  u[n] = R( bH0 X[n] + bH1 X[n-1] + bH2 X[n-2] - aH1 u[n-1] - aH2 u[n-2], 16 ),  X = x * 2^G
  stage 2 (LP):  v[n] = R( bL0 u[n] + bL1 u[n-1] + bL2 u[n-2] - aL1 v[n-1] - aL2 v[n-2], 16 )
  output:        y[n] = SAT16( R(v[n], G) )
R(v, s) = (v + 2^(s-1)) >> s (floor). u, v are kept in 25 bits (wrap checked = never in the test signals).
    python iir_int.py            -> design report (coefficients, response vs float, delay), design.md
"""
import os

import numpy as np
from scipy.signal import butter, freqz, lfilter, group_delay

FS = 360
FH, FL = 0.5, 150.0
G = 7
Q = 16
HERE = os.path.dirname(os.path.abspath(__file__))


def float_coeffs():
    bh, ah = butter(2, FH, "highpass", fs=FS)
    bl, al = butter(2, FL, "lowpass", fs=FS)
    return bh, ah, bl, al


def qcoeffs():
    bh, ah, bl, al = float_coeffs()
    q = lambda c: np.round(np.asarray(c) * 2 ** Q).astype(np.int64)  # noqa: E731
    BH, AH, BL, AL = q(bh), q(ah), q(bl), q(al)
    for c in np.concatenate([BH, AH[1:], BL, AL[1:]]):
        assert -2 ** 17 <= c < 2 ** 17, c                 # 18-bit signed
    return BH, AH, BL, AL


BH, AH, BL, AL = qcoeffs()
# coefficient list in the order the hardware uses them (10 MACs per sample); a-terms negated
COEF = [int(BH[0]), int(BH[1]), int(BH[2]), int(-AH[1]), int(-AH[2]),
        int(BL[0]), int(BL[1]), int(BL[2]), int(-AL[1]), int(-AL[2])]
DELAY = 0          # declared delay (samples) for scoring = the scorer's own cross-correlation estimate on ECG;
                   # 0 gave a higher gain and fidelity than 1 on every case tried (2026-11-27)


def R(v, s):
    return (v + (1 << (s - 1))) >> s


def model(x):
    """bit-exact integer model (sample loop; vectorised lfilter cannot reproduce the rounding)"""
    x = np.asarray(x, np.int64)
    n = len(x)
    y = np.empty(n, np.int64)
    x1 = x2 = u1 = u2 = v1 = v2 = 0
    c = COEF
    lim = 1 << 24
    for i in range(n):
        X = int(x[i]) << G
        u = R(c[0] * X + c[1] * x1 + c[2] * x2 + c[3] * u1 + c[4] * u2, Q)
        v = R(c[5] * u + c[6] * u1 + c[7] * u2 + c[8] * v1 + c[9] * v2, Q)
        assert -lim <= u < lim and -lim <= v < lim, (i, u, v)
        x2, x1 = x1, X
        u2, u1 = u1, u
        v2, v1 = v1, v
        o = R(v, G)
        y[i] = 32767 if o > 32767 else (-32768 if o < -32768 else o)
    return y


def model_fast(x):
    """same arithmetic with numba if available (for the 1440-case runs); falls back to model()"""
    try:
        from numba import njit
    except ImportError:
        return model(x)
    global _fast
    if "_fast" not in globals():
        c = np.array(COEF, np.int64)

        @njit(cache=True)
        def f(x):
            n = len(x)
            y = np.empty(n, np.int64)
            x1 = x2 = u1 = u2 = v1 = v2 = 0
            hq = 1 << (Q - 1)
            hg = 1 << (G - 1)
            for i in range(n):
                X = x[i] << G
                u = (c[0] * X + c[1] * x1 + c[2] * x2 + c[3] * u1 + c[4] * u2 + hq) >> Q
                v = (c[5] * u + c[6] * u1 + c[7] * u2 + c[8] * v1 + c[9] * v2 + hq) >> Q
                x2 = x1
                x1 = X
                u2 = u1
                u1 = u
                v2 = v1
                v1 = v
                o = (v + hg) >> G
                y[i] = 32767 if o > 32767 else (-32768 if o < -32768 else o)
            return y
        _fast = f
    return _fast(np.asarray(x, np.int64))


def response_int(freqs, n=None, amp=8000):
    """gain (dB) of the integer model for sines (steady state, last 4 s), like fig1 of P4 for the multirate"""
    out = []
    for f in freqs:
        N = n or int(FS * max(30, 12 / f))
        t = np.arange(N) / FS
        x = np.round(amp * np.sin(2 * np.pi * f * t)).astype(np.int64)
        y = model_fast(x)
        s = slice(N // 3, N)                       # least-squares sine fit (the std of the output, used first,
        A = np.c_[np.sin(2 * np.pi * f * t[s]), np.cos(2 * np.pi * f * t[s])]  # overstated the low-f loss)
        c = np.linalg.lstsq(A, y[s].astype(float), rcond=None)[0]
        out.append(20 * np.log10(np.hypot(*c) / amp))
    return np.array(out)


def main():
    bh, ah, bl, al = float_coeffs()
    L = ["# IIR band-pass baseline (P4 Gate A) - design report", "",
         f"Butterworth 2nd-order HP {FH} Hz + 2nd-order LP {FL} Hz, fs {FS} Hz, DF-I biquads, coefficients Q{Q} "
         f"(18-bit), states with G = {G} extra fraction bits (25-bit).", "",
         "| coef | float | Q16 integer |", "|---|---|---|"]
    names = ["bH0", "bH1", "bH2", "-aH1", "-aH2", "bL0", "bL1", "bL2", "-aL1", "-aL2"]
    fl = [bh[0], bh[1], bh[2], -ah[1], -ah[2], bl[0], bl[1], bl[2], -al[1], -al[2]]
    for nm, f, q in zip(names, fl, COEF):
        L.append(f"| {nm} | {f:+.8f} | {q} |")
    # response: float cascade vs integer model
    fr = np.array([0.05, 0.1, 0.2, 0.3, 0.5, 0.67, 1.0, 5, 20, 40, 100, 140, 145, 150, 160, 170, 178])
    _, hh = freqz(bh, ah, worN=fr, fs=FS)
    _, hl = freqz(bl, al, worN=fr, fs=FS)
    gf = 20 * np.log10(np.abs(hh * hl))
    gi = response_int(fr)
    _, gdh = group_delay((bh, ah), w=fr, fs=FS)
    _, gdl = group_delay((bl, al), w=fr, fs=FS)
    L += ["", "| f Hz | float dB | integer model dB | group delay (samples, float) |", "|---|---|---|---|"]
    for f, a, b, g in zip(fr, gf, gi, gdh + gdl):
        L.append(f"| {f} | {a:+.2f} | {b:+.2f} | {g:.1f} |")
    # integer vs float on a test signal (quantisation noise)
    rng = np.random.default_rng(1)
    t = np.arange(20000) / FS
    x = np.round(9000 * np.sin(2 * np.pi * 0.2 * t) + 3000 * np.sin(2 * np.pi * 7 * t)
                 + rng.normal(0, 800, len(t))).astype(np.int64)
    yi = model(x)
    yf = lfilter(bl, al, lfilter(bh, ah, x.astype(float)))
    e = yi[2000:] - yf[2000:]
    snr_q = 10 * np.log10(np.var(yf[2000:]) / np.var(e))
    same = np.array_equal(yi, model_fast(x))
    # declared delay: cross-correlation of the output with the input band 5-40 Hz content (QRS band)
    from scipy.signal import correlate
    a = yf[5000:15000] - yf[5000:15000].mean()
    b = x[5000:15000].astype(float) - x[5000:15000].mean()
    lags = np.arange(-20, 21)
    cc = [np.dot(np.roll(a, -k), b) for k in lags]
    L += ["", f"Integer vs float cascade on a 20 000-sample test signal: SNR of the integer output = {snr_q:.1f} dB "
          f"(max |error| {np.max(np.abs(e)):.1f} LSB). model() == model_fast(): {same}.",
          f"Cross-correlation lag of the output vs the input (test signal): {lags[int(np.argmax(cc))]} samples; "
          f"declared DELAY = {DELAY}."]
    open(os.path.join(HERE, "design.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    print("COEF", COEF)


if __name__ == "__main__":
    main()
