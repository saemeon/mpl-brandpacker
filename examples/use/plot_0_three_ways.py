"""
Three ways to use a brand
=========================

A pyplot of its own for new code, one call for code that is there already, and one for a
single figure.
"""

# %%
# A pyplot with the brand
# -----------------------
# ``plt.title`` is the title of the figure, and ``plt.subtitle``, ``plt.footnote`` and
# ``plt.source`` are new.

import matplotlib.pyplot
from acme import brand

plt = brand.pyplot()

fig, ax = plt.subplots()
ax.bar(["2023", "2024", "2025", "2026"], [80, 97, 104, 112])
plt.title("More people take the train")
plt.subtitle("Passengers in million")
_ = plt.source("Made-up data")

# %%
# All figures of matplotlib
# -------------------------
# After ``brand.activate()``, code that knows nothing of the brand has it. There,
# ``fig.suptitle`` is the title of the figure.

brand.activate()

fig, ax = matplotlib.pyplot.subplots()
ax.bar(["2023", "2024", "2025", "2026"], [80, 97, 104, 112])
fig.suptitle("Plain matplotlib code")

brand.deactivate()

# %%
# One figure
# ----------
# ``brand.apply`` changes a figure that exists. The data keep their colours.

fig, ax = matplotlib.pyplot.subplots(layout="constrained")
ax.bar(["2023", "2024", "2025", "2026"], [80, 97, 104, 112])

brand.apply(fig)
fig.set_title("A figure of somebody else")
fig.set_source("Made-up data")
