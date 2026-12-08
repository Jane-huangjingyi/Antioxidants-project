# Run from the repository root with Rscript.
source("06_manuscript/code/08_render_antioxidant_interaction_map.R")
library(jsonlite)

target_data <- fromJSON("06_manuscript/result/table/evidence/audit/Curated_Redox_Targets_2026-12-07.json",
                        simplifyVector = FALSE)
recent_targets <- fromJSON("06_manuscript/result/table/evidence/audit/Recent_Redox_Targets_2026-12-08.json",
                           simplifyVector = FALSE)
target_data$records <- c(target_data$records, recent_targets$records)
target_data$map_rows <- c(target_data$map_rows, recent_targets$redox_map_rows)
target_codes <- c("Q", "CAT", "HT", "GEN", "HD", "MY", "PC", "CGA", "GA", "SA", "VC")
grade_fill <- c(D = "#315F9D", B = "#D7EAF6", C = "#FFE9C2", E = "#ECE0F0", F = "#16786F")
grade_text <- c(D = "#FFFFFF", B = "#234D69", C = "#724B16", E = "#5C3764", F = "#FFFFFF")

target_panel <- function(panel_tag = "A") {
  pushViewport(viewport(xscale = c(0, 100), yscale = c(0, 130)))
  on.exit(popViewport())
  network_box(50, 65, 99.4, 129.2, "white")
  network_label(2.8, 123.1, paste(panel_tag, "  Experimentally supported targets"), 25, bold = TRUE)
  network_label(2.8, 117.4, "Single-compound effects in the stated experimental models",
                14, network_colors[["muted"]])

  compounds <- vapply(target_data$compounds, function(x) x$name, character(1))
  cids <- vapply(target_data$compounds, function(x) x$cid, character(1))
  stopifnot(length(compounds) == length(target_codes), !anyDuplicated(cids))
  evidence_ids <- vapply(target_data$records, function(x) x$id, character(1))
  stopifnot(!anyDuplicated(evidence_ids))
  xs <- seq(4.7, 50.5, length.out = length(compounds))
  for (i in seq_along(xs)) {
    network_label(xs[i], 112.2, target_codes[i], 15, network_colors[["navy"]], TRUE, "centre")
  }
  network_label(56, 112.2, "PROTEIN / STEP", 13, network_colors[["muted"]], TRUE)
  network_label(71, 112.2, "OBSERVED EFFECT AND MODEL", 13, network_colors[["muted"]], TRUE)

  rows <- c(target_data$map_rows, recent_targets$context_map_rows)
  positions <- c(seq(107.1, 38, length.out = length(target_data$map_rows)), 28.3, 23.6)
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
    network_box(50, y, 95.2, 4.5, fill, border = NA)
    network_arrow(c(min(xs[tap]), 54.8), rep(y, 2), "#8FA8B1")
    for (k in seq_along(tap)) {
      x <- xs[tap[k]]
      g <- grades[k]
      network_box(x, y, 3.82, 3.85, grade_fill[[g]], border = NA)
      network_label(x, y, g, 13.4, grade_text[[g]], TRUE, "centre")
    }
    network_label(56, y, row$protein, 13.3, bold = TRUE)
    network_arrow(c(68.9, 70.2), rep(y, 2), "#8FA8B1")
    network_label(71, y + 1.02, row$effect, 13.1, bold = TRUE)
    network_label(71, y - 1.2, row$model, 10.55, network_colors[["muted"]])
    network_label(97.5, y + 1.02, sprintf("%s%02d", panel_tag, j), 9,
                  network_colors[["muted"]], align = "right")
  }

  grade_names <- c(D = "Structure", B = "Biophysical", C = "Cell engagement", E = "Enzyme assay", F = "Functional")
  for (i in seq_along(grade_names)) {
    g <- names(grade_names)[i]
    x <- 4.2 + (i - 1) * 15.9
    network_box(x, 18.3, 2.55, 3.6, grade_fill[[g]], border = NA)
    network_label(x, 18.3, g, 12, grade_text[[g]], TRUE, "centre")
    network_label(x + 2, 18.3, grade_names[[g]], 11.5, bold = TRUE)
  }
  network_label(3, 14.3, "Full table includes recent leads and syringic acid tissue readouts.",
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
  export_network(file.path(network_dir, "antioxidant_target_evidence_map"), 16.5, 12.8,
                 function() network_standalone("Dietary antioxidants", "Protein targets and observed redox effects", target_panel))
}
