# Run from the repository root after 15_profile_redox_target_pathways.py.
source("06_manuscript/code/08_render_antioxidant_interaction_map.R")

evidence_dir <- "06_manuscript/result/table/evidence"
pilot <- read.csv(file.path(evidence_dir, "Redox_Target_Pathway_Pilot.csv"), encoding = "UTF-8")
coverage <- read.csv(file.path(evidence_dir, "Redox_Target_Pathway_Coverage.csv"), encoding = "UTF-8")
names(pilot)[1] <- names(coverage)[1] <- "cohort"
stopifnot(nrow(pilot)>0, !anyNA(pilot$term_id))
human <- subset(pilot, tax_id == 9606 & cohort == "redox_dependency" & hit_n >= 2 & source!="Reactome")
human <- human[order(human$bh_fdr, human$term_id), ]
focus_go <- subset(human, source %in% c("GO_BP", "GO_MF", "GO_CC") & bh_fdr <= .05)
focus_go <- focus_go[!duplicated(focus_go[c("source", "hit_genes")]), ]
focus_go <- focus_go[order(focus_go$source, focus_go$bh_fdr), ]
focus_kegg <- head(subset(human, source == "KEGG"), 3L)
focus <- rbind(focus_go, focus_kegg)
stopifnot(nrow(focus) > 0)
query <- subset(coverage, tax_id == 9606 & cohort == "redox_dependency" & source == "GO_BP")
genes <- strsplit(query$input_symbols, ";", fixed = TRUE)[[1]]

pilot_panel <- function() {
  pushViewport(viewport(xscale = c(0, 100), yscale = c(0, 100)))
  on.exit(popViewport())
  network_box(50, 50, 99, 99, "white")
  network_label(3, 92, "Human genes with experimental redox dependency", 23, bold = TRUE)
  network_label(3, 86, "One GO term per branch and identical hit set. Three lowest KEGG adjusted P values with at least two hits.",
                12.5, network_colors[["muted"]])
  network_label(3, 77, "GO TERM / KEGG PATHWAY", 12, network_colors[["muted"]], TRUE)
  network_label(89.5, 77, "BH FDR", 12, network_colors[["muted"]], TRUE)
  xs <- seq(46, 84, length.out = length(genes))
  for (i in seq_along(genes)) {
    network_label(xs[i], 77, genes[i], 11, network_colors[["navy"]], TRUE, "centre")
  }
  ys <- seq(68.8, 23, length.out = nrow(focus))
  for (i in seq_len(nrow(focus))) {
    row <- focus[i, ]
    y <- ys[i]
    is_go <- row$source != "KEGG"
    row_fill <- if (is_go) "#EDF6F5" else "#FBF2E4"
    hit_fill <- if (is_go) network_colors[["teal"]] else network_colors[["ochre"]]
    network_box(50, y, 95, min(7.6,45/nrow(focus)), row_fill, border = NA)
    network_label(3.5, y + 1.4, row$term_name, 14, bold = TRUE)
    network_label(3.5, y - 1.65, paste(gsub("_", " ", row$source), row$term_id, sep = "  /  "),
                  10.5, network_colors[["muted"]])
    hits <- strsplit(row$hit_genes, ";", fixed = TRUE)[[1]]
    for (j in seq_along(xs)) {
      network_box(xs[j], y, 4.0, 3.6, if (genes[j] %in% hits) hit_fill else "#E1E9EA", border = NA)
    }
    network_label(89.5, y, formatC(row$bh_fdr, digits = 2, format = "g"), 14, hit_fill, TRUE)
  }
  network_label(3, 12.7, "Filled cells indicate database annotation. GO and KEGG use species- and source-specific backgrounds.",
                11.5, network_colors[["muted"]])
  network_label(3, 7, "MAPK loses significance without the ovarian cancer study. The full set includes pro-oxidant responses.",
                11.5, network_colors[["muted"]])
}

export_network(file.path(dirname(network_dir), "antioxidant_go_kegg_target_pilot"), 16, 10,
               function() network_standalone("GO and KEGG target overlap", "Exploratory annotation of the human redox set", pilot_panel))
