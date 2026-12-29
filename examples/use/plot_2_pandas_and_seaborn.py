"""
pandas and seaborn
==================

Both draw with matplotlib, so ``brand.activate()`` reaches them.
"""

# %%
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from acme import brand

brand.activate()

trains = pd.DataFrame(
    {"Day": [80, 97, 104, 112], "Night": [19, 25, 29, 31]},
    index=pd.Index([2023, 2024, 2025, 2026], name="Year"),
)

# %%
# pandas
# ------
# ``title`` of pandas is the title of the axes, and ``suptitle`` that of the figure.

ax = trains.plot.bar(rot=0)
_ = ax.figure.suptitle("Passengers in million")

# %%
# seaborn
# -------
# ``sns.set_theme()`` would replace the fonts and colours of the brand, so leave it out.

long = trains.melt(ignore_index=False, var_name="Train", value_name="Passengers")
fig, ax = plt.subplots()
sns.lineplot(long.reset_index(), x="Year", y="Passengers", hue="Train", ax=ax)
ax.set_xticks(trains.index)
fig.suptitle("Passengers in million")

brand.deactivate()
