"""CA2 phase 1: analytical DCF timing and the slotted contention model.

Imported by phase1.ipynb. L and R always come from ../params.json.
Timing constants are 802.11a / 20 MHz (INET Ieee80211OfdmMode); verify them in Qtenv (Q3-1).
"""
import json
import math
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "..", "params.json")) as f:
    P = json.load(f)
L, R = P["L"], P["R"]          # bytes, Mbps

# 802.11a, 20 MHz channel spacing (us)
SLOT = 9.0
SIFS = 16.0
DIFS = SIFS + 2 * SLOT          # 34 us
CW_MIN, CW_MAX = 15, 1023

# MAC overhead on top of L: 24 B MAC header + 4 B FCS + 3 B LLC (EtherApp uses plain 802.2 LLC)
# -> this is the "L + 31" in omnetpp.ini; confirm the header list in Qtenv (Q3-1).
MAC_OVERHEAD = 31
ACK_BYTES = 14
RTS_BYTES, CTS_BYTES = 20, 14

# 802.11a mandatory rates; INET sends ACK/CTS at the data rate if mandatory, else at the
# next slower mandatory rate (RateSelection::computeResponseAckFrameMode).
MANDATORY = (6, 12, 24)


def ack_rate(r):
    return r if r in MANDATORY else max(m for m in MANDATORY if m < r)


def t_ppdu(nbytes, r):
    """PPDU duration in us for a MAC frame of nbytes at r Mbps (OFDM, N_DBPS = 4r)."""
    return 20.0 + 4.0 * math.ceil((16 + 8 * nbytes + 6) / (4 * r))


B_DATA = L + MAC_OVERHEAD
R_ACK = ack_rate(R)
T_DATA = t_ppdu(B_DATA, R)
T_ACK = t_ppdu(ACK_BYTES, R_ACK)
T_RTS = t_ppdu(RTS_BYTES, R_ACK)
T_CTS = t_ppdu(CTS_BYTES, R_ACK)

TS = DIFS + T_DATA + SIFS + T_ACK   # successful slot
TC = DIFS + T_DATA                  # collision slot
TAU0 = 2.0 / (CW_MIN + 2)


def s1(k_mean=CW_MIN / 2):
    """Single-station throughput (Mbps) with mean backoff k_mean slots."""
    return 8 * L / (DIFS + k_mean * SLOT + T_DATA + SIFS + T_ACK)


def slotted(n, tau):
    """Saturation throughput (Mbps) of the slotted model; n and tau may be arrays."""
    n = np.asarray(n, dtype=float)
    tau = np.asarray(tau, dtype=float)
    p_idle = (1 - tau) ** n
    p_s = n * tau * (1 - tau) ** (n - 1)
    p_c = 1 - p_idle - p_s
    return p_s * 8 * L / (p_idle * SLOT + p_s * TS + p_c * TC)


def tau_from_p(p, n):
    """tau_hat = 1 - (1 - p)^(1/(n-1)), n >= 2."""
    return 1 - (1 - np.asarray(p)) ** (1.0 / (np.asarray(n) - 1))


def jain(x):
    x = np.asarray(x, dtype=float)
    return x.sum() ** 2 / (len(x) * (x ** 2).sum())


if __name__ == "__main__":
    print(f"L={L} B  R={R} Mbps  B_DATA={B_DATA} B  ACK rate={R_ACK} Mbps")
    print(f"T_DATA={T_DATA} us  T_ACK={T_ACK} us  T_RTS={T_RTS} us  T_CTS={T_CTS} us")
    print(f"Ts={TS} us  Tc={TC} us  tau0={TAU0:.4f}  S1={s1():.3f} Mbps")
    ns = np.arange(1, 51)
    s_tau0 = slotted(ns, TAU0)
    s_opt = slotted(ns, 1.0 / ns)
    print(f"tau0 model: max S={s_tau0.max():.3f} at n={ns[s_tau0.argmax()]}")
    for n in (1, 2, 3, 5, 8, 10, 15, 20, 25, 30, 50):
        print(f"  n={n:2d}  S(tau0)={slotted(n, TAU0):6.3f}  S(1/n)={slotted(n, 1/n):6.3f}")
    print(f"tau0 > 1/n from n={int(np.ceil(1/TAU0 + 1e-9))}")
