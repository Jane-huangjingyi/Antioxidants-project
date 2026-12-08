# Run from the repository root with Rscript.
library(grid)
.libPaths(c("04_05_experimental_validation/local_library", .libPaths()))
library(svglite)

network_dir <- "06_manuscript/result/figure/previews/reaction_network"
network_colors <- c(ink = "#162D3D", muted = "#405D6C", header = "#113044", header_text = "#D7E8EE",
                    background = "#EDF2F3", navy = "#315D8A", teal = "#08746D",
                    plum = "#74527C", ochre = "#865019", border = "#CFDDE2")

network_label <- function(x, y, text, size = 11, color = network_colors[["ink"]],
                          bold = FALSE, align = "left") {
  grid.text(text, unit(x, "native"), unit(y, "native"), just = align,
            gp = gpar(col = color, fontsize = size, fontface = if (bold) "bold" else "plain"))
}

network_arrow <- function(x, y, color, dashed = FALSE, tip = TRUE) {
  grid.lines(unit(x, "native"), unit(y, "native"),
             arrow = if (tip) arrow(type = "closed", length = unit(1.7, "mm")),
             gp = gpar(col = color, fill = color, lwd = 1.5,
                       lty = if (dashed) "dashed" else "solid"))
}

network_box <- function(x, y, w, h, fill, border = network_colors[["border"]]) {
  grid.roundrect(unit(x, "native"), unit(y, "native"), unit(w, "native"), unit(h, "native"),
                 r = unit(1.8, "mm"), gp = gpar(fill = fill, col = border))
}

network_header <- function(title, subtitle, title_size = 30) {
  grid.rect(gp = gpar(fill = network_colors[["background"]], col = NA))
  pushViewport(viewport(xscale = c(0, 100), yscale = c(0, 100)))
  grid.rect(unit(50, "native"), unit(95.5, "native"), unit(100, "native"), unit(9, "native"),
            gp = gpar(fill = network_colors[["header"]], col = NA))
  network_label(3.2, 96.9, title, title_size, "white", TRUE)
  network_label(3.2, 93.2, subtitle, 14, network_colors[["header_text"]])
  popViewport()
}

network_standalone <- function(title, subtitle, draw_panel) {
  network_header(title, subtitle)
  pushViewport(viewport(x = .5, y = .455, width = .95, height = .88))
  draw_panel()
  popViewport()
}

export_network <- function(stem, width, height, render, dpi = 200) {
  dir.create(dirname(stem), recursive = TRUE, showWarnings = FALSE)
  svglite(paste0(stem, ".svg"), width = width, height = height, bg = "white")
  tryCatch({ grid.newpage(); render() }, finally = invisible(dev.off()))
  png(paste0(stem, ".png"), width = width, height = height, units = "in", res = dpi,
      bg = "white", type = "cairo")
  tryCatch({ grid.newpage(); render() }, finally = invisible(dev.off()))
}

reference_panel <- function(panel_tag = "B") {
  pushViewport(viewport(xscale = c(0, 100), yscale = c(0, 108)))
  on.exit(popViewport())
  network_box(50, 54, 99.4, 107.2, "white")
  network_label(4, 101.1, paste(panel_tag, "  Redox reactions"), 23, bold = TRUE)
  network_label(4, 95.3, "Enzymes, substrates and electron donors", 13, network_colors[["muted"]])

  section <- function(top, name, color, fill, items) {
    bottom <- top - 5.5 - length(items) * 6.05
    network_box(50, (top + bottom) / 2, 94, top - bottom, fill)
    network_label(5, top - 3.2, name, 14.3, color, TRUE)
    for (i in seq_along(items)) {
      row <- items[[i]]
      y <- top - 8.6 - (i - 1) * 6.05
      network_label(5, y, row[1], 12.8, color, TRUE)
      network_label(21, y, row[2], 12)
      network_arrow(c(54, 59), c(y, y), color)
      network_label(61, y, row[3], 12)
    }
  }
  teal <- network_colors[["teal"]]
  plum <- network_colors[["plum"]]
  navy <- network_colors[["navy"]]
  section(90.4, "Glutathione synthesis and recycling", teal, "#EBF5F1", list(
    c("GCL", "Glu + Cys + ATP", "Gamma-Glu-Cys + ADP + Pi"),
    c("GSS", "Gamma-Glu-Cys + glycine + ATP", "GSH + ADP + Pi"),
    c("GPX1", "H2O2 + 2 GSH", "2 H2O + GSSG"),
    c("GPX4", "Lipid-OOH + 2 GSH", "Lipid-OH + GSSG + H2O"),
    c("GSR", "GSSG + NADPH + H+", "2 GSH + NADP+")
  ))
  section(52.5, "Thioredoxin-dependent peroxide removal", plum, "#F3EDF5", list(
    c("PRDX", "H2O2 + reduced Trx", "2 H2O + oxidised Trx"),
    c("TXNRD", "Oxidised Trx + NADPH + H+", "Reduced Trx + NADP+")
  ))
  section(33.3, "Ascorbate recycling and ROS production", navy, "#EDF4FA", list(
    c("Grx", "Dehydroascorbate + 2 GSH", "Ascorbate + GSSG"),
    c("XO", "Xanthine + O2 + H2O", "Urate + superoxide and/or H2O2")
  ))
  network_label(4, 12.1, "Grx = glutaredoxin. XO reaction is schematic.", 11, network_colors[["muted"]])
  network_label(4, 8.3, "GSTO1 (PDB 3VLN): ascorbate occupies the mutant enzyme's product site.", 10.6, network_colors[["muted"]])
  network_label(4, 4.4, "Reactome R-HSA-3299685 / R-HSA-174403  |  UniProt P36969  |  10.1042/bj3150931",
                9.7, network_colors[["muted"]])
}

if (sys.nframe() == 0L) {
  export_network(file.path(network_dir, "antioxidant_interaction_map_redraw"), 10.6, 10,
                 function() network_standalone("Redox reaction reference", "Peroxide defence and recycling", reference_panel))
}
