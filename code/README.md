# Code Folder

This folder contains the Python scripts used for data preprocessing and spatial visualization, as well as the R project for model analysis, fitting, evaluation, and prediction. Python scripts are organized in `Python/` and the R project is in `R/`.

## Repository Structure

```text
code/
├── Python/   # Data preprocessing and spatial visualization scripts
├── R/        # R project, model analysis, and prediction
└── README.md
```

## Quick Python Commands

To initialize the repository, start with:

```bash
./init.sh
```

This takes approximately 15–20 minutes on OSC.

From the repository root, run a Python script without changing directories:

```bash
./init.sh plot_regions.py
```

Pass script arguments after the filename as usual:

```bash
./init.sh plot_pixels.py --help
```

## Workflow

1. **Prepare the source data.** Download the VNL `.tif` files from EOG and place them in `data/_viirs_raw`. The other `_vnm` source data have already been prepared.

2. **Initialize the data pipeline.** Run `./init.sh` to process the source data and generate the following directories:

   - `shp_boundaries`: Processed administrative boundary shapefiles organized into four levels (Level 0 to Level 3).
   - `viirs_pixel_radiance`: VIIRS nighttime-light radiance pixels extracted for each administrative level.
   - `average_radiance`: Average radiance values calculated for each administrative unit at each level.
   - `max_rad`: Coordinates of the highest-radiance VIIRS pixel for each administrative unit, using the latest available year. Run `./init.sh generate_max_rad.py` to generate these files.
   - `training_data`: Prepared datasets containing the features used for model training and prediction.

3. **Fit models and generate predictions.** Models and predictions are implemented in R and documented in `.Rmd` files stored in `R/`. Corresponding `.html` files provide explanations and code implementations. Running these R Markdown files generates outputs saved in their respective locations under `data/predicted_data/` and `figures/`.

4. **Generate spatial maps.** Python scripts are used to visualize extracted VIIRS pixels and regional indicators. See the commands below for details.

## Spatial Visualization

The `plot_pixels.py` and `plot_regions.py` map generators use a shared 8-by-10-inch white canvas at 250 dpi to keep their exported dimensions consistent.

### Plot VIIRS Pixels

```bash
./init.sh plot_pixels.py --level <level> --province "<name>" --year <year>
```

The latest available year is used by default. Use `--level 0`, `--level 1`, or `--level 2` to choose national, provincial, or level-2 boundaries. Levels 0 and 1 use the national level-0 pixel CSV; level 2 uses the level-1 province pixel CSVs (or one province with `--province "<name>"`). This keeps the plotted pixels aligned with the boundary scope without reusing pixels clipped to each level-2 outline.

Use `--year` to select a different year and `--output` to override the generated figure path. Pixels are read from `data/viirs_pixel_radiance/` and boundaries from `data/shp_boundaries/`.

### Plot Regional Indicators

```bash
./init.sh plot_regions.py --csv <csv_path> --metric <metric> --level <level> --province "<name>" --year <year>
```

The input CSV must contain the administrative unit names and the numeric indicator or prediction to visualize. Use `--csv` to specify the input file, `--metric` to select the column to plot, and `--level 1` or `--level 2` to choose provincial or level-2 boundaries. For level 2, optionally use `--province "<name>"` to plot a single province.

Use `--year` to filter by year and `--output` to specify the output figure path. The generated map is saved in `figures/` by default.