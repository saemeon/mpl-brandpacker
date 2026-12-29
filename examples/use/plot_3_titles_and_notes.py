"""
Titles and notes
================

Texts that break into lines, and words with a look of their own.
"""

# %%
# Long texts
# ----------
# ``wrap=True`` breaks one text into lines. ``Brand(wrap=True)`` does so for all.

from acme import brand

plt = brand.pyplot()
years = range(2018, 2027)
day = [60, 61, 40, 52, 66, 80, 91, 104, 112]
night = [22, 20, 8, 11, 19, 31, 42, 55, 71]

fig, ax = plt.subplots()
ax.plot(years, day)
ax.plot(years, night)
plt.title(
    "Night trains carry more than three times as many passengers as in 2018",
    wrap=True,
)
plt.subtitle("Passengers in million")
plt.footnote(
    "Journeys to other countries are not counted, and neither are those of children "
    "under six. The axes make room for each line of this note.",
    wrap=True,
)
_ = plt.source("Made-up data")

# %%
# Coloured and bold words
# -----------------------
# A text can be a list of parts. A part is a string, or a string with properties of
# matplotlib. Coloured words in the title can replace a legend.

fig, ax = plt.subplots()
ax.plot(years, day)
ax.plot(years, night)
plt.title(
    [
        ("Day trains", {"color": brand.colors["primary"]}),
        " lead, but ",
        ("night trains", {"color": brand.colors["accent"]}),
        " catch up",
    ]
)
plt.subtitle("Passengers in million")
plt.footnote([("Note:", {"fontweight": "bold"}), " without journeys abroad"])
_ = plt.source("Made-up data")
