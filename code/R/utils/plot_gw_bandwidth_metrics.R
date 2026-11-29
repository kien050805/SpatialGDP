library(ggplot2)
library(patchwork)

plot_gw_bandwidth_metrics <- function(
    bandwidth_results,
    selected_bandwidth
) {
  
  # p1: 2025 holdout RMSE.
  p1 <- ggplot(
    bandwidth_results,
    aes(x = bandwidth, y = holdout_RMSE)
  ) +
    geom_line(color = "#0072B2", linewidth = 0.8) +
    geom_point(
      aes(color = bandwidth == selected_bandwidth),
      size = 2.5
    ) +
    scale_color_manual(
      values = c("FALSE" = "#0072B2", "TRUE" = "#D55E00"),
      guide = "none"
    ) +
    scale_x_log10() +
    geom_vline(
      xintercept = selected_bandwidth,
      linetype = "dashed",
      color = "#D55E00"
    ) +
    labs(
      title = "GW bandwidth grid: 2025 RMSE",
      x = expression(bandwidth),
      y = "2025 holdout RMSE"
    ) +
    theme_minimal()
  
  # p2: 2025 holdout R-squared.
  p2 <- ggplot(
    bandwidth_results,
    aes(x = bandwidth, y = holdout_R_squared)
  ) +
    geom_line(color = "#0072B2", linewidth = 0.8) +
    geom_point(
      aes(color = bandwidth == selected_bandwidth),
      size = 2.5
    ) +
    scale_color_manual(
      values = c("FALSE" = "#0072B2", "TRUE" = "#D55E00"),
      guide = "none"
    ) +
    scale_x_log10() +
    geom_vline(
      xintercept = selected_bandwidth,
      linetype = "dashed",
      color = "#D55E00"
    ) +
    labs(
      title = "GW bandwidth grid: 2025 R-squared",
      x = expression(bandwidth),
      y = expression("2025 holdout " * R^2)
    ) +
    theme_minimal()
  
  # Return the combined plot.
  p1 + p2 + plot_layout(ncol = 2)
}