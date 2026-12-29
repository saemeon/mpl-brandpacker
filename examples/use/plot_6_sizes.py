"""
Sizes for paper and slides
==========================

``figure_sizes_mm`` names the sizes of the figures, and ``scaled`` makes all else larger.
"""

# %%
# A named size
# ------------
# The first size of the brand is the default. ``brand.figsize`` gives the others.

from acme import brand

years = range(2020, 2027)
exports = [100, 104, 103, 109, 114, 118, 121]

plt = brand.pyplot()
fig, ax = plt.subplots(figsize=brand.figsize("half"))
ax.plot(years, exports)
plt.title("Exports")
_ = plt.subtitle("Index, 2020 = 100")

# %%
# For slides
# ----------
# Fonts, lines and distances are 1.5 times as large, and the figure has the same size.

plt = brand.scaled(1.5).pyplot()
fig, ax = plt.subplots()
ax.plot(years, exports)
plt.title("Exports")
_ = plt.subtitle("Index, 2020 = 100")
