"""Draws the Q5-6 roaming state diagram (state_diagram.png). Drawn before any phase-3 run."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(10, 5.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.2); ax.axis("off")
states = {"A1": (2.0, 3.6, "ASSOCIATED(ap1)\nupdate est[ap] = mean of\nlast N beacons (dBm)"),
          "A2": (8.0, 3.6, "ASSOCIATED(ap2)\nupdate est[ap] = mean of\nlast N beacons (dBm)"),
          "DIS": (5.0, 0.9, "DISCONNECTED")}
for k, (x, y, label) in states.items():
    ax.add_patch(FancyBboxPatch((x - 1.45, y - 0.55), 2.9, 1.1, boxstyle="round,pad=0.08",
                                fc="#e8f0fb" if k != "DIS" else "#fbeaea", ec="k"))
    ax.text(x, y, label, ha="center", va="center", fontsize=9)

def arrow(p, q, text, rad=0.0, tx=None, ty=None, **kw):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, connectionstyle=f"arc3,rad={rad}", lw=1.2))
    if text:
        ax.text(tx, ty, text, ha="center", va="center", fontsize=8.5, **kw)

arrow((3.5, 4.0), (6.5, 4.0), "", rad=-0.25)
ax.text(5.0, 4.85, "est[ap1] < T  and  est[ap2] >= est[ap1] + H\n/ handover to ap2", ha="center", fontsize=8.5)
arrow((6.5, 3.2), (3.5, 3.2), "", rad=-0.25)
ax.text(5.0, 2.45, "est[ap2] < T  and  est[ap1] >= est[ap2] + H\n/ handover to ap1", ha="center", fontsize=8.5)
arrow((1.6, 3.0), (3.6, 1.2), "no ap1 beacon\nfor 3.5 BI", rad=0.2, tx=1.75, ty=1.75)
arrow((8.4, 3.0), (6.4, 1.2), "no ap2 beacon\nfor 3.5 BI", rad=-0.2, tx=8.25, ty=1.75)
arrow((4.0, 1.45), (2.4, 3.0), "", rad=0.0)
arrow((6.0, 1.45), (7.6, 3.0), "", rad=0.0)
ax.text(5.0, 0.12, "DISCONNECTED: on the next received beacon, associate with the AP whose estimate is larger", ha="center", fontsize=8.5)
ax.text(0.15, 4.95, "start: ASSOCIATED(ap1)", fontsize=8.5)
fig.tight_layout(); fig.savefig("state_diagram.png", dpi=150)
print("ok")
