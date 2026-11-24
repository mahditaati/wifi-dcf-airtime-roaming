"""CA2 phase 2: analytical predictions (written before any phase-2 run).

Imported by phase2.ipynb. Parameters always come from ../params.json.
MPDU = L + UDP 8 + IPv4 20 + LLC/SNAP 8 + MAC header 24 + FCS 4 (confirm the header list in Qtenv, Q4-1).
"""
import itertools
import json
import math
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "..", "params.json")) as f:
    P = json.load(f)
L, N = P["L"], P["n2"]
RATES = [P["Rslow"]] + [P["Rfast"]] * (N - 1)    # Mbps, host[0] is the slow one

SLOT, SIFS = 9.0, 16.0
DIFS = SIFS + 2 * SLOT
CW_MIN = 15
HEADERS = 8 + 20 + 8 + 24 + 4                     # UDP, IPv4, LLC/SNAP, MAC, FCS
B_DATA = L + HEADERS
ACK_BYTES = 14
MANDATORY = (6, 12, 24)


def t_ppdu(nbytes, r):
    return 20.0 + 4.0 * math.ceil((16 + 8 * nbytes + 6) / (4 * r))


def ack_rate(r):
    return max(m for m in MANDATORY if m <= r)


T_DATA = [t_ppdu(B_DATA, r) for r in RATES]
T_ACK = [t_ppdu(ACK_BYTES, ack_rate(r)) for r in RATES]
AIR = [T_DATA[j] + SIFS + T_ACK[j] for j in range(N)]              # airtime per frame (a_i definition)
CYCLE = [DIFS + CW_MIN / 2 * SLOT + AIR[j] for j in range(N)]      # channel time per frame, no collisions


def jain(x):
    return sum(x) ** 2 / (len(x) * sum(v * v for v in x))


def fifo_downlink(stations=range(N)):
    """Per-station throughput (Mbps) with equal frame counts and no collisions (Q4-3)."""
    return 8 * L / sum(CYCLE[j] for j in stations)


def airtime_drr():
    """Per-station throughput (Mbps) when every station gets equal T_DATA airtime (Q4-4)."""
    k = sum(CYCLE[j] / T_DATA[j] for j in range(N))
    return [8 * L / (T_DATA[i] * k) for i in range(N)]


def airtime_share(S):
    """a_i = N_i * (T_DATA,i + SIFS + T_ACK,i) / T for per-station throughputs S (Mbps)."""
    return [S[i] * 1e6 / (8 * L) * AIR[i] * 1e-6 for i in range(N)]


def uplink(tau=0.0732):
    """Rough uplink estimate: slotted model with tau_hat(n=5) measured in phase 1, mixed frame lengths."""
    n = N
    p_idle = (1 - tau) ** n
    p_s = n * tau * (1 - tau) ** (n - 1)
    p_c = 1 - p_idle - p_s
    ts = sum(DIFS + AIR[j] for j in range(n)) / n
    pairs = list(itertools.combinations(range(n), 2))
    tc = sum(DIFS + max(T_DATA[i], T_DATA[j]) for i, j in pairs) / len(pairs)
    return p_s * 8 * L / (p_idle * SLOT + p_s * ts + p_c * tc)


if __name__ == "__main__":
    print(f"MPDU {B_DATA} B; rates {RATES}; T_DATA {T_DATA[:2]} us; T_ACK {T_ACK[:2]} us "
          f"(ACK at {ack_rate(RATES[0])}/{ack_rate(RATES[1])} Mbps)")
    s = fifo_downlink(); s_no = fifo_downlink(range(1, N))
    a = airtime_share([s] * N)
    print(f"FIFO: {s:.3f} Mbps/station, total {N*s:.2f}; without slow {s_no:.3f} (-{100*(1-s/s_no):.1f}%)")
    print(f"FIFO airtime a_slow={a[0]:.3f} a_fast={a[1]:.3f}; slow share of busy airtime "
          f"{AIR[0]/sum(AIR):.3f}; Jain(S)=1, Jain(a)={jain(a):.3f}")
    d = airtime_drr(); ad = airtime_share(d)
    print(f"DRR: slow {d[0]:.3f}, fast {d[1]:.3f}, total {sum(d):.2f} (+{100*(sum(d)/(N*s)-1):.1f}% vs FIFO), "
          f"slow {100*(d[0]/s-1):+.1f}%; Jain(S)={jain(d):.3f}, Jain(a)={jain(ad):.4f}")
    up = uplink()
    print(f"Uplink (rough): total {up:.2f} Mbps, {up/N:.2f}/station")
    lam = N * s * 1e6 / (8 * L)
    print(f"Little FIFO (queue 100): W = {100/lam*1e3:.1f} ms for every station")
    for i in (0, 1):
        print(f"Little DRR (queue 50) host[{i}]: W = {50/(d[i]*1e6/(8*L))*1e3:.1f} ms")
