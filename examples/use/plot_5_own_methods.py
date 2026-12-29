"""
More than values
================

Subclass ``Axes`` or ``Figure`` for what a value cannot say. The methods are there on all
axes of the brand.
"""

# %%
import dataclasses

import acme

import mpl_brandpacker as mbp


class Axes(mbp.Axes):
    def shade(self, start, stop, label):
        """Shade a period, with its name at the top."""
        self.axvspan(start, stop, color=self.brand.colors["grid"], lw=0, zorder=0)
        self.annotate(
            label,
            (start, 1),
            xycoords=("data", "axes fraction"),
            xytext=(4, -4),
            textcoords="offset points",
            va="top",
            color=self.brand.colors["muted"],
        )


brand = dataclasses.replace(acme.brand, axes_class=Axes)
plt = brand.pyplot()

fig, ax = plt.subplots()
ax.plot(range(2018, 2027), [60, 61, 40, 52, 66, 80, 91, 104, 112])
ax.shade(2020, 2021, "Works")
plt.title("Building works cost the trains many passengers")
plt.subtitle("Passengers in million")
_ = plt.source("Made-up data")
