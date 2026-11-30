# DA401 Capstone Project - [Kien Le]

## Project Title
Application of NPP-VIIRS Nighttime Light Imagery for GDP Spatialization and Economic Differences in Vietnam

## Research Question
This project investigate how nighttime light imagery can be used to estimate and spatialize GRDP per capita in Vietnam. The main research question is whether nighttime light intensity can serve as a useful proxy for GRDP per capita and provide a more detailed representation of the spatial distribution of economic activity across different regions. This project uses nighttime light imagery from the Earth Observation Group’s VIIRS nighttime light dataset, along with regional economic data, including provincial GRDP per capita. While GRDP per capita provides an important measure of regional economic development, aggregated provincial statistics can obscure differences in the spatial distribution of economic activity within each province. By analyzing the spatial distribution of nighttime lights and comparing it with provincial GRDP per capita, this project aims to develop models for estimating GRDP per capita at a finer administrative level, providing a more detailed representation of regional economic activity than traditional statistical data alone. This research aims to demonstrate how remotely sensed data can complement traditional economic statistics and provide researchers and policymakers with a more detailed understanding of regional economic development in Vietnam.

## Data Sources

- **VIIRS Nighttime Light:** Annual VIIRS nighttime light data are obtained from the [Earth Observation Group (EOG)](https://eogdata.mines.edu/products/vnl/). This project uses Annual VNL V2, derived from monthly Day/Night Band (DNB) observations. The processing procedure is documented in `VNL_v22_readme_20230707.pptx` from the reference folder in `/data`.

- **Administrative Boundaries:** Vietnam administrative boundary data are obtained from [Humanitarian Data Exchange (HDX)](https://data.humdata.org/dataset/cod-ab-vnm) and [GIS.vn](https://gis.vn/don-vi-hanh-chinh-viet-nam) for lower-level boundaries. The source files include national, provincial, and lower-level administrative boundaries, which are processed and organized under `shp_boundaries/`.

- **Population and Economic Data:** Population and economic statistics are collected from the [Vietnam National Statistics Office (NSO)](https://www.nso.gov.vn/en/statistical-data/), including national GDP, regional population, and provincial GRDP per capita. Provincial statistics are supplemented by provincial statistical yearbooks. Following Resolution No. 202/2025/QH15 (June 12, 2025), Vietnam's provincial-level administrative structure consists of 34 units: 28 provinces and 6 centrally governed cities.

## Methods

Python is used to preprocess VIIRS nighttime light imagery and Vietnam administrative boundaries. Radiance pixels are extracted and aggregated at different administrative levels. Administrative centroids and maximum-radiance pixel coordinates are also generated. These data are then combined with population, GRDP per capita, land area, and spatial coordinates to construct model-ready datasets. Python scripts also support spatial visualization of extracted pixels and regional indicators.

R Markdown is used for exploratory data analysis, model fitting, evaluation, and prediction. Several modeling approaches are implemented and compared, including linear regression, constrained linear regression, ridge regression, geographically weighted regression, and neural networks. The resulting models are used to estimate GRDP per capita at the level-2 administrative level, producing level-2 GRDP per capita estimates.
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

Download the Annual VNL V2 data (`.tif` files) from the [official source](https://eogdata.mines.edu/products/vnl/) or the [Google Drive folder](https://drive.google.com/drive/folders/1q0Urdw-IS8kwAInWTvprRK7FgzrEvgaM?usp=sharing).

Place the files in `data/_viirs_raw/` and unzip them if necessary.

### 2. Initialize the Project

From the repository root, run:

```bash
./init.sh
```

This preprocesses the VIIRS data and initializes the project datasets. The initialization process takes approximately 20 minutes when run on the Ohio Super Computer.

Other required datasets are already included in the repository.

### 3. Generate Radiance Maps

<details>
<summary><strong>Nighttime light pixel maps</strong></summary>

```bash
./init.sh plot_pixels.py --level <level> --province "<name>" --year <year>
```

- `--level`: `0` (national), `1` (provincial), or `2` (commune).
- `--province`: Optionally select a province when plotting level-2 boundaries.
- `--year`: Select the year to plot. The latest available year is used by default.
- `--output`: Optionally specify the output figure path.

Levels 0 and 1 use the national level-0 pixel CSV, while level 2 uses level-1 province pixel CSVs. This ensures pixels align with the selected boundary scope.

</details>

<details>
<summary><strong>GRDP and prediction maps</strong></summary>

```bash
./init.sh plot_regions.py --csv <csv_path> --metric <metric> --level <level> --province "<name>" --year <year>
```

- `--csv`: Input CSV containing administrative unit names and numeric indicators.
- `--metric`: Column to visualize.
- `--level`: `1` (provincial) or `2` (commune).
- `--province`: Optionally restrict level-2 maps to a single province.
- `--year`: Select the year to plot.
- `--output`: Optionally specify the output figure path.

Maps are saved in `figures/` by default.

</details>

### 4. Generate Model Prediction Maps

The repository includes maps of the level-2 predictions generated by the models. To regenerate these maps, run:

```bash
./plot.sh all
```

This generates maps for all supported models. To generate maps for an individual model, replace `all` with `linear_model`, `ridge_model`, `gw_model`, or `nn_model`.

### 5. R Analysis

The repository includes knitted PDF and HTML reports for the R analyses. Since the regression and prediction datasets are provided in the repository, the R Markdown reports can be run without executing the initialization processes.

Refer to the README files within individual directories for more detailed instructions and documentation.