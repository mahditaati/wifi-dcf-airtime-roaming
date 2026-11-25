# CA2 — Wi-Fi performance in OMNeT++ / INET

Computer Networks, University of Tehran. Group 810103468, 810103561.
Tools: OMNeT++ 6.4.0 and INET 4.7.0 (release builds), nothing else.

## Layout

| path | content |
|---|---|
| `ca2/params.ini`, `ca2/params.json` | group parameters from `python3 ca2_params.py 810103468 810103561` |
| `ca2/phase1/` | DCF contention: `[Config Sweep]`, results, `model.py`, `phase1.ipynb` |
| `ca2/phase2/` | performance anomaly and `AirtimeDrrScheduler.cc/.h`, low-load configs, `phase2.ipynb` |
| `ca2/phase3/` | roaming: `[Config ScanNeighbor]`, results, `model.py` (incl. the roaming state machine), `phase3.ipynb` |
| `report/report.md` | report source; `report/report.pdf` is built from it |

Every number and plot in the report is produced by the phase notebooks from the files in `results/`.

## Reproduce

```sh
# phase 2 needs the C++ scheduler (in ca2/)
opp_makemake -f --deep --make-so -o ca2 -O out -DINET_IMPORT -I$INET_ROOT/src -L$INET_ROOT/src -lINET'$(D)'
make MODE=release -j4

# runs (from each phase directory, Cmdenv)
cd ca2/phase1 && opp_runall -j4 inet -u Cmdenv -n .. -c Sweep omnetpp.ini
cd ca2/phase2 && inet -n .. -l ../ca2 -u Cmdenv -c DownlinkAirtime --repeat=5 omnetpp.ini   # same for Uplink, DownlinkFifo, LowLoad*
cd ca2/phase3 && opp_runall -j8 inet -n .. -u Cmdenv -c Walk omnetpp.ini                     # same for ScanNeighbor, Survey

# analysis: run each phaseN/phaseN.ipynb top to bottom (Python with omnetpp.scave, numpy, pandas, scipy, matplotlib)

# report and submission archive
python3 report/build_pdf.py     # Markdown -> PDF via headless Chrome (needs mistune)
./make_submission.sh            # CA2_810103468_810103561.zip = report.pdf + tracked files of ca2/
```
