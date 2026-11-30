"""
Generate coordinates of the maximum-radiance pixel for Vietnam's admin units.
Author: Kien Le
AI disclosure: This code was generated with the assistance of AI. 
The author has reviewed and edited the code to ensure its accuracy and functionality.
Last Update: 2026-11-30
"""

from __future__ import annotations

import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

from utils import name_slug, unique_level2_slugs


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PIXELS_DIR = PROJECT_ROOT / "data" / "viirs_pixel_radiance"
DEFAULT_BOUNDARIES_DIR = PROJECT_ROOT / "data" / "shp_boundaries"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "max_rad"
PIXEL_FILE_SUFFIX = "_pixel_radiance.csv"


def available_years(pixels_dir: Path) -> list[str]:
    level0_dir = pixels_dir / "level0"
    if not level0_dir.is_dir():
        raise FileNotFoundError(f"Level-0 pixel directory not found: {level0_dir}")

    years = sorted(
        path.name
        for path in level0_dir.iterdir()
        if path.is_dir()
        and (path / f"vnm_{path.name}{PIXEL_FILE_SUFFIX}").is_file()
    )
    if not years:
        raise FileNotFoundError(f"No yearly level-0 pixel CSVs found in {level0_dir}")
    return years


def latest_year(pixels_dir: Path) -> str:
    years = available_years(pixels_dir)
    if any(re.fullmatch(r"\d{4}", year) is None for year in years):
        raise ValueError(f"Expected four-digit year directories, found: {years}")
    return years[-1]


def max_radiance_coordinates(pixels_path: Path) -> tuple[float, float]:
    pixels = pd.read_csv(
        pixels_path,
        usecols=("longitude", "latitude", "radiance"),
    )
    pixels = pixels.replace([np.inf, -np.inf], np.nan).dropna(
        subset=("longitude", "latitude", "radiance")
    )
    if pixels.empty:
        raise ValueError(f"No valid radiance pixels found in {pixels_path}")

    max_pixel = pixels.loc[pixels["radiance"].idxmax()]
    return float(max_pixel["latitude"]), float(max_pixel["longitude"])


def add_max_radiance_coordinates(
    boundaries: gpd.GeoDataFrame, pixel_paths: list[Path]
) -> pd.DataFrame:
    if "name" not in boundaries.columns:
        raise ValueError("A boundary file is missing the required 'name' column.")
    if len(boundaries) != len(pixel_paths):
        raise ValueError("Each boundary must have exactly one corresponding pixel file.")

    coordinates = [max_radiance_coordinates(path) for path in pixel_paths]
    result = boundaries.drop(columns="geometry").copy()
    result["latitude"] = [latitude for latitude, _ in coordinates]
    result["longitude"] = [longitude for _, longitude in coordinates]
    return result


def write_max_rad(max_rad: pd.DataFrame, filename: str, output_dir: Path) -> Path:
    output_path = output_dir / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)
    max_rad.to_csv(output_path, index=False, encoding="utf-8")
    print(f"Wrote {len(max_rad)} maximum-radiance locations to {output_path.resolve()}")
    return output_path


def generate_level0(
    year: str, pixels_dir: Path, boundaries_dir: Path, output_dir: Path
) -> Path:
    boundaries_path = boundaries_dir / "level0" / "vnm_level0.shp"
    boundaries = gpd.read_file(boundaries_path)
    pixels_path = pixels_dir / "level0" / year / f"vnm_{year}{PIXEL_FILE_SUFFIX}"
    max_rad = add_max_radiance_coordinates(boundaries, [pixels_path])
    max_rad.insert(0, "level", 0)
    return write_max_rad(max_rad, "level0_max_rad.csv", output_dir)


def generate_level1(
    year: str, pixels_dir: Path, boundaries_dir: Path, output_dir: Path
) -> Path:
    boundaries_path = boundaries_dir / "level1" / "vnm_level1.shp"
    boundaries = gpd.read_file(boundaries_path)
    if "name" not in boundaries.columns:
        raise ValueError(
            f"Level-1 boundary file is missing the 'name' field: {boundaries_path}"
        )

    names = boundaries["name"].dropna().astype(str).str.strip()
    if len(names) != len(boundaries) or names.eq("").any():
        raise ValueError(
            f"Level-1 boundaries contain missing or empty names: {boundaries_path}"
        )
    slugs = [name_slug(name) for name in names]
    if not all(slugs) or len(slugs) != len(set(slugs)):
        raise ValueError("Level-1 names produce invalid or duplicate pixel file stems.")

    pixel_paths = [
        pixels_dir / "level1" / year / f"{slug}_{year}{PIXEL_FILE_SUFFIX}"
        for slug in slugs
    ]
    max_rad = add_max_radiance_coordinates(boundaries, pixel_paths)
    max_rad.insert(0, "level", 1)
    return write_max_rad(max_rad, "level1_max_rad.csv", output_dir)


def generate_level2(
    year: str, pixels_dir: Path, boundaries_dir: Path, output_dir: Path
) -> Path:
    level2_dir = boundaries_dir / "level2"
    shapefiles = sorted(level2_dir.glob("*/*.shp"))
    if not shapefiles:
        raise FileNotFoundError(f"No level-2 shapefiles found under {level2_dir}")

    level1 = gpd.read_file(boundaries_dir / "level1" / "vnm_level1.shp")
    if level1.crs is None or "name" not in level1.columns:
        raise ValueError("The level-1 boundary file must have a CRS and 'name' column.")
    province_names = level1["name"].dropna().astype(str).str.strip()
    province_by_slug = {name_slug(name): name for name in province_names}
    if len(province_by_slug) != len(province_names):
        raise ValueError("Level-1 boundary names have ambiguous directory slugs.")

    province_max_rad = []
    for path in shapefiles:
        province_slug = path.parent.name
        if province_slug not in province_by_slug:
            raise ValueError(
                f"Cannot match level-2 directory {province_slug!r} to a level-1 name."
            )
        boundaries = gpd.read_file(path)
        if "name" not in boundaries.columns:
            raise ValueError(
                f"Level-2 boundary file is missing the 'name' field: {path}"
            )
        if boundaries.crs is None:
            raise ValueError(f"Level-2 boundary file has no CRS: {path}")
        if boundaries.crs != level1.crs:
            boundaries = boundaries.to_crs(level1.crs)

        names = boundaries["name"].dropna().astype(str).str.strip()
        if len(names) != len(boundaries) or names.eq("").any():
            raise ValueError(
                f"Level-2 boundaries contain missing or empty names: {path}"
            )
        slugs = unique_level2_slugs(names.tolist())
        pixel_paths = [
            pixels_dir
            / "level2"
            / province_slug
            / year
            / f"{unit_slug}_{year}{PIXEL_FILE_SUFFIX}"
            for unit_slug in slugs
        ]
        boundaries["province"] = province_by_slug[province_slug]
        province_max_rad.append(add_max_radiance_coordinates(boundaries, pixel_paths))

    max_rad = pd.concat(province_max_rad, ignore_index=True)
    if max_rad.duplicated(["province", "name"]).any():
        raise ValueError("Level-2 boundaries contain duplicate units within a province.")
    max_rad.insert(0, "level", 2)
    return write_max_rad(max_rad, "level2_max_rad.csv", output_dir)


def generate_max_radiance(
    year: str | None = None,
    pixels_dir: Path = DEFAULT_PIXELS_DIR,
    boundaries_dir: Path = DEFAULT_BOUNDARIES_DIR,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
) -> None:
    if year is None:
        year = latest_year(pixels_dir)
    generate_level0(year, pixels_dir, boundaries_dir, output_dir)
    generate_level1(year, pixels_dir, boundaries_dir, output_dir)
    generate_level2(year, pixels_dir, boundaries_dir, output_dir)


def main() -> None:
    generate_max_radiance()


if __name__ == "__main__":
    main()