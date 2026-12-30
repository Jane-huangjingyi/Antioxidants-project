# Rscript 03_candidate_selection/code/33_render_combined_dualaxis.R
# Shared code keeps the review preview and the full manuscript figure in sync.
script <- sub("--file=", "", grep("--file=", commandArgs(), value = TRUE))
source(file.path(dirname(script), "31_render_stability_values.R"))
render_capacity(file.path(fig_main, "figure2_stability_orac_dualaxis_2026-11-30"))
