"""Design of Acme, the brand of the examples in this folder."""

import mpl_brandpacker as mbp

brand = mbp.Brand(
    colors={
        "primary": "#1f4e79",
        "accent": "#d97706",
        "third": "#5b8c5a",
        "text": "#1f2933",
        "muted": "#616e7c",
        "grid": "#e4e7eb",
    },
    cycle=["primary", "accent", "third"],
    font_sizes={"title": 13, "subtitle": 10, "body": 9, "note": 8},
    figure_sizes_mm={"full": (160, 90), "half": (80, 80)},
    align_axes=True,
    rc={"figure.constrained_layout.use": True},
)
