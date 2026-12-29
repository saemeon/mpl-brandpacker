"""Design of acme for charts and tables.

Change the values, then run this file to see a chart and a table::

    python acme.py

In a script::

    from acme import brand

    plt = brand.pyplot()  # or brand.activate(), for all figures of matplotlib.pyplot
"""

import mpl_brandpacker as mbp

brand = mbp.Brand(
    # "text", "muted" and "grid" colour the texts, the notes and the grid lines. The
    # other names are free.
    colors={
        "primary": "#1f4e79",
        "accent": "#d97706",
        "third": "#5b8c5a",
        "fourth": "#8a5a83",
        "text": "#1f2933",
        "muted": "#616e7c",
        "grid": "#e4e7eb",
    },
    # Colours of the data series, in this order.
    cycle=["primary", "accent", "third", "fourth"],
    # Name of an installed font. For another one, add its files:
    # font_files=[Path(__file__).parent / "MyFont.ttf"]
    font="DejaVu Sans",
    font_sizes={"title": 13, "subtitle": 10, "body": 9, "note": 8},
    # The first size is the default.
    figure_sizes_mm={"full": (160, 90), "half": (80, 80)},
    source="Source: {}",
    # Distances around the title and the notes, in points.
    spacing={"margin": 10, "gap": 3, "pad": 8},
    # The header from top to bottom, if it should hold more; `mfk` is
    # `mplfigurekit`:
    # header=[
    #     mfk.Row(["title", mfk.Col("date", align="right")]),
    #     "subtitle",
    #     mfk.Line(),
    #     "legend",
    # ],
    # Rows around each axes, filled with `ax.set_title` and `ax.legend`; the layout
    # makes room for them:
    # panel=["title", "axes", "legend"],
    # rc={"figure.constrained_layout.use": True},
)


def demo() -> None:
    """Draw a chart and a table into the current folder."""
    import pandas as pd

    plt = brand.pyplot()
    years = range(2020, 2026)

    _fig, ax = plt.subplots()
    ax.plot(years, [100, 104, 103, 109, 114, 118], label="Exports")
    ax.plot(years, [100, 101, 106, 107, 109, 113], label="Imports")
    ax.legend()
    plt.title("Exports grew faster than imports")
    plt.subtitle("Index, 2020 = 100")
    plt.source("Example data")
    plt.savefig("demo_chart.png", dpi=150)

    sales = pd.DataFrame(
        {"2024": [12.5, 9.1, 21.6], "2025": [14.0, 8.7, 22.7]},
        index=pd.Index(["North", "South", "Total"], name="Region"),
    )
    plt.figure(figsize=(6.3, 2.4))
    table = plt.table(sales)  # needs: pip install "mpl-brandpacker[table]"
    table.rows[["Total"]].bold()
    plt.title("Sales by region")
    plt.subtitle("In CHF million")
    plt.source("Example data")
    plt.savefig("demo_table.png", dpi=150)


if __name__ == "__main__":
    demo()
