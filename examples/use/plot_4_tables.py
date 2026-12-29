"""
Tables
======

``plt.table`` draws a DataFrame in the design of the brand. It returns a table of
`mpltablekit <https://saemeon.github.io/mpltablekit/>`__, with all its methods.
"""

# %%
import pandas as pd
from acme import brand

plt = brand.pyplot()

trains = pd.DataFrame(
    {
        "2024": [97.0, 25.0, 12.0, 134.0],
        "2025": [104.0, 29.0, 15.0, 148.0],
        "2026": [112.0, 31.0, 18.0, 161.0],
    },
    index=pd.Index(["Day", "Night", "Abroad", "Total"], name="Train"),
)

plt.figure(figsize=(6.3, 2.5))
table = plt.table(trains)
table.rows[["Total"]].bold()
plt.title("Passengers by train")
plt.subtitle("In million")
_ = plt.source("Made-up data")

# %%
# A chart and a table
# -------------------
# ``ax.table`` puts a table into one axes of a figure.

fig, (left, right) = plt.subplots(
    1, 2, figsize=(7.5, 3), gridspec_kw={"width_ratios": [1, 1.2]}
)
trains.drop("Total").T.plot(ax=left, legend=False)
left.margins(x=0)
left.line_label()
right.table(trains)
plt.title("All trains have more passengers")
plt.subtitle("In million")
_ = plt.source("Made-up data")
