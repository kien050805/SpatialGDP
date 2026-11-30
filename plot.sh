#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$repo_root"

models=("linear_model" "ridge_model" "gw_model" "nn_model")

# Select models to plot.
case "${1:-}" in
    all)
        selected_models=("${models[@]}")
        ;;
    linear_model|ridge_model|gw_model|nn_model)
        selected_models=("$1")
        ;;
    *)
        echo "Usage: ./plot.sh {all|linear_model|ridge_model|gw_model|nn_model}" >&2
        exit 1
        ;;
esac

# Define plotting configurations.
metrics=("additive_predictions" "scaled_predictions")
provinces=("Ha Noi" "Lam Dong" "Quang Ninh" "Ho Chi Minh city")

# Plot each selected model.
for model in "${selected_models[@]}"; do
    output_dir="figures/${model}"
    mkdir -p "$output_dir"

    # Select CSV files.
    if [[ "$model" == "gw_model" ]]; then
        csv_files=(
            "data/predicted_data/gw_model/gw_model_max_rad_level2_predictions.csv"
            "data/predicted_data/gw_model/gw_model_centroid_level2_predictions.csv"
        )
        labels=("max_rad" "centroid")
    else
        csv_files=("data/predicted_data/${model}/${model}_level2_predictions.csv")
        labels=("$model")
    fi

    # Plot each CSV.
    for i in "${!csv_files[@]}"; do
        csv="${csv_files[$i]}"
        label="${labels[$i]}"

        # Plot nationwide predictions.
        for metric in "${metrics[@]}"; do
            python3 code/Python/plot_regions.py \
                --csv "$csv" \
                --metric "$metric" \
                --level 2 \
                --year 2025 \
                --output "$output_dir/level2_${label}_${metric}_grdp_per_capita.png"
        done

        # Plot selected provinces for both prediction types.
        for province in "${provinces[@]}"; do
            province_filename="${province// /_}"
            province_filename="${province_filename,,}"

            for metric in "${metrics[@]}"; do
                python3 code/Python/plot_regions.py \
                    --csv "$csv" \
                    --metric "$metric" \
                    --level 2 \
                    --province "$province" \
                    --year 2025 \
                    --output "$output_dir/${province_filename}_level2_${label}_${metric}_grdp_per_capita.png"
            done
        done
    done
done