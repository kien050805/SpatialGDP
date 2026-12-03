from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure


MAP_FIGSIZE = (8, 10)
MAP_DPI = 250


def create_map_figure() -> tuple[Figure, Axes]:
    figure, axis = plt.subplots(figsize=MAP_FIGSIZE, layout="constrained")
    figure.set_facecolor("white")
    axis.set_facecolor("white")
    return figure, axis


def save_map_figure(figure: Figure, output_path: Path) -> None:
    figure.savefig(output_path, dpi=MAP_DPI, facecolor="white")
