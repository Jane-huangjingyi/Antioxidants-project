# Run from the repository root with Rscript.
source("06_manuscript/code/08_render_antioxidant_interaction_map.R")

pair_panel <- function(panel_tag = "C") {
  pushViewport(viewport(xscale = c(0, 100), yscale = c(0, 108)))
  on.exit(popViewport())
  network_box(50, 54, 99.4, 107.2, "white")
  network_label(4, 101.1, paste(panel_tag, "  Observed pair effects"), 23, bold = TRUE)
  network_label(4, 95.3, "Chemical response  /  Cellular response  /  Additivity",
                13, network_colors[["muted"]])

  rows <- list(
    c("Quercetin + ascorbate", "H2O2 oxidation kinetics", "Quercetin oxidises slower; ascorbate faster",
      "Capillary electrophoresis | 10.1002/elps.200410086"),
    c("Quercetin + ascorbate", "Radical reduction", "Quercetin radical repaired; ascorbyl radical forms",
      "Laser-generated radicals in water | 10.1002/chem.202001956"),
    c("Chlorogenic acid + ascorbate", "Quinone reduction", "Ascorbate reduces the preformed chlorogenic acid quinone",
      "Tobacco-leaf polyphenol oxidase model | 10.1042/bj0980567"),
    c("Catechin + quercetin", "Nitrite reaction", "Quercetin limits formation of 6,8-dinitrosocatechin",
      "(+)-Catechin; simulated gastric conditions | 10.1021/jf500860s"),
    c("Catechin + quercetin", "Human platelet model", "PKC/NOX activation and superoxide fall; NO rises",
      "Catechin stereochemistry unresolved | 10.1096/fj.05-5269com"),
    c("Gallic acid + syringic acid", "ORAC; equimolar at 5 uM", "26 +/- 6 vs 34 uM Trolox equivalents (about -24%)",
      "Observed vs additive estimate, Table 5 | 10.3390/antiox11091784"),
    c("Gallic acid + chlorogenic acid", "DPPH; 0.1 mM each in premix", "44.96% scavenging vs 44.03% additive estimate",
      "Methanolic stocks; +0.93 percentage points | 10.3390/molecules171112657"),
    c("Myricetin + ascorbate", "Peroxide stability experiment", "Ascorbate slowed myricetin loss",
      "20% ethanol, 1.5% H2O2 and 0.1% ascorbic acid | 10.1208/s12249-015-0329-6"),
    c("Catechin + ascorbate", "Aqueous stability experiment", "At 10 mM, ascorbate reduced catechin stability",
      "Citrate altered the rate | 10.3136/fstr.16.111")
  )
  types <- c("chemical", "chemical", "chemical", "chemical", "biological", "additivity",
             "additivity", "chemical", "chemical")
  fills <- c(chemical = "#F1F6FC", biological = "#EFF8F4", additivity = "#FBF4E9")
  colors <- c(chemical = network_colors[["navy"]], biological = network_colors[["teal"]],
              additivity = network_colors[["ochre"]])
  stopifnot(length(rows) == length(types))
  for (i in seq_along(rows)) {
    y <- 89 - (i - 1) * 9.3
    row <- rows[[i]]
    type <- types[i]
    network_box(50, y, 94, 8.4, fills[[type]], border = NA)
    network_label(5, y + 2.55, row[1], 13.4, colors[[type]], TRUE)
    network_label(95, y + 2.55, row[2], 10.6, colors[[type]], TRUE, "right")
    network_label(5, y, row[3], 12.9, bold = TRUE)
    network_label(5, y - 2.6, row[4], 9.7, network_colors[["muted"]])
  }
  network_label(4, 7.4, "Platelet DCF oxidation fell with 25 uM catechin + 5 uM quercetin (10.1093/ajcn/72.5.1150).",
                9.8, network_colors[["muted"]])
  network_label(4, 3.6, "All 55 pairs await classification in the project assay.", 11.5, network_colors[["teal"]], TRUE)
}

if (sys.nframe() == 0L) {
  export_network(file.path(network_dir, "antioxidant_pair_mechanism_map"), 10.6, 10,
                 function() network_standalone("Binary combinations", "Literature evidence by assay and comparator", pair_panel))
}
