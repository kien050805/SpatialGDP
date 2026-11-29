library(ggplot2)
library(patchwork)

plot_ridge_lambda_metrics <- function(
  lambda_results,
  selected_lambda
) {
  # p1: 2025 holdout RMSE.
  p1 <- ggplot(
    lambda_results,
    aes(x = lambda, y = holdout_RMSE)
  ) +
    geom_line(color = "#0072B2", linewidth = 0.8) +
    geom_point(
      aes(color = lambda == selected_lambda),
      size = 2.5
    ) +
    scale_color_manual(
      values = c("FALSE" = "#0072B2", "TRUE" = "#D55E00"),
      guide = "none"
    ) +
    scale_x_log10() +
    geom_vline(
      xintercept = selected_lambda,
      linetype = "dashed",
      color = "#D55E00"
    ) +
    labs(
      title = "Ridge penalty grid: 2025 RMSE",
      x = expression(lambda),
      y = "2025 holdout RMSE"
    ) +
    theme_minimal()

  # p2: 2025 holdout R-squared.
  p2 <- ggplot(
    lambda_results,
    aes(x = lambda, y = holdout_R_squared)
  ) +
    geom_line(color = "#0072B2", linewidth = 0.8) +
    geom_point(
      aes(color = lambda == selected_lambda),
      size = 2.5
    ) +
    scale_color_manual(
      values = c("FALSE" = "#0072B2", "TRUE" = "#D55E00"),
      guide = "none"
    ) +
    scale_x_log10() +
    geom_vline(
      xintercept = selected_lambda,
      linetype = "dashed",
      color = "#D55E00"
    ) +
    labs(
      title = "Ridge penalty grid: 2025 R-squared",
      x = expression(lambda),
      y = expression("2025 holdout " * R^2)
    ) +
    theme_minimal()

  # Return the combined plot.
  p1 + p2 + plot_layout(ncol = 2)
}
