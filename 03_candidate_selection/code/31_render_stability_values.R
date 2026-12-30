# Rscript 03_candidate_selection/code/31_render_stability_values.R
# Script 33 uses the same renderer for the complete 51-compound Figure 2.
# Native SVG marks and text remain editable. PNG pixels are drawn from this SVG.
if (.Platform$OS.type == "windows") {
  version_dir <- paste(R.version$major, sub("[.].*$", "", R.version$minor), sep = ".")
  user_lib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", version_dir)
  if (dir.exists(user_lib)) .libPaths(c(user_lib, .libPaths()))
}
root <- normalizePath(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(), value = TRUE))), "..", ".."))
source(file.path(root, "00_project", "paths.R"))

render_capacity <- function(stem, n_display = 51L) {
  d <- read.csv(file.path(tab_selection, "08_stability_ranking_with_values.csv"),
                stringsAsFactors = FALSE, na.strings = c("", "unavailable"))
  d <- d[!is.na(d$conditional_rank), ]
  d <- d[order(d$priority_rank), ]
  stopifnot(identical(d$priority_rank, 1:51), identical(sort(d$conditional_rank), 1:51),
            all(d$model_cohort == "plus_2021_conditionally"), sum(d$n_obs) == 125,
            all(d$observed_min <= d$observed_orac_mol_te_per_mol_median),
            all(d$observed_orac_mol_te_per_mol_median <= d$observed_max),
            all(is.na(d$max_rank_shift) == (d$status == "HOLD_RANK_UNAVAILABLE_AFTER_DOI_DELETION")))
  d <- head(d, n_display)
  groups <- unique(d$status)
  shift_max <- 30
  capacity_max <- 20
  stopifnot(max(d$max_rank_shift, na.rm = TRUE) <= shift_max,
            max(d$observed_max, d$model_orac_mol_te_per_mol) <= capacity_max)

  # Two independent axes prevent the rank displacement from looking like a capacity.
  W <- 1550
  row_h <- 33
  strip_h <- 47
  H <- 248 + strip_h * length(groups) + row_h * nrow(d) + 86
  shift_x <- function(x) 628 + x * (866 - 628) / shift_max
  orac_x <- function(x) 984 + x * (1402 - 984) / capacity_max
  navy <- "#123348"
  ink <- "#1C3344"
  muted <- "#476477"
  teal <- "#00786E"
  blue <- "#316A9F"
  amber <- "#BD560B"
  violet <- "#796499"
  pale <- "#D2E4EE"
  palette <- c(RETAIN_STABLE_WITHIN_10 = teal, HOLD_RANK_SHIFT_OVER_10 = amber,
               HOLD_RANK_UNAVAILABLE_AFTER_DOI_DELETION = violet)
  bg <- c("#E5F3EF", "#FFF1E3", "#F1EDF7")
  reasons <- c("Retained    /    Maximum shift of 10 places or fewer",
               "On hold    /    Maximum shift above 10 places",
               "On hold    /    Rank unavailable after removing a report")

  xml <- character()
  emit <- function(fmt, ...) xml <<- c(xml, sprintf(fmt, ...))
  esc <- function(s) gsub(">", "&gt;", gsub("<", "&lt;", gsub("&", "&amp;", s, fixed = TRUE),
                                          fixed = TRUE), fixed = TRUE)
  label <- function(x, y, value, size = 20, color = ink, bold = FALSE, anchor = "middle") {
    emit('<text x="%g" y="%g" font-size="%g" fill="%s" font-weight="%d" text-anchor="%s">%s</text>',
         x, y, size, color, if (bold) 700 else 400, anchor, esc(value))
  }
  rect <- function(x, y, w, h, color)
    emit('<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>', x, y, w, h, color)
  point <- function(x, y, r, color)
    emit('<circle cx="%g" cy="%g" r="%g" fill="%s"/>', x, y, r, color)
  diamond <- function(x, y) {
    emit('<path d="M %g %g l 7 7 l -7 7 l -7 -7 Z" fill="%s" stroke="white" stroke-width="1"/>',
         x, y - 7, amber)
  }

  emit('<?xml version="1.0" encoding="UTF-8"?>')
  emit(paste0('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" ',
              'viewBox="0 0 %d %d" font-family="Arial,Helvetica,sans-serif">'), W, H, W, H)
  emit('<title>First-round ORAC-FL estimates and rank stability</title>')
  rect(0, 0, W, H, "white")
  rect(0, 0, W, 112, navy)
  label(38, 51, "Rank stability and molar antioxidant capacity", 41, "white", TRUE, "start")
  sample <- if (n_display == 51L) "All 51 ranked compounds" else "First 25 in stability order"
  label(40, 88, paste(sample, " |  125 observations from 14 DOI reports in the first-round model"),
        23, "#D4EBF3", FALSE, "start")
  label(41, 150, "Order follows stability. Rank follows fitted capacity.", 21, muted, TRUE, "start")
  rect(622, 132, 2, 22, teal)
  label(637, 150, "10-place limit", 20, muted, FALSE, "start")
  rect(864, 140, 48, 6, "#8EB2CC")
  point(888, 143, 6, blue)
  label(926, 150, "Observed range and median", 20, muted, FALSE, "start")
  diamond(1228, 143)
  label(1245, 150, "Conditional estimate", 20, muted, FALSE, "start")
  label(68, 202, "Order", 20, ink, TRUE)
  label(123, 202, "Compound", 21, ink, TRUE, "start")
  label(479, 202, "Rank", 20, ink, TRUE)
  label(560, 202, "DOIs", 20, ink, TRUE)
  label(shift_x(15), 193, "Maximum rank shift", 21, ink, TRUE)
  label(orac_x(10), 193, "ORAC-FL  (mol TE/mol compound)", 21, ink, TRUE)
  label(1481, 202, "Estimate", 20, ink, TRUE)
  for (x in seq(0, shift_max, 10)) label(shift_x(x), 227, x, 18, muted)
  for (x in seq(0, capacity_max, 5)) label(orac_x(x), 227, x, 18, muted)

  y <- 242
  for (i in seq_along(groups)) {
    group <- groups[i]
    color <- palette[group]
    part <- d[d$status == group, ]
    emit('<g id="%s">', group)
    rect(31, y, W - 62, strip_h - 3, bg[i])
    rect(31, y, 6, strip_h - 3, color)
    label(52, y + 29, reasons[i], 22, color, TRUE, "start")
    label(W - 53, y + 29, paste(nrow(part), "shown"), 20, color, TRUE, "end")
    y <- y + strip_h
    for (j in seq_len(nrow(part))) {
      r <- part[j, ]
      cy <- y + row_h / 2
      emit('<g id="row-%s" data-priority="%d" data-rank="%d" data-count="%d" data-fit="%.6f">',
           r$candidate_id, r$priority_rank, r$conditional_rank, r$n_obs, r$model_orac_mol_te_per_mol)
      emit('<title>%s | %s</title>', esc(r$compound), esc(r$observation_ids))
      if (j %% 2 == 0) rect(31, y, W - 62, row_h, "#F5F8FA")
      label(68, cy + 7, r$priority_rank, 19, muted)
      label(123, cy + 7, r$compound, 20, ink, i == 1, "start")
      label(479, cy + 7, r$conditional_rank, 20, ink, TRUE)
      label(560, cy + 7, r$n_doi, 19, muted)
      if (!is.na(r$max_rank_shift)) {
        rect(shift_x(0), cy - 1, shift_x(shift_max) - shift_x(0), 2, "#DCE6EB")
        rect(shift_x(10) - 1, y, 2, row_h, teal)
        rect(shift_x(0), cy - 2, shift_x(r$max_rank_shift) - shift_x(0), 4, color)
        point(shift_x(r$max_rank_shift), cy, 6, color)
        label(910, cy + 7, r$max_rank_shift, 19, color, TRUE)
      } else {
        label(shift_x(15), cy + 6, "Rank lost", 18, color)
      }
      for (x in seq(0, capacity_max, 5)) rect(orac_x(x) - 0.5, y, 1, row_h, "#DAE5EB")
      lo <- orac_x(r$observed_min)
      hi <- orac_x(r$observed_max)
      rect(lo, cy - 7, hi - lo, 5, "#8EB2CC")
      point(orac_x(r$observed_orac_mol_te_per_mol_median), cy - 5, 5, blue)
      diamond(orac_x(r$model_orac_mol_te_per_mol), cy + 5)
      label(1481, cy + 7, sprintf("%.3f", r$model_orac_mol_te_per_mol), 20, ink)
      emit("</g>")
      y <- y + row_h
    }
    emit("</g>")
  }
  rect(31, y + 12, W - 62, 1, pale)
  label(39, y + 43, "Stability combines five scenarios with report deletion in the 15-report sensitivity set. A lost rank has no numerical shift.",
        19, muted, FALSE, "start")
  label(39, y + 72, "Blue spans show observed minima and maxima across protocols. TE denotes Trolox equivalents. DOI counts refer to reports.",
        19, muted, FALSE, "start")
  emit("</svg>")
  dir.create(dirname(stem), recursive = TRUE, showWarnings = FALSE)
  writeLines(xml, paste0(stem, ".svg"), useBytes = TRUE)
  invisible(rsvg::rsvg_png(paste0(stem, ".svg"), file = paste0(stem, ".png"), width = 3 * W, height = 3 * H))
  message(stem, " | ", nrow(d), " compounds")
}

if (sys.nframe() == 0L) {
  render_capacity(file.path(fig_selection, "stability_ranking_with_values_2026-11-30"), 25L)
}
