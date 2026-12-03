# From the repository root: Rscript 06_manuscript/code/09_render_pair_mechanism_map.R
library(grid)
.libPaths(c("04_05_experimental_validation/local_library", .libPaths()))
library(svglite)

ink <- "#243542"
muted <- "#516574"
blue <- "#436D96"
teal <- "#24776C"
plum <- "#795482"
rust <- "#A3543F"
gray <- "#889CA7"
white <- "#FCFDFD"
u <- function(x) unit(x, "native")
label <- function(x, y, s, size = 11, color = ink, bold = FALSE, align = "centre") {
  grid.text(s, u(x), u(y), just = align,
            gp = gpar(col = color, fontsize = size, fontface = if (bold) "bold" else "plain"))
}
box <- function(x, y, s, col, fill, size = 10, width = NULL) {
  g <- textGrob(s, gp = gpar(fontsize = size, fontface = "bold"))
  grid.roundrect(u(x), u(y), if (is.null(width)) grobWidth(g) + unit(5, "mm") else u(width),
                 grobHeight(g) + unit(4, "mm"), r = unit(1.6, "mm"),
                 gp = gpar(col = col, fill = fill))
  label(x, y, s, size, bold = TRUE)
}
line <- function(x, y, col, type = 1, tip = TRUE, width = 1.8) {
  grid.lines(u(x), u(y), arrow = if (tip) arrow(length = unit(2.2, "mm"), type = "closed"),
             gp = gpar(col = col, fill = col, lwd = width, lty = type))
}
region <- function(x, y, w, h, color, fill) {
  grid.roundrect(u(x), u(y), u(w), u(h), r = unit(3, "mm"),
                 gp = gpar(col = color, fill = fill, lty = 2, lwd = 1.25))
}

profiles <- read.csv("06_manuscript/result/table/evidence/candidate_evidence_profiles.csv", encoding = "UTF-8")
matrix <- read.csv("06_manuscript/result/table/evidence/07_pathway_framework_matrix.csv", encoding = "UTF-8")
names <- c("p-Coumaric acid", "Genistein", "Hesperidin", "Hesperetin", "Myricetin", "Catechin",
           "Quercetin", "L-Ascorbic acid", "Chlorogenic acid", "Gallic acid", "Syringic acid")
ids <- sprintf("AFF-%04d", c(71, 52, 36, 31, 11, 1, 9, 104, 76, 60, 64))
cids <- profiles$pubchem_cid[match(ids, profiles$candidate_id)]
entry <- c("U1", "U1", "U1", "U5", "U3", "U3", "U1", "U7", "U1", "U5", "U2")
target <- c(15, 17, 19, 33, 23, 25, 21, 54, 27, 35, 40)
levels <- c(87, 86, 85, 84, 83, 82, 81, 80, 79, 78, 77)
stopifnot(!anyNA(cids), all(paste(ids, entry) %in%
                              with(subset(matrix, solid_included == "YES"), paste(candidate_id, pathway_code))))

draw <- function() {
  grid.newpage()
  grid.rect(gp = gpar(fill = white, col = NA))
  pushViewport(viewport(xscale = c(0, 110), yscale = c(0, 106)))
  label(3, 101.5, "Where dietary antioxidants meet", 26, bold = TRUE, align = "left")
  label(3, 97, "Shared biological entry points and experimentally observed pair effects", 12, muted, align = "left")
  xs <- seq(6, 104, length.out = 11)

  region(25, 43, 44, 61, "#9EBAD3", "#F2F7FC")
  region(77, 43, 58, 61, "#8CB8AA", "#F1F8F4")
  label(5, 70.2, "BIOLOGICAL MODELS", 12, blue, TRUE, "left")
  label(50, 70.2, "CELL-FREE MIXTURE MODELS", 12, teal, TRUE, "left")

  # Evidence connectors stop at measured or functionally implicated nodes.
  for (i in seq_along(xs)) {
    line(c(xs[i], xs[i], target[i], target[i]), c(90, levels[i], levels[i], 74),
         if (i %in% c(7, 9)) blue else gray, if (i %in% c(7, 9)) 2 else 3,
         tip = FALSE, width = 0.95)
  }
  for (i in seq_along(xs)) box(xs[i], 92, paste0(names[i], "\nCID ", cids[i]), "#A9BCCB", "#EBF3F8", 8.7, 9.5)

  # The biological association tap at x=54 is brought into the DHA branch separately.
  line(c(54, 54, 46, 46, 42), c(74, 74.7, 74.7, 25, 25), gray, 3, tip = FALSE, width = .95)
  line(c(15, 15, 27, 27), c(74, 66, 66, 74), blue, tip = FALSE)
  line(c(17, 17), c(74, 66), gray, 3, tip = FALSE)
  line(c(19, 19), c(74, 66), gray, 3, tip = FALSE)
  line(c(21, 21), c(74, 66), blue, 2, tip = FALSE)
  line(c(23, 23, 22, 22), c(74, 67.5, 67.5, 53), gray, 3, tip = FALSE, width = .95)
  line(c(25, 25), c(74, 53), gray, 3, tip = FALSE, width = .95)
  line(c(33, 33), c(74, 56), gray, 3, tip = FALSE, width = .95)
  line(c(35, 35), c(74, 56), gray, 3, tip = FALSE, width = .95)
  line(c(40, 40, 34, 34), c(74, 39, 39, 34), gray, 3, tip = FALSE, width = .95)
  box(19, 64, "NRF2 / ARE", blue, "#E1EDF7")
  line(c(19,19), c(62.3,56), blue)
  label(18.4, 59.5, "GCLC / GCLM", 9, blue, align = "right")
  box(20, 54, "GSH synthesis / pool", blue, "#E1EDF7")
  box(36, 54, "Thioredoxin pool", blue, "#E1EDF7")
  line(c(18,18), c(52.3,45.5), blue)
  line(c(36,36), c(52.3,45.5), blue)
  label(18, 43.5, "GPX1", 10, rust, TRUE)
  label(36, 43.5, "PRDX", 10, rust, TRUE)
  line(c(18,18,23,23), c(42,39,39,36.4), blue)
  line(c(36,36,29,29), c(42,39,39,36.4), blue)
  box(26, 34, "Peroxide detoxification\nH2O2 reduced to water", blue, "#E1EDF7")
  label(12, 48, "2 GSH -> GSSG", 8.7, blue)
  label(40, 48, "Trx red. -> ox.", 8.7, blue)
  label(25, 30.2, "GSR / TXNRD recycle electron donors using NADPH", 8.4, muted)
  box(35, 25, "DHA -> ascorbate", blue, "#E1EDF7")
  label(35, 21.8, "Glutaredoxin | 2 GSH -> GSSG", 8.5, rust, TRUE)
  label(5, 16.8, "Pathway convergence suggests shared nodes to test.", 8.7, muted, align = "left")

  # Candidate-linked pair branches use independent routes and assay contexts.
  line(c(xs[6], xs[6], 52, 52), c(90, 76, 76, 51), plum, width = 1.45)
  line(c(xs[7], xs[7], 57), c(90, 85, 85), plum, tip = FALSE, width = 1.45)
  line(c(57,57), c(85, 51), plum, width = 1.45)
  line(c(xs[7], xs[7], 70), c(90, 84, 84), plum, tip = FALSE)
  line(c(70,70), c(84, 65.8), plum)
  line(c(xs[8], xs[8], 74, 74), c(90, 87, 87, 65.8), plum)
  line(c(xs[8], xs[8], 84.5, 84.5), c(90, 85, 85, 46.3), teal)
  line(c(xs[9], xs[9], 93, 93), c(90, 82, 82, 65.8), teal)
  line(c(xs[10],xs[10],101,101), c(90, 81,81,51), rust, width = 1.5)
  line(c(xs[11],xs[11]), c(90,51), rust, width = 1.5)
  box(72, 64, "Quercetin + ascorbate", plum, "#EBE2F0")
  box(91, 64, "Chlorogenic acid", teal, "#DBEFE6")
  line(c(72,72), c(62.2,56.5), plum)
  line(c(91,91), c(62.2,56.5), teal)
  label(70, 59.5, "H2O2", 9, plum, align = "right")
  label(92.4, 59.7, "Polyphenol oxidase", 8.7, rust, TRUE, "left")
  box(72, 54.8, "Quercetin oxidises slower\nAscorbate oxidises faster", plum, "#EBE2F0", 9.3)
  box(91, 54.8, "Chlorogenic acid quinone", teal, "#DBEFE6", 9.3)
  line(c(94,94), c(53.2,46.3), teal)
  label(72, 50.8, "[1] Rate shift", 8.7, plum, TRUE)
  box(90, 44.6, "Ascorbate reduces preformed quinone", teal, "#DBEFE6", 9)
  line(c(90,90), c(43,38.2), teal)
  box(90, 36.6, "Chlorogenic acid regenerated [2]", teal, "#DBEFE6", 9)
  box(55, 49, "Catechin + quercetin", plum, "#EBE2F0", 9)
  line(c(55,55), c(47.4,42.2), plum, 2)
  label(56, 45.4, "Nitrous acid", 8.4, plum, align = "left")
  box(56, 40.4, "Less 6,8-dinitrosocatechin forms [3]", plum, "#EBE2F0", 8.4)
  box(102, 49, "Gallic + syringic acid", rust, "#F6E8DD", 8.6)
  line(c(102,102), c(47.4,28.8), rust, 2)
  box(98, 27, "Below additive ORAC [4]\n1:1; about 24% lower", rust, "#F6E8DD", 9)
  line(c(67,65,65,72,72), c(64,64,43,43,39.5), plum)
  box(72, 37.8, "Ascorbate repairs\nquercetin radical [5]", plum, "#EBE2F0", 9)
  label(72, 33.7, "Separate laser-generated radical assay", 8.2, muted)
  label(50, 17, "Target aqueous assay: combination effects across 55 pairs remain to be established.", 8.8, muted, align = "left")

  label(3, 9.7, "Biological links: blue dashed = functional evidence; grey dotted = pathway-level readout. Chemical dashed = decreased product or assay response.", 9.2, muted, align = "left")
  label(3, 6.5, "[1] 10.1002/elps.200410086   [2] 10.1042/bj0980567   [3] 10.1021/jf500860s   [4] 10.3390/antiox11091784   [5] 10.1002/chem.202001956", 8.7, muted, align = "left")
  label(3, 3.2, "Reference chemistry: Reactome R-HSA-3299685 and R-HSA-174403; DHA reduction: 10.1042/bj3150931. Candidate evidence: project matrix at 0e62a35.", 8.5, muted, align = "left")
  popViewport()
}

dir <- "06_manuscript/result/figure/previews/reaction_network"
dir.create(dir, recursive = TRUE, showWarnings = FALSE)
out <- file.path(dir, "antioxidant_pair_mechanism_map")
svglite(paste0(out, ".svg"), width = 20, height = 15, bg = white)
draw()
invisible(dev.off())
png(paste0(out, ".png"), width = 20, height = 15, units = "in", res = 200, type = "cairo", bg = white)
draw()
invisible(dev.off())
