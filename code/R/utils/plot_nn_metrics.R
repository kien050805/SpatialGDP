library(ggplot2)
library(patchwork)

plot_nn_metrics <- function(nn_results) {
  # Select the decay rate minimizing RMSE for each number of neurons.
  nn_best <- nn_results |>
    group_by(size) |>
    slice_min(
      holdout_RMSE,
      n = 1,
      with_ties = FALSE
    ) |>
    ungroup() |>
    arrange(size)

  # Identify the neuron count with the lowest overall holdout RMSE.
  selected_nn <- nn_best |>
    slice_min(
      holdout_RMSE,
      n = 1,
      with_ties = FALSE
    )

  # p1: 2025 holdout RMSE.
  p1 <- ggplot(
    nn_best,
    aes(x = size, y = holdout_RMSE)
  ) +
    geom_line(color = "#0072B2", linewidth = 0.8) +
    geom_point(
      aes(color = size == selected_nn$size),
      size = 2.5
    ) +
    scale_color_manual(
      values = c("FALSE" = "#0072B2", "TRUE" = "#D55E00"),
      guide = "none"
    ) +
    geom_vline(
      xintercept = selected_nn$size,
      linetype = "dashed",
      color = "#D55E00"
    ) +
    labs(
      title = "Neural network: 2025 RMSE",
      x = "Number of hidden neurons",
      y = "2025 holdout RMSE"
    ) +
    theme_minimal()

  # p2: 2025 holdout R-squared.
  p2 <- ggplot(
    nn_best,
    aes(x = size, y = holdout_R_squared)
  ) +
    geom_line(color = "#0072B2", linewidth = 0.8) +
    geom_point(
      aes(color = size == selected_nn$size),
      size = 2.5
    ) +
    scale_color_manual(
      values = c("FALSE" = "#0072B2", "TRUE" = "#D55E00"),
      guide = "none"
    ) +
    geom_vline(
      xintercept = selected_nn$size,
      linetype = "dashed",
      color = "#D55E00"
    ) +
    labs(
      title = "Neural network: 2025 R-squared",
      x = "Number of hidden neurons",
      y = expression("2025 holdout " * R^2)
    ) +
    theme_minimal()

  # Return the combined plot.
  p1 + p2 + plot_layout(ncol = 2)
}
