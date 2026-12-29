"""
Night
=====

A dark brand, for screens. Light texts and colours go into ``colors``, and the dark
ground into ``rc``.
"""

# %%
import numpy as np

import mpl_brandpacker as mbp

GROUND = "#10161f"

brand = mbp.Brand(
    colors={
        "mint": "#5eead4",
        "rose": "#fb7185",
        "sun": "#fcd34d",
        "text": "#e5e9f0",
        "muted": "#93a1b5",
        "grid": "#263041",
    },
    cycle=["mint", "rose", "sun"],
    font_sizes={"title": 14, "subtitle": 10, "body": 9, "note": 8},
    figure_sizes_mm={"screen": (170, 96)},
    legend={"labelcolor": "linecolor"},
    align_axes=True,
    rc={
        "figure.facecolor": GROUND,
        "axes.facecolor": GROUND,
        "savefig.facecolor": GROUND,
        "axes.spines.bottom": False,
        "xtick.bottom": False,
        "lines.linewidth": 2,
        "figure.constrained_layout.use": True,
    },
)

# %%
# Lines, with their names at the ends
# -----------------------------------

plt = brand.pyplot()
hours = np.arange(25)

fig, ax = plt.subplots()
ax.plot(hours, 40 + 25 * np.sin((hours - 9) / 24 * 2 * np.pi), label="Requests")
ax.plot(hours, 24 + 10 * np.sin((hours - 12) / 24 * 2 * np.pi), label="Logins")
ax.plot(hours, 8 + 3 * np.cos(hours / 3), label="Errors")
ax.set_xticks(range(0, 25, 6), ["00:00", "06:00", "12:00", "18:00", "24:00"])
ax.margins(x=0)
ax.line_label()
plt.title("Most requests come in the afternoon")
plt.subtitle("Per second, last 24 hours")
_ = plt.source("Made-up data")

# %%
# Bars, with a legend
# -------------------
# ``labelcolor`` of ``legend`` gives the names the colours of their series.

fig, ax = plt.subplots()
days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
ax.bar(days, [31, 34, 36, 33, 29], label="Requests")
ax.bar(days, [12, 13, 15, 13, 10], label="Logins", width=0.5)
ax.set_ylim(0, 44)
ax.legend(loc="upper right", ncols=2)
plt.title("Wednesday is the busiest day")
plt.subtitle("Million per day")
_ = plt.source("Made-up data")
