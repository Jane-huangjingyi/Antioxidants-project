# Independent figure: stability ranking + modeled ORAC + observed ORAC (mol TE/mol). PNG+SVG.
# Run: Rscript 03_candidate_selection/code/31_render_stability_values.R
root <- normalizePath(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(), value = TRUE))), "..", ".."))
d <- read.csv(file.path(root, "03_candidate_selection/result/table/08_stability_ranking_with_values.csv"), stringsAsFactors = FALSE)
figdir <- file.path(root, "03_candidate_selection/result/figure"); dir.create(figdir, showWarnings = FALSE, recursive = TRUE)
suppressPackageStartupMessages({ library(ggplot2); library(svglite); library(patchwork) })
d <- d[d$priority_rank <= 25, ]
d$shift <- ifelse(d$max_rank_shift == "unavailable", 45, as.numeric(d$max_rank_shift))
d$model <- as.numeric(d$model_orac_mol_te_per_mol); d$obs <- as.numeric(d$observed_orac_mol_te_per_mol_median)
d$grp <- ifelse(d$status == "RETAIN_STABLE_WITHIN_10", "Retained (<=10)",
         ifelse(d$status == "HOLD_RANK_SHIFT_OVER_10", "Hold: shift>10", "Hold: unavailable"))
d$grp <- factor(d$grp, levels = c("Retained (<=10)", "Hold: shift>10", "Hold: unavailable"))
d$compound <- factor(d$compound, levels = rev(d$compound))
cols <- c("Retained (<=10)" = "#2ca02c", "Hold: shift>10" = "#ff7f0e", "Hold: unavailable" = "#9467bd")
base <- theme_minimal(base_size = 10) + theme(legend.position = "none", axis.text.y = element_text(size = 7),
        plot.title = element_text(face = "bold", size = 10), panel.grid.minor = element_blank())
p1 <- ggplot(d, aes(x = shift, y = compound, color = grp)) +
  geom_vline(xintercept = 10, linetype = "dashed", color = "grey40") +
  geom_point(size = 2.4) + scale_color_manual(values = cols) +
  labs(title = "Stability (max rank shift)", x = "shift", y = NULL) + base
p2 <- ggplot(d, aes(x = model, y = compound, color = grp)) +
  geom_point(size = 2.4) + scale_color_manual(values = cols) +
  labs(title = "Modeled ORAC (mol TE/mol)", x = "exp(model location)", y = NULL) +
  base + theme(axis.text.y = element_blank())
p3 <- ggplot(d, aes(x = obs, y = compound, color = grp)) +
  geom_point(size = 2.4) + scale_color_manual(values = cols) +
  labs(title = "Observed ORAC median (mol TE/mol)", x = "median reported", y = NULL) +
  base + theme(axis.text.y = element_blank())
p <- p1 | p2 | p3
p <- p + plot_annotation(title = "Stability-priority ranking with modeled and observed ORAC values (top 25)",
                         caption = "Left: +/-10 stability rule (dashed). Middle: released connected-model estimate. Right: median reported ORAC. Green = the 12 retained. Source: 08_stability_ranking_with_values.csv (30_build_stability_values.py).",
                         theme = theme(plot.caption = element_text(size = 7, color = "grey30"), plot.title = element_text(face = "bold")))
out <- file.path(figdir, "stability_ranking_with_values_2026-11-30")
ggsave(paste0(out, ".png"), p, width = 14, height = 8, dpi = 300, bg = "white")
svglite(paste0(out, ".svg"), width = 14, height = 8, bg = "white"); print(p); dev.off()
cat("saved", out, ".png/.svg\n")
