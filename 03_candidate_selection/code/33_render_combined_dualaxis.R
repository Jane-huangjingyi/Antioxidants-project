# Independent figure: single dual-axis plot, x=51 compounds (stability order).
# Left y = rank shift (status colors); right y = ORAC mol TE/mol (observed interval #C7D6E3, median #3977A8, model marker).
# Run: Rscript 03_candidate_selection/code/33_render_combined_dualaxis.R
root <- normalizePath(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(), value = TRUE))), "..", ".."))
library(jsonlite); source(file.path(root, "00_project", "paths.R"))
d <- read.csv(file.path(tab_selection, "08_stability_ranking_with_values.csv"), stringsAsFactors = FALSE)
figdir <- fig_main; dir.create(figdir, showWarnings = FALSE, recursive = TRUE)
suppressPackageStartupMessages({ library(ggplot2); library(svglite) })
d <- d[!is.na(d$model_orac_mol_te_per_mol) & d$model_orac_mol_te_per_mol != "", ]
d <- d[order(as.numeric(d$priority_rank)), ]
d$compound <- factor(d$compound, levels = d$compound)
d$shift <- ifelse(d$max_rank_shift == "unavailable", 45, as.numeric(d$max_rank_shift))
d$obs <- as.numeric(d$observed_orac_mol_te_per_mol_median)
d$omin <- as.numeric(d$observed_min); d$omax <- as.numeric(d$observed_max)
d$model <- as.numeric(d$model_orac_mol_te_per_mol)
d$grp <- ifelse(d$status == "RETAIN_STABLE_WITHIN_10", "Retained (<=10)",
         ifelse(d$status == "HOLD_RANK_SHIFT_OVER_10", "Hold: shift>10", "Hold: unavailable"))
d$grp <- factor(d$grp, levels = c("Retained (<=10)", "Hold: shift>10", "Hold: unavailable"))
S <- 45; O <- ceiling(max(c(d$omax, d$model), na.rm = TRUE)); k <- S / O
p <- ggplot(d, aes(x = compound)) +
  geom_hline(yintercept = 10, linetype = "dashed", color = "grey40") +
  geom_linerange(aes(ymin = omin * k, ymax = omax * k), color = "#C7D6E3", linewidth = 3, alpha = 0.9) +
  geom_point(aes(y = obs * k), color = "#3977A8", size = 2) +
  geom_point(aes(y = model * k), shape = 18, color = "#E07B39", size = 2) +
  geom_text(aes(y = omax * k, label = sprintf("%.1f", obs)), vjust = -0.6, size = 2, color = "#3977A8") +
  geom_point(aes(y = shift, color = grp), size = 2.2) +
  scale_color_manual(values = c("Retained (<=10)" = "#2ca02c", "Hold: shift>10" = "#ff7f0e", "Hold: unavailable" = "#9467bd"), name = "Rank shift (left axis)") +
  scale_y_continuous(name = "Max rank shift (LEFT)", limits = c(0, S),
                     sec.axis = sec_axis(~ . / k, name = "ORAC mol TE/mol (RIGHT)")) +
  labs(title = "Stability-priority ranking of all 51 modeled compounds: rank shift (left) + ORAC (right)",
       subtitle = "x = compounds in stability order; blue band = observed min-max (#C7D6E3), blue dot = median (#3977A8), orange diamond = model; values above band; dashed = +/-10",
       x = NULL, caption = "Source: 08_stability_ranking_with_values.csv (30_build_stability_values.py). Dual axis: left shift, right ORAC.") +
  theme_minimal(base_size = 10) +
  theme(axis.text.x = element_text(angle = 90, hjust = 1, vjust = 0.5, size = 6.5),
        legend.position = "bottom", plot.title = element_text(face = "bold", size = 11),
        plot.caption = element_text(size = 7, color = "grey30"), panel.grid.minor = element_blank())
out <- file.path(figdir, "figure2_stability_orac_dualaxis_2026-11-30")
ggsave(paste0(out, ".png"), p, width = 16, height = 8, dpi = 300, bg = "white")
svglite(paste0(out, ".svg"), width = 16, height = 8, bg = "white"); print(p); dev.off()
cat("saved", out, ".png/.svg | compounds:", nrow(d), "| O:", O, "\n")
