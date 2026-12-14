# Run from the repository root with Rscript.
# All three panels are rendered from the same code as the standalone figures.
source("06_manuscript/code/12_render_target_evidence_map.R")
source("06_manuscript/code/09_render_pair_mechanism_map.R")

integrated_panel <- function() {
  connections <- sum(lengths(lapply(target_data$map_rows, function(row) row$records)))
  subtitle <- sprintf("%d compounds   /   %d redox target links + %d inflammation links   /   %d binary combinations for screening",
                      length(target_data$compounds), connections, length(recent_targets$context_map_rows),
                      choose(length(target_data$compounds), 2))
  network_header("Dietary antioxidant targets and pair responses", subtitle, 35)

  pushViewport(viewport(x = .5, y = .677, width = .955, height = .45))
  target_panel("A")
  popViewport()
  pushViewport(viewport(x = .253, y = .224, width = .46, height = .427))
  reference_panel("B")
  popViewport()
  pushViewport(viewport(x = .738, y = .224, width = .479, height = .427))
  pair_panel("C")
  popViewport()
}

export_network(file.path(dirname(network_dir), "antioxidant_reaction_network_combined"),
               18.5, 23.5 + .83 * extra_rows, integrated_panel)
