# Independent figure code: stability-priority ranking (why the 12 were chosen; extend to 15/20). PNG+SVG.
# Run: Rscript 03_candidate_selection/code/28_render_stability_ranking.R
root <- normalizePath(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(), value = TRUE))), "..", ".."))
library(jsonlite); source(file.path(root, "00_project", "paths.R"))
d <- read.csv(file.path(tab_selection, "07_stability_priority_ranking.csv"), stringsAsFactors = FALSE)
figdir <- fig_selection; dir.create(figdir, showWarnings = FALSE, recursive = TRUE)
suppressPackageStartupMessages({ library(ggplot2); library(svglite) })
d <- d[!is.na(d$priority_rank) & d$priority_rank <= 25, ]
stopifnot(nrow(d) == 25, all(d$max_rank_shift != "unavailable"))
d$shift <- as.numeric(d$max_rank_shift)
d$grp <- ifelse(d$status == "RETAIN_STABLE_WITHIN_10", "Retained (stable <=10)",
         ifelse(d$status == "HOLD_RANK_SHIFT_OVER_10", "Hold: shift >10", "Hold: unavailable on deletion"))
d$grp <- factor(d$grp, levels = c("Retained (stable <=10)", "Hold: shift >10", "Hold: unavailable on deletion"))
p <- ggplot(d, aes(x = priority_rank, y = shift, color = grp)) +
  geom_hline(yintercept = 10, linetype = "dashed", color = "grey40") +
  geom_vline(xintercept = c(12.5, 15.5, 20.5), linetype = "dotted", color = c("#2ca02c", "#ff7f0e", "#9467bd")) +
  geom_segment(aes(xend = priority_rank, y = 0, yend = shift), alpha = 0.4) +
  geom_point(aes(shape = grp), size = 3) +
  geom_text(data = d[d$priority_rank <= 12, ], aes(label = compound), angle = 45, hjust = -0.2, vjust = -0.4, size = 2.6, color = "#2ca02c") +
  scale_color_manual(values = c("Retained (stable <=10)" = "#2ca02c", "Hold: shift >10" = "#ff7f0e", "Hold: unavailable on deletion" = "#9467bd")) +
  scale_shape_manual(values = c(16, 17, 15)) +
  annotate("text", x = 12.5, y = 47, label = "12", color = "#2ca02c", size = 3.5) +
  annotate("text", x = 15.5, y = 47, label = "15", color = "#ff7f0e", size = 3.5) +
  annotate("text", x = 20.5, y = 47, label = "20", color = "#9467bd", size = 3.5) +
  labs(title = "Stability-priority ranking: why the 12 were chosen",
       subtitle = "y = max rank shift across fits/DOI-deletion (lower = more stable); dashed = +/-10 rule; dotted = selection cutoffs 12/15/20",
       x = "Stability-priority rank", y = "Max absolute rank shift", color = NULL, shape = NULL,
       caption = "Top-12 = retained set. Extending to 15/20 adds the next least-unstable compounds. Source: 07_stability_priority_ranking.csv (27_build_stability_ranking.py).") +
  theme_minimal(base_size = 11) + theme(legend.position = "bottom", plot.title = element_text(face = "bold"),
        plot.caption = element_text(size = 7.5, color = "grey30"))
out <- file.path(figdir, "stability_priority_ranking_2026-11-30")
ggsave(paste0(out, ".png"), p, width = 12, height = 7, dpi = 300, bg = "white")
svglite(paste0(out, ".svg"), width = 12, height = 7, bg = "white"); print(p); dev.off()
cat("saved", out, ".png/.svg\n")
