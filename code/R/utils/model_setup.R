library(sf)

scale_features <- function(data, features, means, sds) {
  data |>
    cbind(
      scale(data[features], center = means, scale = sds) |>
        as.data.frame() |>
        setNames(paste0(features, "_scaled"))
    )
}

construct_design_matrix <- function(data, year_matrix, features, year_columns) {
  cbind(
    year_matrix |> `colnames<-`(year_columns),
    data |>
      select(paste0(features, "_scaled")) |>
      as.matrix()
  )
}

prepare_model_setup <- function(
  regression_data,
  training_years = 2020:2024,
  holdout_year = 2025,
  feature_columns = c("mean_radiance", "population", "pixel_count"),
  response = "grdp_per_capita"
) {
  # Split training data and holdout data
  training_data <- regression_data |>
    filter(year %in% training_years)
  holdout_data <- regression_data |>
    filter(year == holdout_year)

  # Compute training data statistics.
  feature_means <- training_data |>
    select(all_of(feature_columns)) |>
    lapply(mean)
  feature_sds <- training_data |>
    select(all_of(feature_columns)) |>
    lapply(sd)

  # Standardize features using training data statistics.
  training_data <- scale_features(
    training_data, feature_columns, feature_means, feature_sds
  )
  holdout_data <- scale_features(
    holdout_data, feature_columns, feature_means, feature_sds
  )

  # Calculate temporal extrapolation weights.
  temporal_weights <-
    rep(1 / length(training_years), length(training_years)) +
    (holdout_year - mean(training_years)) *
      (training_years - mean(training_years)) /
      sum((training_years - mean(training_years))^2)

  # Construct year indicator matrices.
  year_columns <- paste0("year_", training_years)

  training_year_matrix <- outer(
    training_data$year,
    training_years,
    FUN = "=="
  ) * 1

  holdout_year_matrix <- matrix(
    rep(temporal_weights, each = nrow(holdout_data)),
    nrow = nrow(holdout_data)
  )

  # Construct design matrices.
  X_train <- construct_design_matrix(
    training_data, training_year_matrix, feature_columns, year_columns
  )
  X_test <- construct_design_matrix(
    holdout_data, holdout_year_matrix, feature_columns, year_columns
  )

  # Standardize response using training data statistics.
  y_train_scaled <- training_data[response] |> scale()

  response_mean <- attr(y_train_scaled, "scaled:center")
  response_sd <- attr(y_train_scaled, "scaled:scale")

  y_train <- y_train_scaled |> as.numeric()

  y_test <- holdout_data[response] |>
    scale(center = response_mean, scale = response_sd) |>
    as.numeric()

  # Convert design matrices into spatial sf objects.
  training_sf <- st_as_sf(
    data.frame(
      X_train,
      longitude = training_data$longitude,
      latitude = training_data$latitude,
      grdp_per_capita = y_train
    ),
    coords = c("longitude", "latitude"),
    crs = 4326,
    remove = FALSE
  )

  holdout_sf <- st_as_sf(
    data.frame(
      X_test,
      longitude = holdout_data$longitude,
      latitude = holdout_data$latitude,
      grdp_per_capita = y_test
    ),
    coords = c("longitude", "latitude"),
    crs = 4326,
    remove = FALSE
  )

  return(list(
    X_train = X_train,
    y_train = y_train,
    X_test = X_test,
    y_test = y_test,
    training_data = training_data,
    holdout_data = holdout_data,
    training_sf = training_sf,
    holdout_sf = holdout_sf,
    training_years = training_years,
    holdout_year = holdout_year,
    feature_columns = feature_columns,
    feature_means = feature_means,
    feature_sds = feature_sds,
    response_mean = response_mean,
    response_sd = response_sd
  ))
}

prepare_full_model_setup <- function(
  regression_data,
  feature_columns = c("mean_radiance", "population", "pixel_count"),
  response = "grdp_per_capita"
) {
  # Compute data statistics.
  feature_means <- regression_data |>
    select(all_of(feature_columns)) |>
    lapply(mean)

  feature_sds <- regression_data |>
    select(all_of(feature_columns)) |>
    lapply(sd)

  # Standardize features using data statistics.
  regression_data <- scale_features(
    regression_data, feature_columns, feature_means, feature_sds
  )

  # Construct year indicator matrix.
  years <- sort(unique(regression_data$year))
  year_columns <- paste0("year_", years)

  year_matrix <- outer(
    regression_data$year,
    years,
    FUN = "=="
  ) * 1

  # Construct design matrix.
  X <- construct_design_matrix(
    regression_data, year_matrix, feature_columns, year_columns
  )

  # Standardize response using data statistics.
  y <- regression_data[response] |> scale()
  response_mean <- attr(y, "scaled:center")
  response_sd <- attr(y, "scaled:scale")

  # Convert design matrix into spatial sf object.
  regression_sf <- st_as_sf(
    data.frame(
      X,
      longitude = regression_data$longitude,
      latitude = regression_data$latitude,
      grdp_per_capita = y
    ),
    coords = c("longitude", "latitude"),
    crs = 4326,
    remove = FALSE
  )

  return(list(
    X = X,
    y = y,
    years = years,
    regression_sf = regression_sf,
    feature_columns = feature_columns,
    feature_means = feature_means,
    feature_sds = feature_sds,
    response_mean = response_mean,
    response_sd = response_sd
  ))
}


prepare_prediction_data <- function(
  prediction_data,
  provincial_grdp_data,
  provincial_population_data,
  feature_columns,
  feature_means,
  feature_sds
) {
  prediction_data |>
    mutate(
      grdp_pc_2025 = provincial_grdp_data[["2025"]][
        match(level_1, provincial_grdp_data$province)
      ],
      province_population_2025 = provincial_population_data[["2025"]][
        match(level_1, provincial_population_data$province)
      ]
    ) |>
    scale_features(feature_columns, feature_means, feature_sds)
}
