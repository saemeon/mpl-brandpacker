"""
Plain
=====

A brand of few values: colours, a font size for each text, and a figure size. All else is
the default look.
"""

# %%
import pandas as pd

import mpl_brandpacker as mbp

brand = mbp.Brand(
    colors={
        "primary": "#1f4e79",
        "accent": "#d97706",
        "text": "#1f2933",
        "muted": "#616e7c",
        "grid": "#e4e7eb",
    },
    cycle=["primary", "accent"],
    font_sizes={"title": 13, "subtitle": 10, "body": 9, "note": 8},
    figure_sizes_mm={"full": (160, 90)},
    align_axes=True,
    rc={"figure.constrained_layout.use": True},
)

# %%
# A chart
# -------

plt = brand.pyplot()
years = range(2020, 2027)

fig, ax = plt.subplots()
ax.plot(years, [100, 104, 103, 109, 114, 118, 121], label="Exports")
ax.plot(years, [100, 101, 106, 107, 109, 113, 114], label="Imports")
ax.legend()
plt.title("Exports grew faster than imports")
plt.subtitle("Index, 2020 = 100")
_ = plt.source("Made-up data")

# %%
# A table
# -------

sales = pd.DataFrame(
    {"2024": [12.5, 9.1, 21.6], "2025": [14.0, 8.7, 22.7], "2026": [14.8, 9.3, 24.1]},
    index=pd.Index(["North", "South", "Total"], name="Region"),
)
plt.figure(figsize=(6.3, 2.2))
table = plt.table(sales)
table.rows[["Total"]].bold()
plt.title("Sales by region")
plt.subtitle("In CHF million")
_ = plt.source("Made-up data")
