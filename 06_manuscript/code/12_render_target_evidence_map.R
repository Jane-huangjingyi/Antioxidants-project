# Run from the repository root with Rscript.
source("06_manuscript/code/08_render_antioxidant_interaction_map.R")
library(jsonlite)

target_data <- fromJSON("06_manuscript/result/table/evidence/audit/Curated_Redox_Targets_2026-12-07.json",
                        simplifyVector = FALSE)
recent_targets <- fromJSON("06_manuscript/result/table/evidence/audit/Recent_Redox_Targets_2026-12-08.json",
                           simplifyVector = FALSE)
target_data$records <- c(target_data$records, recent_targets$records)
target_data$map_rows <- c(target_data$map_rows, recent_targets$redox_map_rows)
followup_targets <- fromJSON("06_manuscript/result/table/evidence/audit/Followup_Redox_Targets_2026-12-10.json",
                             simplifyVector = FALSE)
replace_fields <- function(row, update) {
  if (length(update)) row[names(update)] <- update
  row
}
target_data$records <- lapply(target_data$records, function(row) {
  replace_fields(row, followup_targets$revisions[[row$id]])
})
target_data$records <- c(target_data$records, followup_targets$new_records)
target_data$map_rows <- lapply(target_data$map_rows, function(row) {
  replace_fields(row, followup_targets$map_updates[[row$protein]])
})
target_data$map_rows <- c(target_data$map_rows, followup_targets$redox_map_rows)
latest <- fromJSON("06_manuscript/result/table/evidence/audit/Target_Review_2026-12-12.json", simplifyVector = FALSE)
target_data$records <- c(target_data$records, latest$new_records)
target_data$records <- lapply(target_data$records, function(r) replace_fields(r, latest$revisions[[r$id]]))
target_data$map_rows <- c(target_data$map_rows, latest$redox_map_rows)
extra_rows <- max(0, length(target_data$map_rows) - 16L)
height_extension <- 4.6 * extra_rows
target_codes <- c("Q", "CAT", "HT", "GEN", "HD", "MY", "PC", "CGA", "GA", "SA", "VC")
grade_fill <- c(D = "#315F9D", B = "#D7EAF6", C = "#FFE9C2", E = "#ECE0F0", F = "#16786F")
grade_text <- c(D = "#FFFFFF", B = "#234D69", C = "#724B16", E = "#5C3764", F = "#FFFFFF")

target_panel <- function(panel_tag = "A") {
  top <- 130 + height_extension
  pushViewport(viewport(xscale = c(0, 100), yscale = c(0, top)))
  on.exit(popViewport())
  network_box(50, top / 2, 99.4, top - .8, "white")
  network_label(2.8, top - 6.9, paste(panel_tag, "  Experimentally supported targets"), 25, bold = TRUE)
  network_label(2.8, top - 12.6, "Single-compound effects in the stated experimental models",
                14, network_colors[["muted"]])

  compounds <- vapply(target_data$compounds, function(x) x$name, character(1))
  cids <- vapply(target_data$compounds, function(x) x$cid, character(1))
  stopifnot(length(compounds) == length(target_codes), !anyDuplicated(cids))
  evidence_ids <- vapply(target_data$records, function(x) x$id, character(1))
  stopifnot(!anyDuplicated(evidence_ids))
  # Give source identifiers their own column. Check the label widths on each
  # graphics device because the raster and SVG font metrics can differ.
  row_label <- function(x, y, label, max_width, size, bold=FALSE, color=network_colors[["ink"]]) {
    g <- textGrob(label, gp=gpar(fontsize=size, fontface=if (bold) "bold" else "plain"))
    w <- convertWidth(grobWidth(g), "native", valueOnly=TRUE)
    fitted <- size * min(1, max_width / w)
    stopifnot(is.finite(fitted), fitted >= 9.5)
    network_label(x, y, label, fitted, color, bold)
  }
  network_label(2.95, top - 17.8, "ID", 11, network_colors[["muted"]], TRUE, "centre")
  xs <- seq(6.7, 49.6, length.out = length(compounds))
  for (i in seq_along(xs)) {
    network_label(xs[i], top - 17.8, target_codes[i], 15, network_colors[["navy"]], TRUE, "centre")
  }
  network_label(54.6, top - 17.8, "PROTEIN / STEP", 13, network_colors[["muted"]], TRUE)
  network_label(69.7, top - 17.8, "OBSERVED EFFECT AND MODEL", 13, network_colors[["muted"]], TRUE)

  rows <- c(target_data$map_rows, recent_targets$context_map_rows)
  positions <- c(seq(top - 22.9, 38, length.out = length(target_data$map_rows)), 28.3, 23.6)
  stopifnot(length(positions) == length(rows))
  network_label(3, 33.3, "RECENT TARGET EVIDENCE FOR INFLAMMATION ENDPOINTS", 11.5,
                network_colors[["ochre"]], TRUE)
  for (j in seq_along(rows)) {
    row <- rows[[j]]
    y <- positions[j]
    mapping <- match(unlist(row$records), evidence_ids)
    stopifnot(!anyNA(mapping))
    support <- target_data$records[mapping]
    tap <- match(vapply(support, function(x) x$compound, character(1)), compounds)
    grades <- vapply(support, function(x) x$grade, character(1))
    stopifnot(!anyNA(tap), !anyDuplicated(tap), all(grades %in% names(grade_fill)))
    fill <- if (j > length(target_data$map_rows)) "#FBF5E9" else if (j %% 2L) "#F1F6F7" else "#F8FAFA"
    network_box(50, y, 97.1, 4.5, fill, border = NA)
    network_arrow(c(min(xs[tap]), 53.5), rep(y, 2), "#8FA8B1")
    for (k in seq_along(tap)) {
      x <- xs[tap[k]]
      g <- grades[k]
      network_box(x, y, 3.82, 3.85, grade_fill[[g]], border = NA)
      network_label(x, y, g, 13.4, grade_text[[g]], TRUE, "centre")
    }
    row_label(54.6, y, row$protein, 12.35, 13.3, bold = TRUE)
    network_arrow(c(67.5, 68.9), rep(y, 2), "#8FA8B1")
    row_label(69.7, y + 1.02, row$effect, 28.1, 13.1, bold = TRUE)
    row_label(69.7, y - 1.2, row$model, 28.1, 10.55, color=network_colors[["muted"]])
    network_label(2.95, y, sprintf("%s%02d", panel_tag, j), 10.3,
                  network_colors[["muted"]], TRUE, "centre")
  }

  grade_names <- c(D = "Structure", B = "Biophysical", C = "Cell engagement", E = "Enzyme assay", F = "Functional")
  for (i in seq_along(grade_names)) {
    g <- names(grade_names)[i]
    x <- 4.2 + (i - 1) * 15.9
    network_box(x, 18.3, 2.55, 3.6, grade_fill[[g]], border = NA)
    network_label(x, 18.3, g, 12, grade_text[[g]], TRUE, "centre")
    network_label(x + 2, 18.3, grade_names[[g]], 11.5, bold = TRUE)
  }
  network_label(3, 14.3, "See the evidence table for assay limits, pending sources and downstream readouts.",
                11, network_colors[["muted"]])
  for (i in seq_along(compounds)) {
    x <- 3 + ((i - 1) %% 6) * 15.85
    y <- if (i <= 6L) 11.3 else 7.5
    network_label(x, y, paste(target_codes[i], compounds[i]), 10.2, bold = TRUE)
    network_label(x, y - 1.7, paste("CID", cids[i]), 9.5, network_colors[["muted"]])
  }
  network_label(3, 2.6, "Source: Strong_Redox_Target_Evidence_Table.md",
                9.5, network_colors[["muted"]])
}

if (sys.nframe() == 0L) {
  export_network(file.path(network_dir, "antioxidant_target_evidence_map"), 16.5, 12.8 + .45 * extra_rows,
                 function() network_standalone("Dietary antioxidants", "Protein targets and observed redox effects", target_panel))
}
