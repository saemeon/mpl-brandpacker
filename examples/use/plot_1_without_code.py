"""
Without a line of code
======================

A script that is never changed gets the brand from the command line, or from a file in
its folder.
"""

# %%
# The script is plain matplotlib. This page writes it and the brand file into an empty
# folder.

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt

SCRIPT = """
import matplotlib.pyplot as plt

fig, ax = plt.subplots(layout="constrained")
ax.plot([2023, 2024, 2025, 2026], [80, 97, 104, 112])
ax.set_xticks([2023, 2024, 2025, 2026])
fig.suptitle("Passengers in million")
fig.savefig("chart.png", dpi=150)
"""

folder = Path(tempfile.mkdtemp())
(folder / "script.py").write_text(SCRIPT)
shutil.copy("acme.py", folder)


def run(*command):
    """Run a command of Python in the folder, and show the chart that it saves."""
    subprocess.run([sys.executable, *command], cwd=folder, check=True)
    fig = plt.figure(figsize=(6.3, 3.6))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.imshow(plt.imread(folder / "chart.png"))
    ax.axis("off")


# %%
# ``python script.py``: no brand
# ------------------------------

run("script.py")

# %%
# One run with the brand
# ----------------------
# ``python -m mpl_brandpacker run --brand acme.py script.py``

run("-m", "mpl_brandpacker", "run", "--brand", "acme.py", "script.py")

# %%
# All scripts and notebooks of a folder
# -------------------------------------
# ``python -m mpl_brandpacker autoload acme.py`` writes a ``matplotlibrc``. Then
# ``python script.py`` has the brand.

command = [sys.executable, "-m", "mpl_brandpacker", "autoload", "acme.py"]
subprocess.run(command, cwd=folder, check=True)

run("script.py")

# %%
# matplotlib reads this file from the folder that Python starts in. The first lines:

print("\n".join((folder / "matplotlibrc").read_text().splitlines()[:8]))
