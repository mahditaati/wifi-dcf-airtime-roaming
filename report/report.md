# Computer Networks CA2 Report — Wi-Fi Performance

Students: 810103468, 810103561

## Group parameters

Output of `python3 ca2_params.py 810103468 810103561`:

| Parameter | Value | Meaning |
|---|---|---|
| L | 800 B | payload per frame |
| R | 48 Mbps | data bitrate (802.11a) |
| n2 | 5 | stations in phase 2 (host[0] is the slow one) |
| Rslow | 9 Mbps | bitrate of the slow station |
| Rfast | 36 Mbps | bitrate of the other stations |
| α | 3.0 | path-loss exponent |
| σ | 5 dB | shadowing standard deviation |
| v | 2.0 m/s | walking speed |
| BI | 200 ms | beacon interval of both APs |
| nCh | 8 | number of scanned channels |
| D | 65 m | distance between the two APs |

> **Note on language.** The prediction tables of Phases 1 and 2 were originally written in Persian and committed before any run of that phase (Phase 1: commit `e0e1c19`; Phase 2: commit `35f3024`). They were later translated to English word for word; no prediction or reasoning was changed. The original text can be checked in those commits.

---

## Phase 1 — DCF contention and the slotted model

### Phase 1 prediction table

> The prediction and reasoning columns were written and committed before the first Phase 1 simulation run and are not changed afterwards.
> Model numbers come from `ca2/phase1/model.py`:
> $T_{DATA}=160\,\mu s$ (831-byte frame at 48 Mbps), $T_{ACK}=28\,\mu s$ (at 24 Mbps), DIFS = 34 µs, σ = 9 µs, CWmin = 15, $\tau_0 = 2/17 \approx 0.118$.

| # | Prediction | Reasoning | Simulation result | Reason for difference |
|---|---|---|---|---|
| P1-1 | The throughput of a single station (n=1) will be about **21.0 Mbps** (well below R=48). | $S_1 = 8L/(DIFS+\bar k\sigma+T_{DATA}+SIFS+T_{ACK}) = 6400/305.5\,\mu s \approx 20.9$ Mbps, with $\bar k = 7.5$. The fixed overheads (DIFS, backoff, SIFS, ACK and the PHY preamble) take about half of the time. | n=1 in Sweep: **20.93 ± 0.02 Mbps** (5 runs). | ✔ Correct. Difference from the formula only 0.08%; the measured mean k over thousands of exchanges per run is close to 7.5 (in the 66 exchanges of the Timing run it was 6.86, which is small-sample noise). The 0.033 µs propagation delay is negligible. |
| P1-2 | The ACK frame is sent at **24 Mbps**, not 48. | 48 is not one of the mandatory 802.11a rates (6, 12, 24); a control response is sent at the highest mandatory rate below the data rate. | ✔ ACK at **24 Mbps**, duration 28 µs. | Correct. In the Timing trace, the idle gap before each DATA minus DIFS is an exact integer multiple of 9 µs only if $T_{ACK}=28$ (at 48 Mbps it would be 24 µs and k would not be an integer). The ACK signal on the medium is 216 bits = 2 symbols of 96 bits + 24-bit SIGNAL field, i.e. $N_{DBPS}=96$ ↔ 24 Mbps. |
| P1-3 | At n=30 the simulated throughput will be **much higher** than the $\tau_0$ model: the model gives about 3.1 Mbps, but we predict about **14 to 16 Mbps** for the simulation. | The $\tau_0$ model assumes the contention window is always CWmin; at n=30, $\tau_0 \gg 1/n$ and almost every non-idle slot is a collision. In the simulation, binary exponential backoff doubles the window after each collision and pushes the effective τ down to about 1/n; the model with τ=1/n gives about 16.7 Mbps. Since the real τ is still a bit larger than the optimum, we expect a little less than that. | n=30: **16.80 ± 0.07 Mbps**; $\tau_0$ model = 3.09 (error −81.6%); $\hat\tau$ model = 18.58 (+10.6%). | The direction was right (far above the $\tau_0$ model), but the number is slightly above the 14–16 range. Reason: we assumed the real τ stays a bit **larger** than 1/n, but $\hat\tau(30)=0.0254$ is **smaller** than $1/n=0.033$; and since a collision (194 µs) is far more expensive than an idle slot (9 µs), a τ below 1/n increases throughput rather than decreasing it (the true S-optimum at n=30 is about $\tau^*=0.0094$). |
| P1-4 | As n grows, the simulated throughput curve, after a shallow maximum at n=2 to 3, decreases only **slowly**, whereas the $\tau_0$ model collapses after n≈5. | Two opposing effects: with more n there are fewer idle slots (gain) and more collisions (loss). With a fixed τ the second effect dominates; exponential backoff keeps it in check. | Maximum at **n=2** (21.62 Mbps), then a slow decrease to 16.80 at n=30 (−22%); the $\tau_0$ model collapses from n≈5. | ✔ Correct. Exponential backoff enlarges the effective window as n grows ($\hat\tau$ from 0.110 at n=2 to 0.025 at n=30) and contains the growth of collisions. |
| P1-5 | In the hidden scenario the AP hears both stations, but the stations do not hear each other. | Free space, Pt = 20 mW, f = 5.17 GHz: power at 100 m about −73.7 dBm (above the −77 threshold) and at 200 m about −79.7 dBm (below the threshold). | Pr at the AP = −73.71 dBm, Pr at the other station = −79.73 dBm. | ✔ Correct; the first is above the −77 threshold and the second below it. In the HiddenTrace trace, the stations also do not hear each other's frames but do hear the AP's ACKs. |
| P1-6 | Without RTS/CTS: total throughput about **8 to 12 Mbps** (far below the ~22 of a normal n=2), the two stations' shares nearly equal and Jain's index close to 1 (average over 5 repetitions), but with large variation between repetitions. | Carrier sensing does not work, so any data frame starting within the ±160 µs vulnerable window of the other frame collides and the whole frame time is wasted. Exponential backoff lowers the collision probability, but at the cost of many idle slots. The scenario is symmetric, so it is fair on average. | Total **19.26 ± 0.17 Mbps**; shares **unequal** in every run (e.g. 3.2 and 16.0), mean Jain 0.82 (minimum 0.69); $\hat p=0.11$. | ✘ Wrong. We assumed both stations are active at the same time and collide constantly. In practice **channel capture** happens: a station that succeeds once resets CW to 15 and sends back to back; the losing station doubles CW after every failure (up to 1023), spends most of its time in long backoffs, and whenever it does send it almost certainly overlaps the winner's frame or the AP's ACK. So most of the time the channel behaves like n=1 (S≈S1≈21) and total throughput stays high, but short-term fairness is lost; the winner role occasionally switches (after a frame is dropped at the retry limit and CW is reset), which is why the shares swap between runs. |
| P1-7 | With RTS/CTS: total throughput **slightly higher**, about **14 to 17 Mbps**; equal shares and less variation between repetitions. | The AP's CTS sets the NAV of the hidden station; collisions happen only on the short RTS (28 µs). The overhead per success is RTS+CTS+2·SIFS = 88 µs, but the saving per collision is about $T_{DATA}-T_{RTS} = 132\,\mu s$, and there are many collisions in the hidden case, so we expect a net gain. The ideal collision-free ceiling is about 6400/(326+67.5) ≈ 16 Mbps. | Total **14.10 ± 0.04 Mbps** (**−26.8%** vs. without RTS); shares 7.03 and 7.07, Jain 0.999; very little variation between runs. | ✘ Wrong about total throughput, right about fairness and stability. Two mistakes in the reasoning: (1) we assumed a high collision probability without RTS, but because of channel capture there are only 0.064 collisions per success, so the saving (8.4 µs per success) is far below the 88 µs overhead; (2) the RTS frames themselves collide: the RTS failure probability is about **0.22** (nobody hears the hidden station's RTS, and both start their backoff at the same moment after the AP's ACK), and each failure also costs a CTS timeout and a larger CW. The fixed-overhead model gives 15.5 Mbps; the rest of the drop to 14.1 is due to these RTS collisions. |
| P1-8 | For longer frames or a lower bitrate, the benefit of RTS/CTS becomes **larger**. | The saving per collision grows with $T_{DATA}$, while the RTS/CTS overhead is roughly constant. | Not simulated directly; with this scenario's numbers, RTS pays off when $0.064\,(T_{DATA}-28) > 88$, i.e. $T_{DATA} \gtrsim 1400\,\mu s$. | The direction is right (the saving grows with $T_{DATA}$ and the overhead is constant), but since collisions are rare in this scenario, the break-even point is far above our 160 µs frame (e.g. a 1500-byte frame at 6 to 9 Mbps). |

### 1-1 Timing of one exchange

All numbers in this section are extracted from `results/Timing-#0.elog` by the cells of section 1-1 in `ca2/phase1/phase1.ipynb`.

![Screenshot 1: Sequence Chart of Timing-#0.elog (ap and host[0], linear timeline, 2–3 exchanges with DIFS, backoff, DATA, SIFS, ACK)](figures/s1_timing_sequence_chart.png)

**Q3-1.** Scenario parameters (802.11a, 20 MHz channel). The module parameters `cwMin`, `cwMax` and `difsn` of `host[0].wlan.mac.dcf.channelAccess` are `-1` (recorded so in `results/Timing-#0.sca`), which in INET means "take the value of the PHY mode"; the 802.11a OFDM mode gives the values below, and the eventlog timings of Q3-2 confirm each of them (SIFS = 16.0 µs, DIFS = 34.0 µs, every idle gap minus DIFS is a whole number of 9 µs slots, largest k = 15):

| Parameter | Value |
|---|---|
| slot (σ) | 9 µs |
| SIFS | 16 µs |
| DIFS = SIFS + 2σ | 34 µs |
| CWmin | 15 |
| CWmax | 1023 |

Headers added to L = 800 B (clicking the data frame in Qtenv): LLC header (IEEE 802.2) 3 B, 802.11 MAC header 24 B, FCS trailer 4 B. So $B_{DATA} = 800+3+24+4 = 831$ B and $B_{ACK} = 14$ B.
Independent check: the DATA signal on the medium in the eventlog is 6744 bits = 35 OFDM symbols × 192 bits + 24-bit SIGNAL field, and $\lceil (16+8\cdot 831+6)/192 \rceil = 35$ ✔. For the ACK: 216 bits = 2 × 96 + 24 ✔.

**Q3-2.** Durations (measured in the Sequence Chart / eventlog vs. computed):

| Interval | Measured | Computed |
|---|---|---|
| DIFS | 34.0 µs (fourth exchange, k=0: end of ACK to start of DATA) | 16 + 2·9 = 34 µs |
| Backoff | k·9 µs (e.g. 135 µs for k=15) | k·σ |
| DATA | 160.0 µs | $20 + 4\lceil 6670/192\rceil = 160$ µs |
| SIFS | 16.0 µs (= 176.03 − 160 − 0.03 propagation) | 16 µs |
| ACK | 28.0 µs | $20 + 4\lceil 134/96\rceil = 28$ µs |

The time from the start of DATA to the start of the ACK is exactly 176.033 µs in all 66 exchanges (0.033 µs is the propagation delay over 10 m).
The ACK is sent at **24 Mbps**, not 48: control response frames (ACK and CTS) must be sent at a rate of the basic rate set so that every station can receive them; in INET the response rate is the highest mandatory 802.11a rate (6, 12, 24) not above the rate of the received data frame. 48 is not mandatory, so 24.
Number of backoff slots ($k = (\text{idle} - DIFS)/\sigma$) for 5 consecutive exchanges (exchanges 2 to 6): **15, 5, 0, 3, 11**. The first frame had k=12. Mean k over the 66 exchanges = 6.86.

**Q3-3.**
$$S_1 = \frac{8L}{DIFS + \bar k\sigma + T_{DATA} + SIFS + T_{ACK}} = \frac{6400}{34 + 67.5 + 160 + 16 + 28} = \frac{6400}{305.5} = 20.95\ \text{Mbps}$$
with $\bar k = CW_{min}/2 = 7.5$ (k uniform on 0..15). Simulation (n=1 from Sweep, 5 runs): **20.93 ± 0.02 Mbps** — a difference of 0.08%. The only assumptions that do not hold exactly: the sample mean of k over thousands of exchanges differs slightly from 7.5, and the propagation delay (0.03 µs each way) is not in the formula; each contributes less than 0.1%.

### 1-2 The slotted model

**Q3-4.** With $\tau_0 = 2/(CW_{min}+2) = 0.1176$, $T_s = DIFS+T_{DATA}+SIFS+T_{ACK} = 238$ µs and $T_c = DIFS + T_{DATA} = 194$ µs:

![model](../ca2/phase1/model_S_vs_n.png)

- At n=1: $P_{idle} = 1-\tau$, $P_s = \tau$, $P_c = 0$ ⇒ $S = \frac{\tau\cdot 8L}{(1-\tau)\sigma + \tau T_s} = \frac{8L}{\frac{1-\tau}{\tau}\sigma + T_s}$, and $\frac{1-\tau_0}{\tau_0} = \frac{CW_{min}}{2} = 7.5$, so it is exactly $S_1 = 20.949$ Mbps.
- The $\tau_0$ model has its maximum at **n = 2** (22.48 Mbps).
- Two opposing effects: as n grows, the idle-slot probability $(1-\tau)^n$ falls (less time wasted in backoff, a gain), but the collision probability rises and each collision wastes 194 µs (a loss). From n=1 to 2 the first effect dominates; after that the second, and since τ is fixed, for large n almost every non-idle slot is a collision (n=30: 3.09, n=50: 0.42 Mbps).

**Q3-5.** $f(\tau) = n\tau(1-\tau)^{n-1}$:
$$f'(\tau) = n(1-\tau)^{n-2}\big[(1-\tau) - (n-1)\tau\big] = n(1-\tau)^{n-2}(1-n\tau) = 0 \Rightarrow \tau = 1/n$$
(The derivative is positive for τ<1/n and negative after it, so this is a maximum.) The maximum is $P_s^{max} = (1-1/n)^{n-1}$, which goes from 0.5 at n=2 to 0.374 at n=30 and tends to $1/e \approx 0.368$. Model throughput with τ=1/n: n=10: 16.92, n=30: 16.68, and in the limit about **16.57 Mbps**.
Note: τ=1/n maximizes the success probability per slot, not S; since an idle slot (9 µs) is much cheaper than a collision (194 µs), the τ that maximizes S is smaller (numerically: n=30 ⇒ $\tau^* = 0.0094$, $n\tau^* \approx 0.28$, S = 21.4 Mbps). This is why for n ≤ 8 the $\tau_0$ curve lies above the 1/n curve.
For **n ≥ 9** we have $\tau_0 > 1/n$ (since $1/\tau_0 = 8.5$): stations are too aggressive, slots are mostly collisions, and the $\tau_0$ model's throughput collapses.
How binary exponential backoff pushes τ toward the right value without knowing n: every collision doubles CW, so each station's τ reacts to the collision probability it "sees". The larger n, the more collisions, the larger the mean CW and the smaller τ; this feedback loop brings τ down roughly in proportion to 1/n (in CwTrace with n=10, all CW values from 15 to 1023 occur).

**Prediction before 1-3:** rows P1-3 and P1-4 of the prediction table.

### 1-3 Model vs. simulation

The `Sweep` config (bottom of the Phase 1 `omnetpp.ini`):
```ini
[Config Sweep]
*.n = ${n=1,2,3,5,8,10,15,20,25,30}
repeat = 5
```
Run with `opp_runall -j8 inet -u Cmdenv -n .. -c Sweep omnetpp.ini` (50 runs).

![Screenshot 2: S vs. n with 95% confidence intervals in the IDE Analysis Tool](figures/s2_sweep_analysis_tool.png)

**Q3-6.** Every time a station transmits a data frame is one "attempt". $N_{first}$ counts frames sent on their first attempt and $N_{retry}$ counts retransmissions, so the denominator $N_{retry}+N_{first}$ is the total number of attempts. An attempt failed if it was followed either by a retransmission (one $N_{retry}$) or by the frame being dropped at the retry limit (one $N_{drop}$), so the numerator is the number of failed attempts. In this scenario the only cause of failure is a collision (error-free channel, everyone hears everyone), so the ratio of failed attempts to all attempts estimates p = the probability that an attempt collides.

**Q3-7.**

![sweep](../ca2/phase1/sweep_vs_model.png)

| n | Simulated S (Mbps) | $\hat p$ | $\hat\tau$ | 1/n | $\tau_0$ model | $\hat\tau$ model | $\tau_0$ error | $\hat\tau$ error |
|---|---|---|---|---|---|---|---|---|
| 1 | 20.93 ± 0.02 | 0 | – | 1 | 20.95 | 20.95 | +0.1% | +0.1% |
| 2 | 21.62 ± 0.04 | 0.110 | 0.110 | 0.500 | 22.48 | 22.35 | +4.0% | +3.4% |
| 3 | 21.41 ± 0.03 | 0.178 | 0.093 | 0.333 | 22.26 | 22.24 | +4.0% | +3.9% |
| 5 | 20.71 ± 0.03 | 0.262 | 0.073 | 0.200 | 20.61 | 21.77 | −0.5% | +5.2% |
| 8 | 19.83 ± 0.06 | 0.337 | 0.057 | 0.125 | 17.51 | 21.12 | −11.7% | +6.5% |
| 10 | 19.37 ± 0.05 | 0.369 | 0.050 | 0.100 | 15.46 | 20.77 | −20.2% | +7.3% |
| 15 | 18.47 ± 0.06 | 0.430 | 0.039 | 0.067 | 10.93 | 20.04 | −40.8% | +8.5% |
| 20 | 17.80 ± 0.04 | 0.471 | 0.033 | 0.050 | 7.41 | 19.46 | −58.4% | +9.3% |
| 25 | 17.23 ± 0.06 | 0.503 | 0.029 | 0.040 | 4.85 | 18.97 | −71.8% | +10.1% |
| 30 | 16.80 ± 0.07 | 0.526 | 0.025 | 0.033 | 3.09 | 18.58 | −81.6% | +10.6% |

![tau](../ca2/phase1/tau_hat.png)

- For all n≥2, $\hat\tau$ is far below $\tau_0 = 0.118$ and falls roughly like 1/n as n grows, but always stays **below** 1/n (n=30: 0.025 vs. 0.033).
- The $\hat\tau$ model is much closer: at n=30 the relative error of the $\tau_0$ model is **−81.6%** and that of the $\hat\tau$ model **+10.6%**.
- Share of each assumption in the n=30 error: replacing only the assumption "fixed window CWmin" ($\tau_0$) by the measured $\hat\tau$ moves the model from −81.6% to +10.6% (a shift of 92 percentage points), so the whole under-estimation comes from the fixed-window assumption. The remaining +10.6% over-estimation comes from the other idealizations of the slotted model (e.g. a collision is charged only DIFS + $T_{DATA}$, while in INET the colliding stations also wait for an ACK timeout and the others use EIFS); as the assignment says, it is only reported here.
- What this says about BEB: the large error of the $\tau_0$ model comes almost entirely from the "fixed window CWmin" assumption. Exponential backoff brings τ into the right region without knowing n; and since the S-optimal τ is even smaller than 1/n, $\hat\tau$ being below 1/n helps throughput. The gentle decline of the simulated S (21.6 → 16.8) is the result of this self-tuning.
- The $\hat\tau$ model slightly overestimates (3% to 11%, growing with n); as the assignment says, this is only reported.

### 1-4 Hidden terminal and RTS/CTS

**Q3-8.** Transmit power: `radio.transmitter.power` = 20 mW = 13.01 dBm. Center frequency: the radio uses band "5 GHz (20 MHz)", channel 8, and INET's `Ieee80211Transmitter` sets the carrier from the band at run time: $f = 5\,\text{GHz} + 10\,\text{MHz} + 20\,\text{MHz}\cdot 8 = 5.17$ GHz. (Careful in Qtenv: the NED parameter `centerFrequency` still shows its unused default 2.412 GHz, also in the `.sca`; the frequency actually used is the one in the analog model of each transmitted signal, 5.17 GHz.) So λ = c/f = 5.80 cm. With free space $P_r = P_t(\lambda/4\pi d)^2$:
- At the AP (d = 100 m): **−73.71 dBm** > −77 dBm ⇒ received and sensed.
- At the other station (d = 200 m): **−79.73 dBm** < −77 dBm ⇒ neither received nor does it mark the channel busy.
So the AP hears both, but the stations are hidden from each other. Throughput predictions: rows P1-5 to P1-7.

**Q3-9.** 5 repetitions of each case (`Hidden`):

| Case | Total throughput (Mbps) | host[0] | host[1] | Jain (mean / min) | $\hat p$ |
|---|---|---|---|---|---|
| Without RTS/CTS | 19.26 ± 0.17 | 7.81 | 11.44 | 0.821 / 0.694 | 0.113 |
| With RTS/CTS | 14.10 ± 0.04 | 7.03 | 7.07 | 0.999 / 0.998 | 0.004* |

Per-run values without RTS (host[0] / host[1]): 5.20/14.04, 4.78/14.29, 11.73/7.63, 14.11/5.30, 3.22/15.96 — in every run one station dominates, and which one is random.
\* With RTS/CTS, $\hat p$ counts only data-frame retries, which are almost zero; the RTS failure probability = 1 − (successes)/(RTS sent) = **0.222**.
(Per-station throughput from that station's `packetReceivedFromPeer:count`; with RTS/CTS divided by 2 because both CTS and ACK are counted. The sum of the two stations equals the `ap.sink` counter.)

Simulation vs. prediction and the fixed-overhead model of Q3-10:

![hidden](../ca2/phase1/hidden_vs_model.png)

![Screenshot 3: HiddenTrace-rtsThreshold=3000B-#0.elog — two data frames collide at the AP (around t = 2.70 ms host[0] starts in the middle of host[1]'s frame)](figures/s3_hidden_collision.png)
![Screenshot 4: HiddenTrace-rtsThreshold=100B-#0.elog — the second station receives only the AP's CTS, sets its NAV and stays silent](figures/s4_hidden_rts_nav.png)

**Did RTS/CTS increase total throughput? No** — it decreased it by 26.8%. What improved is **fairness and predictability**: without RTS we have channel capture (the winner sends back to back with CW=15; the loser doubles CW with every failure, spends most of its time in long backoffs, and when it does send it almost always overlaps the winner's DATA or the AP's ACK); Jain drops as low as 0.69. With RTS/CTS, the AP's CTS and ACK, which both stations hear, keep them in step, collisions only hit the short RTS, and no station is locked out for long: Jain 0.999 and a confidence interval of the total four times narrower.

**Q3-10.** With $T_{RTS} = T_{CTS} = 28$ µs (24 Mbps):
- Overhead per success: $T_{RTS} + T_{CTS} + 2\,SIFS = 28+28+32 = 88$ µs.
- Saving per collision: a collision wastes only $T_{RTS}$ instead of $T_{DATA}$: $160 - 28 = 132$ µs.
- Without RTS, $\hat p = 0.113$ ⇒ failed attempts per success $\hat p/(1-\hat p) = 0.128$, and since each collision destroys two frames, **0.064 collisions per success**.
- Expected saving = 0.064 × 132 = **8.4 µs** vs. an overhead of **88 µs** ⇒ net loss of about 79.6 µs per frame. Without RTS each delivered frame takes 332.3 µs of channel time ⇒ expected $6400/(332.3+79.6) = 15.5$ Mbps (−19%).
- Measured: 14.10 Mbps (−26.8%). The rest of the difference comes from collisions of the RTS frames themselves (probability 0.22), which the calculation above assumed to be zero: each RTS failure wastes the RTS plus the CTS timeout and enlarges CW.
- For longer frames or a lower bitrate, $T_{DATA}$ and thus the saving per collision grow while the overhead stays fixed (RTS/CTS at the basic rate); with 0.064 collisions per success, the net gain starts at about $T_{DATA} > 1400$ µs. In scenarios with more hidden-node collisions (more stations, no channel capture) this threshold is lower.

---

## Phase 2 — Performance anomaly and airtime fairness

### Phase 2 prediction table

> The prediction and reasoning columns were written and committed before the first Phase 2 simulation run and are not changed afterwards.
> Numbers from `ca2/phase2/model.py`: n = 5, host[0] at 9 Mbps and the others at 36 Mbps, L = 800 B.
> Frame assumption: L + UDP 8 + IPv4 20 + LLC/SNAP 8 + MAC 24 + FCS 4 = **864 B** ⇒ $T_{DATA}$ = **792 µs** (slow) and **216 µs** (fast); slow ACK at 6 Mbps = **44 µs**, fast ACK at 24 Mbps = **28 µs**.
> Channel time per frame without collisions: $c_j = DIFS + 7.5\sigma + T_{DATA,j} + SIFS + T_{ACK,j}$ ⇒ 953.5 µs (slow), 361.5 µs (fast).

| # | Prediction | Reasoning | Simulation result | Reason for difference |
|---|---|---|---|---|
| P2-1 | MPDU = 864 B; $T_{DATA}$ = 792 / 216 µs; $T_{ACK}$ = 44 / 28 µs (slow / fast). | UDP, IP, LLC/SNAP, MAC and FCS headers on top of L; ACK at the highest mandatory rate (6, 12, 24) not above the data rate: 9 ⇒ 6 and 36 ⇒ 24. | Signal lengths on the medium: slow data 6972 bits (193 symbols × 36 + 24), fast data 7080 bits (49 × 144 + 24), slow ACK 168 bits (6 × 24 + 24), fast ACK 216 bits ⇒ **792 / 216 / 44 / 28 µs** ✔. | Correct. The signal lengths constrain the MPDU to 862–865 bytes, consistent with 864; screenshot 5 confirms it exactly (a full queue holds 50 pk = 43200 B = 50 × 864 B). |
| P2-2 | **Uplink**: throughput of all five stations nearly **equal**, about **2.5 Mbps** (total about 12.4); the slow station uses about 3.3 times the airtime of each fast station; Jain of throughput ≈ 1 and Jain of airtime ≈ 0.72. | On average DCF gives every station an **equal number of transmit opportunities**, not equal time; so equal frame counts, with 852 µs of airtime per slow frame vs. 260 µs per fast frame. The total was estimated with the slotted model, $\hat\tau(5)=0.073$ from Phase 1, and an average collision length (collisions involving the slow frame are long). | Total **12.44 ± 0.10 Mbps**; slow **2.20 ± 0.06**, fast stations 2.41 to 2.67; $a_{slow}$ = 0.293, $a_{fast}$ ≈ 0.10; Jain of throughput **0.994**, Jain of airtime **0.778**. | The total and the anomaly were predicted correctly (total off by 0.5%). But the slow station sends about 15% fewer frames than the fast ones, although its collision probability is the same as theirs (0.27 vs. 0.26); i.e. it gets **fewer attempts** (3438 vs. 3887 first attempts). Likely explanation: in a collision that involves the slow station, the slow frame is always the longest; the colliding fast station's ACK timeout expires in the middle of the slow frame and it starts contending right after the medium becomes idle, whereas the slow station only starts waiting for its ACK at the end of its own frame and returns to contention later. The model's "equal opportunity" assumption is slightly violated here, which raises the airtime Jain from 0.72 to 0.78. |
| P2-3 | **DownlinkFifo**: **2.67 Mbps** per station, total **13.34 Mbps**; $a_{slow}$ = 0.355 and $a_{fast}$ = 0.108; the slow station takes **45%** of the busy airtime; Jain of throughput ≈ 1 and Jain of airtime ≈ **0.72**. | Only the AP sends wireless data, so there are no collisions (ACKs come after SIFS and nobody contends during SIFS). A shared FIFO with equal input ⇒ equal frame counts ⇒ $S = 8L/\sum_j c_j = 6400/2399.5$. | **2.67 Mbps** per station (2.65 to 2.68), total **13.34 ± 0.02**; $a_{slow}$ = 0.355, $a_{fast}$ ≈ 0.108; slow station's share of the busy airtime **0.450**; Jain of throughput 0.9999, Jain of airtime **0.719**; no retransmissions at the AP (0 of 20840). | ✔ Formula vs. simulation differ by **0.01%**. All model assumptions hold here: a single sender (no collisions), the FIFO gives equal frame counts, and the mean k over thousands of frames is 7.5. |
| P2-4 | Without the slow station (4 fast), each fast station would get **4.43 Mbps** ⇒ the slow station reduces each fast station's throughput by **39.7%**. | The same formula with $\sum_j c_j = 4 \times 361.5$. | Formula: 4.43 Mbps (no separate run). | The 39.7% reduction is a result of the formula; since the formula was accurate to 0.01% with the slow station present, it is reliable for 4 fast stations too. In the low-load experiment (P2-7), where the slow station is practically absent, the fast stations got **4.42 Mbps**, confirming this number. |
| P2-5 | **DownlinkAirtime** (Q4-4): formula $S_i = \dfrac{8L}{T_{DATA,i}\sum_j c_j/T_{DATA,j}}$ ⇒ slow **1.02 Mbps**, fast **3.75 Mbps**, total **16.03 Mbps** (**+20.2%** vs. FIFO), slow station **−61.6%**; Jain of throughput ≈ **0.90**, Jain of airtime ≈ **0.998**. | If every station gets equal data airtime $A$: $N_i = A/T_{DATA,i}$ and total time $T = A\sum_j c_j/T_{DATA,j}$. The time freed from the slow station (whose effective rate per microsecond is lower) goes to the fast stations, so the total rises. The airtime Jain is not exactly 1 because the cost is only $T_{DATA}$ while $a_i$ includes SIFS + ACK, and the ACK share differs between slow (44 + 16 over 792) and fast (28 + 16 over 216). | Slow **1.023 ± 0.001**, fast **3.750 ± 0.003**; total **16.02 Mbps** (**+20.1%**); slow **−61.6%**; Jain of throughput **0.896**, Jain of airtime **0.998**; difference from the formula below **0.07%**. | ✔ Correct. The scheduler works correctly (the assignment's criterion: below 1%). The remaining difference comes from the variation of k and the last unfinished round. |
| P2-6 | End-to-end delay (Q4-7): FIFO about **48 ms** for **all** stations; Airtime: slow about **313 ms** and fast about **85 ms**. | Little's law with an always-full queue: $W = Q/\lambda$. FIFO: Q = 100 and total λ = 2084 frames/s, everyone in one queue. Airtime: Q = 50 per station, λ slow = 160 and λ fast = 586 frames/s. The 1 Gbps wire is negligible. | FIFO: host[0] **49.2 ms**, host[1] **48.7 ms**; Airtime: host[0] **314.0 ms**, host[1] **85.9 ms**. | ✔ Differences of 0.3% to 2.5%. What Little's law does not count: the service time of the frame itself in the MAC (one frame being transmitted outside the queue, a few hundred microseconds) and the server-to-AP path; that is why the measurements are slightly higher. |
| P2-7 | Light slow load with **FIFO** (Q4-8): the slow station gets **almost nothing** (a few frames per second out of 40); each fast station about **4.43 Mbps**; delay of the host[0] frames that arrive about **36 ms**. | The shared drop-tail queue is always full with four saturated flows; each free place opened by a departing frame is almost always taken by a fast frame (probability of the slow one 40 / 80040). The frames that do get in wait behind 100 frames: 100 / 2766. | host[0]: **0.011 Mbps** (about 1.8 frames/s out of 40); fast stations **4.40 to 4.44**; host[0] delay **37.4 ms**; about 77 thousand queue drops per run. | ✔ Correct, even the numbers. The shared drop-tail queue starves the light station, because the high-volume flows take the free queue places. |
| P2-8 | Light slow load with **Airtime**: the slow station gets **all** of its load (**0.256 Mbps**); each fast station about **4.26 Mbps**; host[0] delay only **a few milliseconds** (about 2 to 9 ms). | Separate queue ⇒ the light load is not dropped. The slow station's airtime demand (40 × 953.5 µs ≈ 3.8%) is far below its fair share (20%); the scheduler only sets a ceiling, and unused time goes to the others. Delay: an empty queue has zero credit, so it waits one to two DRR rounds (each about 4.3 ms). | host[0]: **0.265 ± 0.021 Mbps** (= offered 0.256 within Poisson noise), its queue has **no** drops; fast stations **4.248**; host[0] delay **7.05 ms** (fast 75.9 ms). | ✔ Correct. The 7.05 ms can be explained more precisely: a new frame enters an empty queue with zero credit. When the round robin reaches this queue (on average half a round, about 2.2 ms) it only receives a quantum and its turn is skipped. It then waits one more full round (4 fast stations, each about 3 frames of 361.5 µs, about 4.3 ms). Adding about 1 ms for its own transmission gives about 7.5 ms. |
| P2-9 | AP queue scheduling **cannot** fix the uplink anomaly. | In the uplink each station decides on its own, via DCF, when to send; the AP's queues are empty and the AP has no control over the stations' transmissions. Only in the downlink is the AP the one deciding. | (Argument only, no run.) | Explained in section 2-3. |

### 2-1 The anomaly in both directions

All numbers come from the cells of section 2-1 in `ca2/phase2/phase2.ipynb`. Runs (in `ca2/phase2`, after building the `ca2` library, 5 repetitions per config):
```
opp_runall -j8 inet -n .. -l ../ca2 -u Cmdenv -c <Config> --repeat=5 omnetpp.ini
```

**Q4-1.** Headers added to L = 800 B (clicking the data frame in Qtenv): UDP 8 B, IPv4 20 B, LLC/SNAP 8 B (3 B LLC + 5 B SNAP for the IPv4 EtherType), MAC header 24 B, FCS 4 B ⇒ **MPDU = 864 B**.

| | Slow (9 Mbps) | Fast (36 Mbps) |
|---|---|---|
| $N_{DBPS}$ | 36 | 144 |
| $T_{DATA}$ | 20 + 4·⌈6934/36⌉ = **792 µs** | 20 + 4·⌈6934/144⌉ = **216 µs** |
| ACK rate | 6 Mbps | 24 Mbps |
| $T_{ACK}$ | 20 + 4·⌈134/24⌉ = **44 µs** | **28 µs** |
| Signal length in the eventlog | 6972 bits ✔ | 7080 bits ✔ |

The signal lengths come from the `FrameTrace` config (5 ms of DownlinkFifo with an eventlog, bottom of the Phase 2 `omnetpp.ini`; file `results/FrameTrace-#0.elog`; first cell of section 2-1 in the notebook). On-air bits = 24-bit SIGNAL field + $n_{sym} \cdot N_{DBPS}$, so each length gives the number of OFDM symbols and a range for the MAC frame size: slow DATA 862–865 B and fast DATA 862–879 B, consistent with 864 B. The slow ACK (168 bits) fits both 6 Mbps (6 symbols, 44 µs) and 12 Mbps (3 symbols, 32 µs); the backoff test of Phase 1 decides it: the idle time after a slow ACK minus DIFS is a whole number of slots only with 44 µs (11.00 and 4.00 slots, vs. 12.34 and 5.34 with 32 µs), so the slow ACK is sent at **6 Mbps**. Screenshot 5 (section 2-2) gives a direct check of the frame size: each full per-station queue shows "contains 50 pk (43200 B)", i.e. exactly **864 B** per frame.

**Q4-2.** 5 repetitions; per-station throughput (Mbps, mean ± 95% CI) and airtime share $a_i = N_i(T_{DATA,i}+SIFS+T_{ACK,i})/T$:

| Station | Uplink: S | Uplink: $a_i$ | DownlinkFifo: S | DownlinkFifo: $a_i$ |
|---|---|---|---|---|
| host[0] (slow) | 2.200 ± 0.061 | 0.293 | 2.666 ± 0.015 | 0.355 |
| host[1] | 2.487 ± 0.106 | 0.101 | 2.683 ± 0.039 | 0.109 |
| host[2] | 2.670 ± 0.143 | 0.109 | 2.650 ± 0.013 | 0.108 |
| host[3] | 2.673 ± 0.047 | 0.109 | 2.673 ± 0.040 | 0.109 |
| host[4] | 2.408 ± 0.104 | 0.098 | 2.665 ± 0.048 | 0.108 |
| **Total** | **12.44 ± 0.10** | 0.709 | **13.34 ± 0.02** | 0.788 |
| Jain of throughput | 0.994 | | 0.9999 | |
| Jain of airtime | | 0.778 | | 0.719 |

Why is the throughput of slow and fast nearly equal while their airtime is very different? DCF (and the FIFO queue in the downlink) gives equal **transmit opportunities**, i.e. equal frame counts, not equal time. Since every frame carries 800 bytes of payload, throughput comes out equal; but each slow frame occupies the channel for 852 µs and each fast frame for 260 µs. The result: everyone is dragged down to the speed of the slowest station (the performance anomaly). In DownlinkFifo the slow station takes **45%** of the used airtime (0.355 of 0.788), while it is one fifth of the stations.
In the Uplink the slow station got about 15% less than the fast ones; the reason is given in row P2-2 of the prediction table.

**Q4-3.** In DownlinkFifo only the AP sends wireless data; the stations only send ACKs, and only SIFS after a data frame addressed to them, when nobody else is allowed to send (everyone needs DIFS to transmit). So two senders never contend at the same time and there are no collisions (AP: 0 retransmissions out of 20840).
With FIFO and equal load, in each "round" each station gets one frame, and frame $j$ occupies the channel for $DIFS + \frac{CW_{min}}{2}\sigma + T_{DATA,j} + SIFS + T_{ACK,j}$, so:
$$S = \frac{8L}{\sum_j \left(DIFS + \frac{CW_{min}}{2}\sigma + T_{DATA,j} + SIFS + T_{ACK,j}\right)} = \frac{6400}{953.5 + 4\times 361.5} = 2.667\ \text{Mbps}$$
Simulation (mean of 5 stations × 5 runs): **2.6675 Mbps** — a difference of 0.01%.
Without the slow station (4 fast): $6400/1446 = 4.426$ Mbps ⇒ the presence of one slow station reduces each fast station's throughput by **39.7%**.

### 2-2 The airtime-fair scheduler

**Prediction (Q4-4):** row P2-5 of the table, committed before the first run. If every station gets equal data airtime $A$: $N_i = A/T_{DATA,i}$ and $T = \sum_j N_j c_j = A\sum_j c_j/T_{DATA,j}$, so
$$S_i = \frac{8L\,N_i}{T} = \frac{8L}{T_{DATA,i}\sum_j c_j / T_{DATA,j}}$$
with $\sum_j c_j/T_{DATA,j} = 953.5/792 + 4\times 361.5/216 = 7.898$ ⇒ slow **1.023**, fast **3.751 Mbps**.

**Q4-5.** DownlinkAirtime, 5 repetitions:

| Station | Simulation (Mbps) | Formula | Difference | $a_i$ |
|---|---|---|---|---|
| host[0] (slow) | 1.0226 ± 0.0010 | 1.0231 | −0.05% | 0.136 |
| host[1] | 3.7501 ± 0.0031 | 3.7514 | −0.03% | 0.152 |
| host[2] | 3.7490 ± 0.0028 | 3.7514 | −0.06% | 0.152 |
| host[3] | 3.7494 ± 0.0035 | 3.7514 | −0.05% | 0.152 |
| host[4] | 3.7500 ± 0.0031 | 3.7514 | −0.04% | 0.152 |
| **Total** | **16.02 ± 0.01** | 16.03 | | |

- Total throughput gain over FIFO: **+20.1%** (13.34 ⇒ 16.02). Slow station: **−61.6%** (2.67 ⇒ 1.02).
- Jain of throughput: **0.896** (down from 0.9999 with FIFO); Jain of airtime: **0.998** (up from 0.719 with FIFO).
- Model vs. simulation for all three configs (throughput with the model as black marks, airtime share, and the Little's-law delays of 2-3):

![phase 2](../ca2/phase2/phase2_model_vs_sim.png)

- Why the Jain of $a_i$ is not exactly 1: the scheduler charges each frame only $T_{DATA}$, but $a_i$ also includes SIFS and the ACK. That adds (16 + 44)/792 = 7.6% for the slow station and (16 + 28)/216 = 20.4% for a fast one, so the fast stations look slightly larger in $a_i$ (0.152 vs. 0.136). DIFS and backoff are in neither measure.

![Screenshot 5: Qtenv internal view of ap.wlan[0].mac.dcf.channelAccess.pendingQueue during DownlinkAirtime — separate per-station queues](figures/s5_pending_queue.png)

**Q4-6.** How `schedulePacket()` works (file `ca2/phase2/AirtimeDrrScheduler.cc`):
- If no queue holds a frame, it returns −1.
- Otherwise it moves the `current` pointer round robin: an empty queue ⇒ its credit is reset to zero (no saving of credit) and its turn is skipped; a non-empty queue with credit ≤ 0 ⇒ it receives one quantum (500 µs) of credit and its turn is skipped; a non-empty queue with credit > 0 ⇒ the airtime of its head frame is subtracted from its credit and this queue is chosen. The pointer does not advance, so a queue is served back to back until its credit runs out.
- Requirements: (a) the loop only ends by returning a non-empty queue, and since every visit to a non-empty queue without credit adds a positive quantum, it always ends; (b) every backlogged queue gets one quantum per round and spends it according to the real airtime ⇒ equal airtime in the long run; (c) an empty queue's credit is reset to zero; (d) credit is added in quantum steps, once per visit.

Trace of the first 10 decisions for two backlogged stations (slow: 792 µs, fast: 216 µs, quantum = 500 µs, starting with zero credit and `current` = slow) — output of the `drr_trace` function in the notebook:

| Decision | Slow credit before | Fast credit before | Credit added in this decision | Served | Slow credit after | Fast credit after |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | slow +500, fast +500 | slow | −292 | 500 |
| 2 | −292 | 500 | slow +500 | fast | 208 | 284 |
| 3 | 208 | 284 | – | fast | 208 | 68 |
| 4 | 208 | 68 | – | fast | 208 | −148 |
| 5 | 208 | −148 | fast +500 | slow | −584 | 352 |
| 6 | −584 | 352 | slow +500 | fast | −84 | 136 |
| 7 | −84 | 136 | – | fast | −84 | −80 |
| 8 | −84 | −80 | fast +500, slow +500 | fast | 416 | 204 |
| 9 | 416 | 204 | – | fast | 416 | −12 |
| 10 | 416 | −12 | fast +500 | slow | −376 | 488 |

In these 10 decisions the slow station got 3 frames (2376 µs) and the fast station 7 frames (1512 µs); the slow station's negative credit (debt) is paid back in later rounds, and in the long run the frame ratio becomes 792/216 = 3.67.

### 2-3 Analysis and limits

**Q4-7.** Little's law $W = Q/\lambda$ with an always-full queue (saturated load):

| Case | Station | Q | λ (frames/s) | Little prediction | Measured (mean `endToEndDelay`) |
|---|---|---|---|---|---|
| FIFO | host[0] | 100 (shared) | 2084 (total) | 48.0 ms | 49.2 ms |
| FIFO | host[1] | 100 (shared) | 2084 (total) | 48.0 ms | 48.7 ms |
| Airtime | host[0] | 50 | 160 | 312.9 ms | 314.0 ms |
| Airtime | host[1] | 50 | 586 | 85.3 ms | 85.9 ms |

The slightly higher measured values are the service time of the frame itself in the MAC, which is not in Q.
Why does the slow station's delay grow so much (6.5 times)? With FIFO everyone is in one queue and the delay depends on the **total** throughput. With separate queues, each station's delay depends on **its own** throughput; the fair scheduler cuts the slow station's throughput to 1.02 Mbps (160 frames/s), but its queue still holds 50 frames and is full, so each frame waits behind 50 frames that take 6.3 ms each.

**Q4-8.** New configs (bottom of the Phase 2 `omnetpp.ini`):
```ini
[Config LowLoadFifo]
extends = DownlinkFifo
*.server.app[0].sendInterval = exponential(25ms)

[Config LowLoadAirtime]
extends = DownlinkAirtime
*.server.app[0].sendInterval = exponential(25ms)
```
Slow load: 40 frames/s = 0.256 Mbps.

| | LowLoadFifo | LowLoadAirtime |
|---|---|---|
| host[0] throughput | 0.011 Mbps (about 4% of the load) | 0.265 ± 0.021 Mbps (all of the load) |
| Throughput of each fast station | 4.40 to 4.44 | 4.248 |
| host[0] delay | 37.4 ms | 7.05 ms |
| host[1] delay | 36.8 ms | 75.9 ms |

- With FIFO the light station is practically **starved**: the shared drop-tail queue with four saturated flows is always full; each place freed by a departing frame is almost always (probability 80000/80040) taken by a fast frame. The few frames that get in wait behind 100 frames (37 ms).
- With Airtime the slow station gets all of its load, its queue has no drops, and its delay is 5 times lower. The fast stations get 4.25, roughly the value without the slow station (4.43) minus the 3.8% of time the slow station actually uses.
- Why airtime fairness does not limit a light station: DRR sets a **ceiling** on the share, not a fixed share. An empty queue's turn is skipped and it saves no credit, so unused time is split among the backlogged queues (the scheduler is work-conserving). The slow station's demand (3.8% airtime) is far below its fair share (20%), so it is always met.

**Q4-9.** No. In the uplink each station decides on its own, with DCF and its own backoff, when and at what rate to send; the frames come from the stations' own queues and the AP's queue is empty in the upstream direction. The AP only decides when it is the sender itself, i.e. in the downlink. To fix the uplink, the access behaviour of the stations themselves must change (e.g. rate-dependent CW or TXOP with EDCA, or centralized scheduling such as OFDMA in 802.11ax, where the AP grants the stations permission to send).

## Phase 3 — Roaming between access points

### Phase 3 prediction table

> The prediction and reasoning columns, and the state diagram of 3-3, were written and committed before the first Phase 3 simulation run and are not changed afterwards.
> Numbers from `ca2/phase3/model.py` (D = 65 m, α = 3.0, σ = 5 dB, v = 2 m/s, BI = 200 ms, nCh = 8).
> Mean received power (INET `LogNormalShadowing`, Pt = 20 mW = 13.01 dBm, PL(1 m) = 46.48 dB on channel 1): $\bar P(d) = -33.47 - 30\log_{10} d$ dBm, so the mean reaches the −85 dBm sensitivity at **d = 52.2 m**. Noise floor −110 dBm (INET default), so SNIR at sensitivity is 25 dB, far above the 4 dB threshold: reception is decided by the sensitivity.
> INET agent defaults (`Ieee80211AgentSta.ned`): probeDelay = 100 ms, minChannelTime = 150 ms, maxChannelTime = 300 ms; beacon timeout = 3.5 BI = 700 ms (`Ieee80211MgmtSta.cc`).

| # | Prediction | Reasoning | Simulation result | Reason for difference |
|---|---|---|---|---|
| P3-1 | Active-scan duration: $T_{scan} = n_{ch}(\text{probeDelay} + \text{minChannelTime}) + n_{act}(\text{maxChannelTime} - \text{minChannelTime})$ ⇒ with 8 channels **2.15 s** (only channel 3 active) to **2.30 s** (channels 1 and 3 active). Channel 3 is always active; channel 1 is active in most scans; channels 0, 2, 4–7 are never active. | From `scanNextChannel()` / `handleTimer()`: on each channel the station waits probeDelay, sends a probe, listens minChannelTime; if the radio's reception state was ever busy on that channel it stays until maxChannelTime. Only ap1 (ch 1) and ap2 (ch 3) transmit; with `ignorePartialInterference = true`, neighbouring channels are not sensed. At the scan start (x ≈ 48 m) ap2 is about −70 dBm (always heard), while ap1 is about −84 dBm (heard with probability ~0.6 per frame, and 1–2 beacons plus a probe response fall in the window). |  Scan = **2.270 ± 0.083 s** (5 Walk runs): 2.30 s in 4 runs, 2.15 s in 1. Dwell per channel is exactly 250 ms (idle) or 400 ms (busy). Channel 3 busy in 5/5 scans, channel 1 in 4/5, channels 0, 2, 4–7 never. | None in the formula: INET's scan timers are deterministic, so each scan equals the formula for its own number of busy channels. The only random part is whether ap1 (≈ −84 dBm mean at the scan position) is heard on channel 1 during its 250 ms window: in run 3 nothing was heard (as predicted, 'most scans', not all). |
| P3-2 | **Walk** outage (last voice frame via ap1 → first via ap2): about **2.2–2.3 s** mean, i.e. ≈ the scan duration plus a few ms of authentication/association, **not** 3.5 BI + scan ≈ 3.0 s. | During the 700 ms beacon timeout the station is still associated with ap1 and keeps sending; its data frames are retransmitted by the MAC up to 7 times, so even with ~50% per-frame loss they still get through, whereas beacons (one try, no retries) are lost. Delivery via ap1 therefore stops only when the station leaves channel 1 to scan. Auth (4 frames) + assoc (2 frames) at 6 Mbps take only milliseconds. |  Outage = **2.299 ± 0.084 s** (2.18–2.34 s); outage − scan = 29 ms on average. Last voice frame via ap1 is 11–20 ms before the scan starts. Not 3.0 s. | Inside the predicted range. The 29 ms excess (1.3 % of the outage) is not in the formula: 16.7 ms from the last delivered ap1 frame to the scan start plus 12.2 ms from scan end to the first ap2 frame. Both are bounded by the 20 ms voice period (frames generated while the station is disconnected are dropped, so the first ap2 frame waits for the next generated frame); auth + assoc take only 1.2 ms. |
| P3-3 | **ScanNeighbor** (`channelsToScan = "1 3"`): outage about **0.65–0.8 s** (mean ≈ 0.75 s), about **3 times shorter** than Walk. | Same formula with $n_{ch} = 2$: 2·250 + $n_{act}$·150 ms. The time saved is the 6 empty channels × 250 ms = 1.5 s. |  Outage = **0.828 ± 0.014 s**, scan exactly 0.80 s in all 5 runs (both channels busy every time); Walk/ScanNeighbor = **2.78**. | At the top of the predicted range (+28 ms, the same voice-period gaps as in Walk). Channel 1 was busy in all 5 scans while the prediction allowed it to be idle sometimes (mean 0.75 s), so the scan part is the 2 × 400 ms case. The ratio is 2.78 instead of ≈ 3 because the fixed ≈ 28 ms overhead does not shrink with the scan. |
| P3-4 | **Survey** power vs. distance: near the AP the points scatter symmetrically around $\bar P(d)$ with ±σ = 5 dB; far from the AP (power near −85 dBm) only points above −85 dBm exist, so the cloud is cut from below and lies **above** the mean curve (beyond ~52 m most beacons are missing). | Shadowing is a fresh N(0, 5²) draw per frame; beacons below the sensitivity are not received, so they are missing from the trace (survivor bias). |  Residual P − P̄(d): d ≤ 30 m mean −0.8…+0.3 dB, std 4.4–5.6 dB (≈ σ); 40–55 m mean +3.1…+4.0 dB, beyond 55 m +5.6 dB, std down to 2.8 dB. Received share of beacons drops from ≈ 1.0 (d < 30 m) to 0.37 (d > 50 m). No point below −85 dBm. | As predicted. The truncation also reduces the spread far away (only the upper tail of the N(0, 5²) draw survives), which the prediction did not state explicitly. |
| P3-5 | Equal mean powers at **x = 32.6 m** (t = 16.3 s), where both are −78.9 dBm. The INET agent starts scanning at about **x = 48.5 m** on average (5–95%: 38–58 m) ⇒ sticky delay ≈ **16 m ≈ 8 s**. | Midpoint by symmetry (the 2 m offset is the same for both APs). The INET agent only reacts to beacon loss: it scans when 3 consecutive ap1 beacons are lost (timeout 3.5 BI after the last received beacon: beacons at +1, +2, +3 BI are missed, the timer fires at +3.5 BI before the 4th). Monte Carlo of per-beacon loss $q(d) = \Phi((-85 - \bar P(d))/\sigma)$ along the walk, 2000 runs. |  Equal mean power at **32.6 m**. INET scan start x = 52.4, 49.0, 51.9, 47.0, 54.2 m ⇒ **50.9 ± 3.5 m**; sticky delay **18.3 m = 9.2 s**. | 2.4 m (≈ 5 %) later than the Monte Carlo mean 48.5 m, but 48.5 m lies inside the simulation CI and all 5 runs lie inside the model's 5–95 % band (37.7–58.2 m); with 5 runs the difference is sampling noise. The model ignores that the station also receives ap1's ACKs/probe responses (they do not reset the beacon timer, so this does not matter) and assumes independent per-beacon losses, which holds since INET draws shadowing per frame. |
| P3-6 | State machine, **N = 1, H = 0** (no smoothing; T = −75 dBm): about **30 handovers** in one pass (15–47), i.e. heavy ping-pong. | With N = 1 each decision compares two single beacons whose difference has σ√2 ≈ 7 dB of noise; in the region where $|\bar P_1 - \bar P_2| < 7$ dB (roughly x = 25–40 m, about 35 beacon pairs) the sign of the difference flips almost every few beacons. Monte Carlo of the same state machine on synthetic traces generated with the group's channel model (300 passes). |  Survey data, N = 1, H = 0: **29, 27, 29** handovers (mean 28.3); they happen between x = 20.8 and 48.6 m (median 32.6 m). | Within the predicted 15–47 and close to the 30 mean: the model runs the same state machine on synthetic traces of the same channel model, so only run-to-run randomness differs. |
| P3-7 | **H = 6 dB, no noise** (ignoring the 2 m offset): handover where $\bar P_2 - \bar P_1 = H$: $10\alpha\log_{10}\frac{x}{D-x} = H$ ⇒ $x = D\,\dfrac{10^{H/10\alpha}}{1 + 10^{H/10\alpha}}$ = **39.9 m** (7.4 m past the middle). | Log-distance model: the difference of two mean powers depends only on the ratio of distances. With α = 3 and H = 6 dB the ratio is $10^{0.2} = 1.585$. |  Analytic (no noise): 39.9 m. On Survey data with N = 10, H = 6 dB the handover was at 37.8, 39.2, 43.7 m (mean 40.2 m). | The noisy result agrees within ≈ 0.3 m on average, but 2 of 3 runs switched at 37.8/39.2 m because 3.5 BI of lost ap1 beacons disconnected the station before the H rule fired, and the 10-beacon average lags by ≈ 1 s = 2 m. |
| P3-8 | On the Survey data: with N = 1 no H in {0..10} gives exactly one handover in all runs; with **N = 10 and H ≈ 2–6 dB** there will be one handover in most runs, located at about **37–43 m**, i.e. 5–10 m **earlier** than INET's scan start (48.5 m). Large H and N delay the handover (H = 10, N = 10: ≈ 47 m) and react slowly to fast changes. | Averaging N beacons divides the noise std by √N (5 → 1.6 dB), so a small hysteresis is enough; Monte Carlo: P(exactly 1 handover) ≈ 0.83 for N = 10, H = 2–6, but < 0.4 for N = 1 at any H. |  N = 1: no H gives one handover in all runs (H = 10: 1, 3, 1). **N = 10, H = 2…10: exactly 1 handover in all 3 runs**, at 36.8 (H = 2) to 40.8 m (H = 10), i.e. 10–14 m earlier than INET (50.9 m). N = 10, H = 0: 5, 1, 7. | Better than predicted (P ≈ 0.83 per run ⇒ ≈ 0.57 for 3 runs): only 3 runs. H = 10, N = 10 ended at 40.8 m, not 47 m, because in 2 runs the station was disconnected by beacon loss at 37.8/39.2 m before the rule fired: the model assumed the rule acts first, which fails when H is large (ap1 at ≈ −81 dBm already loses ≈ 20 % of beacons). |

### 3-1 Handover stages

Code: `ca2/phase3/phase3.ipynb`, section 3-1. Runs: `Walk` (5), `ScanNeighbor` (5), `[Config ScanNeighbor]` at the end of `ca2/phase3/omnetpp.ini`.

**Q5-1 — timeline of one handover (Walk, run 0).** Codes of `sentRequest`/`acceptConfirm`: 1 = scan, 2 = authenticate, 4 = associate.

| t (s) | x (m) | event (vector) | Fig. 7 transition |
|---|---|---|---|
| 26.2002 | 52.4 | last voice frame delivered by ap1 (`ap1.sink` packets) | Associated (ap1) |
| 26.2187 | 52.4 | scan request, code 1 (`sentRequest`); beacon timer fired 3.5 BI after the last ap1 beacon (≈ 25.52 s) | Associated → Scanning |
| 26.2187 | 52.4 | dwell on channel 0 starts, 250 ms (`radioChannel`) | Scanning |
| 26.4687 | 52.9 | channel 1, 400 ms (ap1 heard) | Scanning |
| 26.8687 | 53.7 | channel 2, 250 ms | Scanning |
| 27.1187 | 54.2 | channel 3, 400 ms (ap2 heard) | Scanning |
| 27.5187 – 28.2687 | 55.0–56.5 | channels 4, 5, 6, 7, 250 ms each | Scanning |
| 28.5187 | 57.0 | scan confirm, code 1 (`acceptConfirm`); radio tuned to channel 3; auth request, code 2 | Scanning → Authenticating |
| 28.5195 | 57.0 | auth confirm, code 2; assoc request, code 4 | Authenticating → Associating |
| 28.5199 | 57.0 | assoc confirm, code 4 | Associating → Associated (ap2) |
| 28.5202 | 57.0 | first voice frame delivered by ap2 (`ap2.sink`) | Associated (ap2) |

(The same table for any run is printed by `timeline(walk, rep)`.)

**Q5-2 — scan duration and outage.** On each scanned channel the agent waits probeDelay, sends a probe request and listens minChannelTime; if the radio's reception state was busy at any moment on that channel it stays until maxChannelTime. So

$$T_{scan} = n_{ch}\,(\text{probeDelay} + \text{minChannelTime}) + n_{act}\,(\text{maxChannelTime} - \text{minChannelTime})$$

With probeDelay = 100 ms, minChannelTime = 150 ms, maxChannelTime = 300 ms and $n_{ch} = 8$: 2.00 s + 0.15 s per busy channel. Only channels 1 (ap1) and 3 (ap2) can be busy (`ignorePartialInterference = true`, nothing else transmits), so 2.15–2.30 s. Measured dwell times are exactly 250 ms or 400 ms (= probeDelay + maxChannelTime: the 300 ms is counted from the probe, after the probe delay).

| run | scan start x (m) | busy channels | scan (s) | formula (s) | outage (s) |
|---|---|---|---|---|---|
| 0 | 52.4 | 1, 3 | 2.30 | 2.30 | 2.320 |
| 1 | 49.0 | 1, 3 | 2.30 | 2.30 | 2.340 |
| 2 | 51.9 | 1, 3 | 2.30 | 2.30 | 2.314 |
| 3 | 47.0 | 3 | 2.15 | 2.15 | 2.180 |
| 4 | 54.2 | 1, 3 | 2.30 | 2.30 | 2.340 |
| **mean ± 95 % CI** | | | 2.270 ± 0.083 | 2.270 | **2.299 ± 0.084** |

![outage model vs simulation](../ca2/phase3/phase3_outage.png)

*Model vs simulation:* the formula gives the scan duration exactly in every run; the outage is the scan plus 29 ms on average (1.3 %). Assumptions of "outage = scan duration" and their share of that error:
- *Delivery to ap1 continues until the scan starts* — almost true: the last ap1 frame is 11–20 ms (mean 16.7 ms, ≈ 58 % of the excess) before the scan, because frames are only generated every 20 ms and the last one or two before the scan were lost.
- *The first ap2 frame comes right after association* — false by up to one voice period: frames generated while the station was disconnected are dropped, so the first ap2 frame is the next one generated after association (mean 12.2 ms, ≈ 42 %; auth + assoc themselves take 1.2 ms).

**Why outage ≈ scan, not 3.5 BI + scan (3.0 s):** during the 700 ms between the last received beacon and the timeout the station is still associated with ap1 and keeps sending. Beacons are sent once, without retries, so at ≈ −84 dBm half of them are lost; data frames are unicast and retransmitted up to 7 times, so they still get through (the timeline shows delivery via ap1 until 18 ms before the scan). The outage therefore starts only when the station leaves channel 1 to scan.

**Q5-3 — ScanNeighbor** (`channelsToScan = "1 3"`): scan = 2 × 400 ms = **0.80 s** in all 5 runs (both channels busy every time), outage **0.828 ± 0.014 s** (prediction 0.65–0.8 s), 2.78 times shorter than Walk. The saving, 1.47 s, is exactly the 6 empty channels × 250 ms (−1.5 s) minus the run-3 difference in busy channels. The fixed ≈ 28 ms voice-period overhead is the same as in Walk, which is why the ratio is below 3. In run 4 the station scanned once earlier (t = 17.48 s, x = 35 m) and joined **ap1 again** (strongest last frame was still ap1's), a second outage of 0.8 s; the handover to ap2 came at 20.08 s. Scan starts in ScanNeighbor differ from Walk (40–51 m) only because the random-number streams are consumed differently after the first scan.

### 3-2 Sticky client

Code: notebook section 3-2. Survey runs: 3; only beacons received while walking (t ≤ D/v = 32.5 s).

**Q5-4 — received power vs distance.** $P\,[\text{dBm}] = 10\log_{10}(\text{minSnir}) + N$ with $N = -110$ dBm: the parameter `radioMedium.backgroundNoise.power` (INET `Ieee80211ScalarRadioMedium` default, recorded as `-110dBm` in `results/Survey-#0.sca`); with only one transmitter on each channel the SNIR's denominator is just this noise. Check: with this N the beacons within 10 m of the AP scatter around the mean curve with mean −0.8 dB (table below), so N is consistent with the channel model.

![survey power vs distance](../ca2/phase3/phase3_survey_power.png)

| distance (m) | beacons received | mean P − P̄(d) (dB) | std (dB) | share of beacons received |
|---|---|---|---|---|
| 0–10 | 147 | −0.78 | 5.56 | 0.98 |
| 10–20 | 152 | +0.24 | 4.45 | 1.01 |
| 20–30 | 147 | +0.27 | 4.39 | 0.98 |
| 30–40 | 124 | +1.09 | 4.09 | 0.83 |
| 40–45 | 48 | +3.11 | 4.06 | 0.64 |
| 45–50 | 46 | +3.66 | 3.52 | 0.61 |
| 50–55 | 28 | +3.96 | 3.30 | 0.37 |
| 55–65 | 57 | +5.59 | 2.78 | 0.38 |

Near the AP the points scatter symmetrically around $\bar P(d) = -33.47 - 30\log_{10} d$ with the full σ ≈ 5 dB. Far away (mean near −85 dBm) only beacons whose shadowing draw was positive are received: the cloud is cut at −85 dBm, lies 3–6 dB **above** the mean curve and is narrower (survivor bias). The mean curve reaches −85 dBm at 52 m, where only ≈ 40 % of beacons arrive.

**Q5-5 — where the station should and does roam.**
- (a) Mean powers are equal at **x = 32.6 m** (t = 16.3 s), both −78.9 dBm (midpoint by symmetry; the 2 m offset is the same for both APs).
- (b) INET started scanning at x = 52.4, 49.0, 51.9, 47.0, 54.2 m: **50.9 ± 3.5 m**. Sticky delay = 18.3 m = **9.2 s** spent on the weaker AP. Model (Monte Carlo of 3 lost beacons): mean 48.5 m, 5–95 % 37.7–58.2 m.

![scan start model vs simulation](../ca2/phase3/phase3_scan_start.png)

- (c) The INET agent never compares APs while associated; it only reacts to beacon loss. Each received beacon restarts a 3.5 BI = 700 ms timer. If the last beacon came at $t_0$, the beacons at $t_0$ + 1, 2, 3 BI must all be lost; the timer fires at $t_0$ + 3.5 BI, **before** the 4th beacon is due at $t_0$ + 4 BI. So 3 consecutive losses are enough (the ".5" is only a margin so the timer does not race with a beacon that is exactly on time). At the scan positions ap1's mean power is −83.7 … −85.5 dBm, i.e. per-beacon loss 0.39–0.54 and $q^3$ ≈ 6–16 % per beacon; closer to the equal point (−79 dBm, $q$ ≈ 0.12, $q^3$ ≈ 0.2 %) three losses in a row are very unlikely. The station stays as long as the old AP is merely *usable*, not as long as it is *best*.

*Model vs simulation:* the Monte Carlo assumes (1) reception is decided only by $P \ge -85$ dBm (true: SNIR at sensitivity is 25 dB ≫ 4 dB), (2) independent shadowing per beacon (true in INET), (3) the timer is reset only by beacons (true). With all assumptions holding, the 2.4 m difference of the means is sampling noise of 5 runs (simulation CI 47.4–54.4 m contains 48.5 m).

### 3-3 Roaming algorithm design

State diagram (drawn before the first Phase 3 run; `ca2/phase3/state_diagram.py`):

![state diagram](../ca2/phase3/state_diagram.png)

- Per-AP estimate = simple moving average (in dBm) of the last N received beacons of that AP.
- Handover starts only if the current AP's estimate is below the threshold T, and happens only if the other AP's estimate is at least H dB above the current one.
- No beacon from the current AP for 3.5 BI ⇒ DISCONNECTED (as in INET); from there the station associates with the AP whose estimate is larger when the next beacon arrives.
- The two Survey traces are merged by time and fed one beacon at a time (the meter's two radios are an idealization: a real single-radio station would have to leave its channel to hear the other AP).

**Q5-6 — predictions before the first run of the state machine** (rows P3-6 and P3-7, committed in `c3a2844` together with the diagram above, before any Phase 3 run):
- (a) N = 1, H = 0: about **30 handovers** in one pass (heavy ping-pong), because without smoothing each decision compares two single beacons whose difference has σ√2 ≈ 7 dB of noise.
- (b) H = 6 dB, no noise, ignoring the 2 m offset: with $d_1 = x$ and $d_2 = D - x$ the mean powers differ by $\bar P_2 - \bar P_1 = 10\alpha\log_{10}\dfrac{x}{D-x}$ (the $P_t - PL(d_0)$ terms cancel; the two channels' $PL(d_0)$ differ by only $20\log_{10}(5070/5030) = 0.07$ dB). The handover happens when this difference reaches H:
$$10\alpha\log_{10}\frac{x}{D-x} = H \;\Rightarrow\; x_H = D\,\frac{10^{H/(10\alpha)}}{1 + 10^{H/(10\alpha)}}$$
With D = 65 m, α = 3, H = 6 dB: $10^{0.2} = 1.585$ ⇒ **x = 39.9 m**, 7.4 m past the middle (for H = 0 it is D/2 = 32.5 m). Results: last column of the prediction table and Q5-7 below.

**Implementation:** `roam(trace, T, H, N)` in `ca2/phase3/model.py` (written with the predictions); the notebook merges the two Survey radios' beacons by time (meter `wlan[0]` = channel 1 = ap1, `wlan[1]` = channel 3 = ap2) and feeds them one at a time. *Fix after the runs:* the version used for the predictions counted a re-association with the **same** AP after a beacon-loss disconnection as a handover; it now only counts a change of AP and labels each handover "rule" (T/H test) or "loss" (disconnection). On the Survey data this did not change any count.

**Choice of T = −75 dBm.** It is 10 dB = 2σ above the sensitivity, so while the current AP's mean is above T it loses only ≈ 2 % of beacons and nothing needs to be done. The mean of ap1 crosses T at x = 24.2 m, **before** the equal-power point 32.6 m, so T never blocks a handover at the ideal place; a lower T (e.g. −82 dBm) would push every handover past ≈ 40 m and back toward sticky behaviour, a higher T would allow comparisons near ap1 where nothing is to gain.

**Q5-7 — results on the 3 Survey runs** (T = −75 dBm):

| N | H (dB) | handovers per run | mean | last handover x (m) per run | mean x (m) |
|---|---|---|---|---|---|
| 1 | 0 | 29, 27, 29 | 28.3 | 46.2, 47.6, 48.6 | 47.5 |
| 1 | 2 | 21, 15, 19 | 18.3 | 46.2, 42.4, 48.6 | 45.7 |
| 1 | 4 | 17, 7, 13 | 12.3 | 46.2, 40.4, 41.7 | 42.8 |
| 1 | 6 | 9, 3, 5 | 5.7 | 44.2, 32.0, 38.9 | 38.4 |
| 1 | 8 | 7, 3, 1 | 3.7 | 44.2, 32.2, 33.3 | 36.6 |
| 1 | 10 | 1, 3, 1 | 1.7 | 36.2, 32.2, 33.3 | 33.9 |
| 10 | 0 | 5, 1, 7 | 4.3 | 39.0, 32.8, 35.8 | 35.9 |
| 10 | 2 | **1, 1, 1** | 1.0 | 36.2, 36.6, 37.7 | **36.8** |
| 10 | 4 | 1, 1, 1 | 1.0 | 37.8*, 39.2*, 39.7 | 38.9 |
| 10 | 6 | 1, 1, 1 | 1.0 | 37.8*, 39.2*, 43.7 | 40.2 |
| 10 | 8 | 1, 1, 1 | 1.0 | 37.8*, 39.2*, 44.5 | 40.5 |
| 10 | 10 | 1, 1, 1 | 1.0 | 37.8*, 39.2*, 45.3 | 40.8 |

\* handover caused by beacon loss (3.5 BI without an ap1 beacon), not by the T/H rule.

![handovers vs H](../ca2/phase3/phase3_handovers.png)

*Model vs simulation:* the dashed lines run the same state machine on synthetic traces from the group's channel model (200 passes per point). For N = 1 the model is a little higher at large H; for N = 10 it predicts ≈ 1.3 handovers instead of exactly 1. Assumptions behind the difference: (1) the synthetic traces have the mean channel exactly as in the model, but 3 real runs are a small sample (largest share: the N = 10 model's extra 0.3 handovers is a ≈ 25 % chance per run, so three runs with exactly one are not surprising, $0.8^3 ≈ 0.5$); (2) both models assume the meter hears both channels all the time — the same idealization on both sides, so it does not cause a difference here, but it does against a real single-radio station.

**Ping-pong.** With N = 1, H = 0 there are 85 handovers in 3 runs, between x = 20.8 and 48.6 m (median 32.6 m = the equal-power point). There the two mean powers differ by less than the noise of one beacon difference (σ√2 ≈ 7 dB), so each new beacon can flip the sign of the comparison. Hysteresis removes flips only when H is comparable to that noise (H = 10 still gives 3 in run 1); averaging N = 10 beacons reduces the noise to ≈ 2.2 dB on the difference, so already H = 2 dB is enough.

**Proposal: N = 10, H = 2 dB** — exactly one handover in all 3 runs, always by the rule (not by beacon loss), at **36.2–37.7 m (mean 36.8 m)**: 4 m after the equal-power point and **14 m earlier than INET (50.9 m)**, i.e. ≈ 7 s less time on the weak AP and no 2.3 s outage caused by an emergency scan (the handover can be prepared while still associated).

**Downside of large H and N.** Large N makes the estimate lag (10 beacons = 2 s = 4 m of walking, the mean of a window 0–4 m behind the walker) and react slowly to a sudden change (turning a corner, a door closing). Large H delays the handover further (no-noise point: H = 10 → 44.4 m) and keeps the station longer on a weaker AP. In our data the combination H ≥ 4, N = 10 already shows the worst case: in 2 of 3 runs the rule never fired before ap1's beacons were lost for 3.5 BI, so the station fell back to the INET-style disconnection — with its outage — at 37.8/39.2 m.

