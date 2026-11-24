"""CA2 phase 3: analytical / Monte Carlo predictions (written before any phase-3 run).

Imported by phase3.ipynb. Parameters come from ../params.json.
Channel/path model as in INET's LogNormalShadowing:
    Pr(d) = Pt - PL(d0) - 10 alpha log10(d/d0) + X,  X ~ N(0, sigma^2) per frame,  d0 = 1 m,
    PL(d0) = free-space loss at 1 m = 20 log10(4 pi d0 f / c).
A frame is received if Pr >= sensitivity (-85 dBm); noise floor -110 dBm (SNIR >> 4 dB threshold).
"""
import json
import math
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "..", "params.json")) as f:
    P = json.load(f)
ALPHA, SIGMA, V, BI, NCH, D = P["alpha"], P["sigma"], P["v"], P["BI"], P["nCh"], P["D"]
BI = BI / 1000 if BI > 10 else BI          # params.json may give ms

C = 299_792_458.0
PT_DBM = 10 * math.log10(20)                 # 20 mW
SENS_DBM = -85.0
NOISE_DBM = -110.0
Y_OFFSET = 2.0                               # walker 2 m beside the AP line
CH_FREQ = {1: 5030e6, 3: 5070e6}             # INET channel k: 5010 + 20 k MHz
AP_CH = {1: 1, 2: 3}                         # ap1 on channel 1, ap2 on channel 3

# INET Ieee80211AgentSta defaults (Ieee80211AgentSta.ned)
PROBE_DELAY, MIN_CH, MAX_CH = 0.100, 0.150, 0.300
BEACON_TIMEOUT = 3.5 * BI                    # Ieee80211MgmtSta MAX_BEACONS_MISSED


def pl_d0(freq):
    return 20 * math.log10(4 * math.pi * 1.0 * freq / C)


def mean_power(d, ap):
    """Mean received power (dBm) at distance d (m) from ap (1 or 2)."""
    return PT_DBM - pl_d0(CH_FREQ[AP_CH[ap]]) - 10 * ALPHA * np.log10(np.asarray(d, float))


def position(t):
    """x along the path (m from ap1's foot point) at time t (s); the walk starts at t = 0."""
    return np.minimum(V * np.asarray(t, float), D)


def distances(x):
    return np.hypot(x, Y_OFFSET), np.hypot(D - x, Y_OFFSET)


def scan_duration(n_channels, n_active, probe_delay=PROBE_DELAY, tmin=MIN_CH, tmax=MAX_CH):
    """Active scan: every channel probeDelay + minChannelTime; busy channels stay until maxChannelTime."""
    return n_channels * (probe_delay + tmin) + n_active * (tmax - tmin)


def equal_power_point():
    """x where both mean powers are equal (with the 2 m offset)."""
    xs = np.linspace(0, D, 65001)
    d1, d2 = distances(xs)
    return xs[np.argmin(np.abs(mean_power(d1, 1) - mean_power(d2, 2)))]


def hysteresis_point(H):
    """Q5-6(b): no noise, no offset: P2 - P1 = H  <=>  10 alpha log10(x/(D-x)) = H."""
    r = 10 ** (H / (10 * ALPHA))
    return D * r / (1 + r)


def beacon_traces(rng, t_end=None):
    """Synthetic Survey-like traces: list of (t, ap, power_dBm) for received beacons, merged by time."""
    t_end = t_end if t_end is not None else D / V
    out = []
    for ap in (1, 2):
        t = np.arange(rng.uniform(0, BI), t_end, BI)
        d1, d2 = distances(position(t))
        p = mean_power(d1 if ap == 1 else d2, ap) + rng.normal(0, SIGMA, len(t))
        ok = p >= SENS_DBM
        out += [(ti, ap, pi) for ti, pi in zip(t[ok], p[ok])]
    out.sort()
    return out


def inet_scan_start(rng):
    """x where INET's agent starts scanning: first gap of 3.5 BI after a received ap1 beacon."""
    t = np.arange(rng.uniform(0, BI), 3 * D / V, BI)
    d1, _ = distances(position(t))
    ok = mean_power(d1, 1) + rng.normal(0, SIGMA, len(t)) >= SENS_DBM
    last = 0.0
    for ti, r in zip(t, ok):
        if ti - last >= BEACON_TIMEOUT:
            return float(position(last + BEACON_TIMEOUT))
        if r:
            last = ti
    return float(position(last + BEACON_TIMEOUT))


def roam(trace, T, H, N, start_ap=1):
    """Q5-6/Q5-7 state machine on a merged beacon trace.
    States: ASSOC(cur) and DISCONNECTED. Estimate = mean of the last N received beacons (dBm) per AP.
    ASSOC(cur): handover to the other AP if est[cur] < T and est[other] >= est[cur] + H;
                no beacon from cur for 3.5 BI -> DISCONNECTED.
    DISCONNECTED: associate with the AP of the next received beacon whose estimate is the larger one.
    Returns (number of handovers, list of (t, x, new_ap, cause)); cause is "rule" (T/H test) or
    "loss" (re-association after a beacon-loss disconnection). A re-association with the SAME AP after
    a disconnection is an outage, not a handover, so it is not counted (fixed after the runs: the
    version used for the predictions counted it; see report 3-3)."""
    hist = {1: [], 2: []}
    last_rx = {1: -1e9, 2: -1e9}
    cur, prev, handovers = start_ap, start_ap, []
    last_rx[cur] = 0.0
    for t, ap, p in trace:
        if cur is not None and t - last_rx[cur] >= BEACON_TIMEOUT:
            prev, cur = cur, None                        # beacon loss -> disconnected
        hist[ap] = (hist[ap] + [p])[-N:]
        last_rx[ap] = t
        est = {a: (np.mean(hist[a]) if hist[a] else -np.inf) for a in (1, 2)}
        if cur is None:
            cur = max((1, 2), key=lambda a: est[a])
            if cur != prev:
                handovers.append((t, float(position(t)), cur, "loss"))
            continue
        other = 3 - cur
        if est[cur] < T and est[other] >= est[cur] + H:
            cur = other
            handovers.append((t, float(position(t)), other, "rule"))
    return len(handovers), handovers


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    print(f"alpha={ALPHA} sigma={SIGMA} dB v={V} m/s BI={BI*1e3:.0f} ms nCh={NCH} D={D} m")
    print(f"PL(d0)={pl_d0(CH_FREQ[1]):.2f}/{pl_d0(CH_FREQ[3]):.2f} dB; mean P(d)= {PT_DBM-pl_d0(CH_FREQ[1]):.2f} - "
          f"{10*ALPHA:.0f} log10 d dBm; mean = -85 dBm at d = "
          f"{10 ** ((PT_DBM - pl_d0(CH_FREQ[1]) - SENS_DBM) / (10 * ALPHA)):.1f} m")
    for na in (0, 1, 2):
        print(f"scan, {NCH} channels, {na} active: {scan_duration(NCH, na)*1e3:.0f} ms;"
              f"  2 channels, {na} active: {scan_duration(2, na)*1e3:.0f} ms")
    xe = equal_power_point()
    print(f"equal mean power at x = {xe:.2f} m (t = {xe/V:.2f} s), P = {mean_power(np.hypot(xe, 2), 1):.1f} dBm")
    xs = np.array([inet_scan_start(rng) for _ in range(2000)])
    print(f"INET scan start (Monte Carlo 2000): mean x = {xs.mean():.1f} m, 5-95% = "
          f"{np.percentile(xs,5):.1f}-{np.percentile(xs,95):.1f} m; sticky = {xs.mean()-xe:.1f} m "
          f"= {(xs.mean()-xe)/V:.1f} s")
    print(f"Q5-6(b) H=6 dB, no noise: x = {hysteresis_point(6):.2f} m ({hysteresis_point(6)-D/2:+.2f} m past middle)")
    T = -75.0
    for N in (1, 10):
        for H in (0, 2, 4, 6, 8, 10):
            res = [roam(beacon_traces(rng), T, H, N) for _ in range(300)]
            nh = np.array([r[0] for r in res])
            last = np.array([r[1][-1][1] if r[1] else np.nan for r in res])
            print(f"T={T} N={N:2d} H={H:2d}: handovers mean {nh.mean():5.2f} (min {nh.min()}, max {nh.max()}), "
                  f"P(exactly 1) = {np.mean(nh==1):.2f}, last at x = {np.nanmean(last):.1f} m")
