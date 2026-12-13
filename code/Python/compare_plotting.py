"""
Compare calibrated commune-level GRDP per-capita predictions on maps.
Author: Kien Le
These modules are intended solely to generate comparative figures for the paper and are not designed for practical applications.
AI disclosure: This code was generated with the assistance of AI. 
The author has reviewed and edited the code to ensure its accuracy and functionality.
Last Update: 2026-12-13
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import FuncNorm
from matplotlib.figure import Figure

from map_plotting import save_map_figure
from plot_regions import (
	LEVEL1_BOUNDARY,
	LEVEL2_BOUNDARIES,
	name_key,
	prepare_indicator,
	read_level1_boundaries,
	read_level2_boundaries,
)
from utils import name_slug


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PREDICTIONS_DIR = PROJECT_ROOT / "data" / "predicted_data"
FIGURE_DIR = PROJECT_ROOT / "figures" / "model_summary"
DEFAULT_BOUNDARIES_DIR = PROJECT_ROOT / "data" / "shp_boundaries"
DEFAULT_YEAR = 2025
DEFAULT_CMAP = "viridis"
DEFAULT_FOCUS_CENTER = 200
DEFAULT_FOCUS_SCALE = 5.0
DEFAULT_COLOR_LEVELS = 512
DEFAULT_LAYOUT = (2, 2)


@dataclass(frozen=True)
class PredictionMapConfig:
	"""Identify one model prediction series and its calibration for a panel."""

	model: str
	csv_path: Path
	prediction_column: str
	adjustment_method: str
	year: int | None = DEFAULT_YEAR

	@property
	def title(self) -> str:
		return f"{self.model} | {self.adjustment_method}"


# Prediction columns contain the already calibrated values; the method label
# documents the calibration represented by the selected column.
COMPARISON = (
	PredictionMapConfig(
		model="Neural Network",
		csv_path=PREDICTIONS_DIR / "nn_model" / "nn_model_level2_predictions.csv",
		prediction_column="scaled_predictions",
		adjustment_method="Proportional Scaling",
	),
	PredictionMapConfig(
		model="Linear",
		csv_path=(
			PREDICTIONS_DIR / "linear_model" / "linear_model_level2_predictions.csv"
		),
		prediction_column="scaled_predictions",
		adjustment_method="Proportional Scaling",
	),
	PredictionMapConfig(
		model="GWR (MaxRad)",
		csv_path=(
			PREDICTIONS_DIR / "gw_model" / "gw_model_max_rad_level2_predictions.csv"
		),
		prediction_column="additive_predictions",
		adjustment_method="Additive Adjustment",
	),
	PredictionMapConfig(
		model="GWR (Centroid)",
		csv_path=(
			PREDICTIONS_DIR / "gw_model" / "gw_model_centroid_level2_predictions.csv"
		),
		prediction_column="scaled_predictions",
		adjustment_method="Proportional Scaling",
	),
)


def province_commune_boundaries(
	province: str,
	level1_path: Path = LEVEL1_BOUNDARY,
	level2_directory: Path = LEVEL2_BOUNDARIES,
) -> tuple[gpd.GeoDataFrame, str]:
	"""Load commune boundaries for a province and return its canonical name."""
	level1 = read_level1_boundaries(level1_path)
	province_key = name_slug(province)
	matches = level1.loc[level1["unit_name"].map(name_slug) == province_key]
	if matches.empty:
		available = ", ".join(
			sorted(str(name) for name in level1["unit_name"].dropna().tolist())
		)
		raise ValueError(
			f"Province {province!r} was not found in the level-1 boundaries. "
			f"Available provinces: {available}"
		)

	canonical_name = str(matches.iloc[0]["unit_name"])
	boundaries = read_level2_boundaries(level2_directory, level1)
	boundaries = boundaries.loc[
		boundaries["province_name"].map(name_key) == name_key(canonical_name)
	].copy()
	if boundaries.empty:
		raise FileNotFoundError(f"No commune boundaries found for {canonical_name}.")
	boundaries["unit_key"] = boundaries["unit_name"].map(name_key)
	boundaries["province_key"] = boundaries["province_name"].map(name_key)
	return boundaries, canonical_name


def prepare_panel_data(
	config: PredictionMapConfig,
	province: str,
	boundaries: gpd.GeoDataFrame,
) -> gpd.GeoDataFrame:
	"""Join one configured prediction column to the selected commune shapes."""
	indicator = prepare_indicator(
		config.csv_path,
		metric=config.prediction_column,
		level=2,
		name_column="name",
		province_column="level_1",
		year=config.year,
	)
	province_key = name_key(province)
	indicator = indicator.loc[indicator["province_key"] == province_key]
	merged = boundaries.merge(
		indicator,
		on=["province_key", "unit_key"],
		how="left",
		validate="one_to_one",
	)
	if not np.isfinite(merged[config.prediction_column]).any():
		raise ValueError(
			f"No finite {config.prediction_column!r} predictions matched "
			f"the communes in {province!r} from {config.csv_path}."
		)
	return merged


def plot_prediction_comparison(
	configurations: Sequence[PredictionMapConfig],
	province: str,
	output_path: Path,
	boundaries_dir: Path = DEFAULT_BOUNDARIES_DIR,
	cmap: str = DEFAULT_CMAP,
	focus_center: float = DEFAULT_FOCUS_CENTER,
	focus_scale: float = DEFAULT_FOCUS_SCALE,
	color_levels: int = DEFAULT_COLOR_LEVELS,
	layout: tuple[int, int] = DEFAULT_LAYOUT,
) -> Figure:
	"""Create a four-panel comparison with a shared nonlinear color scale.

	Each configuration chooses the CSV column containing the desired
	pre-calibrated values; the adjustment method is included in its panel title.
	The centered asinh transform emphasizes values near ``focus_center`` while
	compressing the tails. All finite predictions remain within the color scale.
	"""
	if len(configurations) != 4:
		raise ValueError("Exactly four configurations are required.")
	if layout not in ((4, 1), (2, 2), (1, 4)):
		raise ValueError("Layout must be (4, 1), (2, 2), or (1, 4).")
	if not np.isfinite(focus_center):
		raise ValueError("The color focus center must be finite.")
	if not np.isfinite(focus_scale) or focus_scale <= 0:
		raise ValueError("The color focus scale must be a positive finite number.")
	if color_levels < 2:
		raise ValueError("At least two color levels are required.")

	boundaries, canonical_province = province_commune_boundaries(
		province,
		level1_path=boundaries_dir / "level1" / "vnm_level1.shp",
		level2_directory=boundaries_dir / "level2",
	)
	panel_data = [
		prepare_panel_data(config, canonical_province, boundaries)
		for config in configurations
	]
	all_values = np.concatenate(
		[
			data[config.prediction_column]
			.to_numpy(dtype=float, na_value=np.nan)[
				np.isfinite(data[config.prediction_column].to_numpy(dtype=float))
			]
			for config, data in zip(configurations, panel_data)
		]
	)
	if all_values.size == 0:
		raise ValueError("The selected prediction columns contain no finite values.")
	data_min = float(all_values.min())
	data_max = float(all_values.max())
	if data_min == data_max:
		raise ValueError("The selected predictions must span more than one value.")

	def forward(values: np.ndarray) -> np.ndarray:
		return np.arcsinh((values - focus_center) / focus_scale)

	def inverse(values: np.ndarray) -> np.ndarray:
		return focus_center + focus_scale * np.sinh(values)

	normalization = FuncNorm(
		(forward, inverse),
		vmin=data_min,
		vmax=data_max,
		clip=False,
	)
	color_map = plt.get_cmap(cmap, lut=color_levels)

	rows, columns = layout
	figure, axes = plt.subplots(
		rows,
		columns,
		figsize=(6.3 * columns, 4.5 * rows),
		squeeze=False,
		layout="constrained",
	)
	figure.set_facecolor("white")
	min_x, min_y, max_x, max_y = boundaries.total_bounds
	for axis, config, data in zip(axes.flat, configurations, panel_data):
		data.plot(
			column=config.prediction_column,
			ax=axis,
			cmap=color_map,
			norm=normalization,
			edgecolor="#f3f0e9",
			linewidth=0.25,
			missing_kwds={"color": "#d9d9d9", "label": "No data"},
		)
		axis.set_title(config.title, loc="left", pad=9)
		axis.set_xlabel("Longitude")
		axis.set_ylabel("Latitude")
		axis.tick_params(colors="#333333", labelcolor="#333333")
		axis.set_aspect("equal", adjustable="box")
		axis.set_xlim(min_x, max_x)
		axis.set_ylim(min_y, max_y)

	figure.suptitle(
		f"{canonical_province} | Commune-level GRDP per capita estimates",
		fontsize=14,
	)
	colorbar = figure.colorbar(
		ScalarMappable(norm=normalization, cmap=color_map),
		ax=axes,
		shrink=0.78,
		label=(
			"GRDP per capita (million VND); centered asinh color stretch "
			f"near {focus_center:g}"
		),
	)
	colorbar.ax.tick_params(colors="#333333")

	output_path.parent.mkdir(parents=True, exist_ok=True)
	save_map_figure(figure, output_path)
	print(f"Saved figure to {output_path.resolve()}")
	return figure


def main() -> None:
	output_path = FIGURE_DIR / "ho_chi_minh_city_commune_grdp_pc_calibration_comparison.png"
	figure = plot_prediction_comparison(
		configurations=COMPARISON,
		province="Ho Chi Minh city",
		output_path=output_path,
		layout=DEFAULT_LAYOUT,
	)
	plt.close(figure)


if __name__ == "__main__":
	main()
