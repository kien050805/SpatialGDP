# DA401 Capstone Project - [Kien Le]

## Project Title
Application of NPP-VIIRS Nighttime Light Imagery for GDP Spatialization and Economic Differences in Vietnam

## Research Question
This project aims to investigate how NPP-VIIRS nighttime light imagery can be used to spatialize economic activity and identify regional economic differences in Vietnam. The main question is whether nighttime light intensity can serve as a useful proxy for GDP and provide a more detailed representation of economic activity across different regions. The project will use nighttime light imagery from the Earth Observation Group’s VIIRS nighttime light dataset, available from the Earth Observation Group, along with regional economic data, such as GDP by province or region. While GDP provides an important measure of economic activity, aggregated GDP statistics can obscure differences between regions and provide limited information about the geographic distribution of economic production. By analyzing the spatial distribution of nighttime lights and comparing it with regional GDP, this project will evaluate whether nighttime imagery can reveal patterns of economic activity that traditional GDP statistics may overlook. The results could also help identify geographic factors associated with regional economic differences, such as rivers, elevation, transportation networks, and urbanization. More broadly, this research could demonstrate how remotely sensed data can complement traditional economic statistics and provide researchers and policymakers with a more detailed understanding of regional economic development in Vietnam.

## Data Sources

- **VIIRS Nighttime Light:** Annual VIIRS nighttime light data are obtained from the [Earth Observation Group (EOG)](https://eogdata.mines.edu/products/vnl/). This project uses Annual VNL V2, derived from monthly Day/Night Band (DNB) observations. The processing procedure is documented in `VNL_v22_readme_20230707.pptx` from the reference folder in `/data`.

- **Administrative Boundaries:** Vietnam administrative boundary data are obtained from [Humanitarian Data Exchange (HDX)](https://data.humdata.org/dataset/cod-ab-vnm) and [GIS.vn](https://gis.vn/don-vi-hanh-chinh-viet-nam) for lower-level boundaries. The source files include national, provincial, and lower-level administrative boundaries, which are processed and organized under `shp_boundaries/`.

- **Population and Economic Data:** Population and economic statistics are collected from the [Vietnam National Statistics Office (NSO)](https://www.nso.gov.vn/en/statistical-data/), including national GDP, regional population, and provincial GRDP per capita. Provincial statistics are supplemented by provincial statistical yearbooks. Following Resolution No. 202/2025/QH15 (June 12, 2025), Vietnam's provincial-level administrative structure consists of 34 units: 28 provinces and 6 centrally governed cities.

## Methods

The workflow begins with Python-based preprocessing of VIIRS nighttime light imagery and Vietnam administrative boundaries. Radiance data are extracted and aggregated at different administrative levels, then combined with population, GRDP per capita, land area, and spatial coordinates to construct model-ready datasets.

R Markdown is used for exploratory data analysis, model fitting, evaluation, and spatial prediction. Several modeling approaches are implemented and compared, including linear regression, constrained linear regression, ridge regression, neural networks, and geographically weighted regression (GWR). The resulting predictions are used to estimate and visualize GRDP per capita at the lower administrative level.

## Repository Structure

Each major directory contains its own README documenting its internal structure and contents.

```text
.
├── code/       # Python preprocessing and R model analysis
├── data/       # Source data, processed datasets, and model outputs
├── figures/    # Generated figures and prediction maps
├── writing/    # Research proposal, drafts, and final paper
├── init.sh     # Runs the Python data preparation pipeline
├── plot.sh     # Generates prediction maps
├── R.Rproj     # RStudio project file
└── README.md
```

- **`code/`**: Python scripts for spatial data preparation and mapping, and R Markdown reports for exploratory analysis, model fitting, and prediction.
- **`data/`**: Source data, processed spatial datasets, model-ready inputs, and generated prediction outputs.
- **`figures/`**: Figures generated during exploratory analysis, model fitting, diagnostics, and spatial visualization.
- **`writing/`**: Project Proposal, Literature Review, and Final Paper.
- **`init.sh`**: Runs the Python preprocessing pipeline in sequence to prepare the datasets required for analysis.
- **`plot.sh`**: Generates level-2 prediction maps for model outputs.
- **`R.Rproj`**: RStudio project file for the repository.

## Getting Started

### 1. Download VIIRS Nighttime Light Data

Download the Annual VNL V2 data (`.tif` files) from the [official source](https://eogdata.mines.edu/products/vnl/) or the [provided Google Drive folder](https://drive.google.com/drive/folders/1q0Urdw-IS8kwAInWTvprRK7FgzrEvgaM?usp=sharing).

Place the downloaded files in `data/_viirs_raw/` and unzip them if necessary.

### 2. Initialize the Project

From the repository root, run:

```bash
./init.sh
```

This initializes the project data by preprocessing the downloaded VIIRS files. Other required datasets are already included in the repository.

### 3. Generate Maps

**Nighttime light pixel maps:**

```bash
./init.sh plot_pixels.py --level <level> --province "<name>" --year <year>
```

The latest available year is used by default. Use `--level 0`, `--level 1`, or `--level 2` to select national, provincial, or level-2 boundaries, respectively. Levels 0 and 1 use the national level-0 pixel CSV, while level 2 uses level-1 province pixel CSVs, optionally filtered by `--province "<name>"`. This ensures the plotted pixels align with the selected boundary scope. Use `--year` to select a different year and `--output` to specify the output path.

**GRDP and prediction maps:**

```bash
./init.sh plot_regions.py --csv <csv_path> --metric <metric> --level <level> --province "<name>" --year <year>
```

The input CSV must contain administrative unit names and the numeric indicator to visualize. Use `--csv` to specify the input file, `--metric` to select the column, and `--level 1` or `--level 2` to select provincial or level-2 boundaries. For level 2, `--province "<name>"` can be used to restrict the map to a single province. Use `--year` to filter the data and `--output` to specify the output path. Maps are saved in `figures/` by default.

### 4. R Analysis

The repository includes regression and prediction datasets, along with knitted PDF and HTML documents for documenting the R analyses. These documents can be knitted without running the initialization step.

For more detailed instructions on individual components, refer to the README files in their respective directories.