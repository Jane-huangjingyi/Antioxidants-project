# R loader for the same config/paths.json. Source AFTER defining `root`.
# Usage: root <- ...; source(file.path(root,"00_project/paths.R"))
.cfg <- jsonlite::fromJSON(file.path(root, "config/paths.json"))$result
fig_main <- file.path(root, .cfg$figure$main)
fig_selection <- file.path(root, .cfg$figure$selection)
fig_evidence <- file.path(root, .cfg$figure$evidence)
fig_supp <- file.path(root, .cfg$figure$supplementary)
tab_discovery <- file.path(root, .cfg$table$discovery)
tab_evidence <- file.path(root, .cfg$table$evidence)
tab_selection <- file.path(root, .cfg$table$selection)
tab_manuscript <- file.path(root, .cfg$table$manuscript)
model_dir <- file.path(root, .cfg$model)
doc_dir <- file.path(root, .cfg$document)
qc_dir <- file.path(root, .cfg$qc)
