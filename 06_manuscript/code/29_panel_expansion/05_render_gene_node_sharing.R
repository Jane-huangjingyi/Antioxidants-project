# Run at the repository root with Rscript. Dependencies: jsonlite and rsvg.
# Each SVG circle and the matching CSV row represent one (tax_id, gene_id).
if (.Platform$OS.type == "windows") {
  ver <- paste(R.version$major, sub("[.].*$", "", R.version$minor), sep = ".")
  userlib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", ver)
  if (dir.exists(userlib)) .libPaths(c(userlib, .libPaths()))
}
paths <- jsonlite::fromJSON("config/paths.json")$panel_24_v1
src <- file.path(paths$tables, "audit", "all_24")
out <- file.path(paths$figures, "all_24", "06_gene_node_sharing")
read_source <- function(file) {
  read.csv(file.path(src, file), colClasses = "character", na.strings = character(),
           check.names = FALSE, encoding = "UTF-8", stringsAsFactors = FALSE)
}
roles <- read_source("15_gene_roles.csv")
panel <- read_source("09_figure_key.csv")$compound
norm <- function(x) tolower(trimws(x))
stopifnot(!anyDuplicated(norm(panel)), all(norm(roles$compound) %in% norm(panel)))
roles$compound <- panel[match(norm(roles$compound), norm(panel))]
roles$tax_id <- trimws(roles$tax_id)
roles$gene_id <- trimws(roles$gene_id)
mapped <- subset(roles, nzchar(tax_id) & nzchar(gene_id))
species <- c("9606" = "human", "10090" = "mouse", "10116" = "rat",
             "9986" = "rabbit", "9913" = "cattle", "6239" = "C. elegans",
             "224308" = "B. subtilis 168")
stopifnot(all(mapped$tax_id %in% names(species)))

# Include all roles and grades. A compound counts once per node regardless of
# how many papers, roles or measurements support the compound-node link.
collapse <- function(x) paste(sort(unique(x[nzchar(x)]), method = "radix"), collapse = " | ")
grouped <- split(mapped, paste(mapped$tax_id, mapped$gene_id, sep = ":"))
nodes <- do.call(rbind, lapply(grouped, function(x) {
  stopifnot(length(unique(x$symbol)) == 1L)
  n <- length(unique(x$compound))
  data.frame(group = if (n == 1L) "Single" else "Shared",
             compound_count = n, symbol = x$symbol[1], species = unname(species[x$tax_id[1]]),
             tax_id = x$tax_id[1], gene_id = x$gene_id[1], compounds = collapse(x$compound),
             roles = collapse(x$role), grades = collapse(x$grade),
             evidence_ids = collapse(x$evidence_id), dois = collapse(tolower(x$doi)),
             compound_sources = collapse(paste(x$compound, x$evidence_id, tolower(x$doi), sep = " / ")),
             stringsAsFactors = FALSE)
}))
nodes <- nodes[order(nodes$compound_count, nodes$symbol, nodes$tax_id,
                     nodes$gene_id, method = "radix"), ]
total <- nrow(nodes)
single <- sum(nodes$compound_count == 1)
shared <- total - single
freq <- tabulate(nodes$compound_count)
degrees <- 2:length(freq)
few <- sum(freq[2:3])
stopifnot(nrow(mapped) == 229L, total == 136L, single == 106L, shared == 30L,
          sum(nodes$compound_count) == 205L, length(freq) == 9L)
cols <- 17L
idx <- seq_len(total)
nodes <- cbind(dot = idx, grid_row = (idx - 1L) %/% cols + 1L,
               grid_column = (idx - 1L) %% cols + 1L, nodes)
write.csv(nodes, file.path(src, "25_gene_node_sharing.csv"), row.names = FALSE,
          fileEncoding = "UTF-8", na = "")

# Standalone SVG with live text, one group per panel and stable IDs for editing.
# Geometry is expressed in a 1600 x 900 coordinate system. Edit the palette here.
navy <- "#123348"
ink <- "#152F42"
muted <- "#446478"
blue <- "#436FA9"
teal <- "#00796F"
rule <- "#D6E4E9"
font <- "Arial, Helvetica, sans-serif"
xml <- function(s) {
  s <- gsub("&", "&amp;", s, fixed = TRUE)
  s <- gsub("<", "&lt;", s, fixed = TRUE)
  gsub(">", "&gt;", s, fixed = TRUE)
}
parts <- character()
emit <- function(fmt, ...) parts <<- c(parts, sprintf(fmt, ...))
box <- function(x, y, w, h, fill, radius = 0) {
  emit('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s"/>',
       x, y, w, h, radius, fill)
}
label <- function(x, y, s, size = 24, color = ink, bold = FALSE, align = "start",
                  italic = FALSE) {
  emit(paste0('<text x="%g" y="%g" font-size="%g" font-weight="%d" fill="%s" ',
              'text-anchor="%s" font-style="%s">%s</text>'),
       x, y, size, if (bold) 700 else 400, color, align,
       if (italic) "italic" else "normal", xml(s))
}
start <- function(id) emit('<g id="%s">', id)
end <- function() emit("</g>")
pct <- function(n) sprintf("%.1f%%", 100 * n / total)
emit('<?xml version="1.0" encoding="UTF-8"?>')
emit(paste0('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" ',
            'viewBox="0 0 1600 900" font-family="%s" role="img">'), font)
emit('<title>Gene sharing across the dietary antioxidant panel</title>')
emit('<desc>%d nodes were linked to one compound and %d to multiple compounds. Each species is counted separately.</desc>', single, shared)
box(0, 0, 1600, 900, "#FFFFFF")
start("headline")
box(0, 0, 1600, 144, navy)
label(58, 67, sprintf("%d of %d gene nodes were shared across compounds", shared, total),
      50, "#FFFFFF", TRUE)
label(60, 114, sprintf("Mapped evidence covered %d of %d dietary antioxidants across %d species.",
      length(unique(mapped$compound)), length(panel), length(unique(mapped$tax_id))), 28, "#D2E8F1")
end()

box(768, 180, 2, 525, rule)
start("gene-inventory")
label(58, 208, "A", 37, blue, TRUE)
label(107, 208, "All mapped gene nodes", 34, ink, TRUE)
label(60, 249, "Each dot represents one Gene ID in one species.", 25, muted)
start("node-grid")
for (i in idx) {
  node <- nodes[i, ]
  title <- sprintf("%s (%s) | Gene ID %s | %d %s | %s", node$symbol, node$species,
                   node$gene_id, node$compound_count, if (node$compound_count == 1) "compound" else "compounds",
                   node$compounds)
  emit(paste0('<circle id="gene-%s-%s" data-compounds="%d" cx="%d" cy="%d" r="14" ',
              'fill="%s"><title>%s</title></circle>'), node$tax_id, node$gene_id,
       node$compound_count, 81 + 38 * (node$grid_column - 1), 299 + 37 * (node$grid_row - 1),
       if (node$group == "Single") blue else teal, xml(title))
}
end()
key <- function(x, n, caption, color) {
  box(x, 605, 6, 89, color, 3)
  label(x + 21, 652, n, 58, color, TRUE)
  label(x + if (n >= 100) 135 else 104, 650, pct(n), 32, color, TRUE)
  label(x + 22, 691, caption, 26, ink, TRUE)
}
key(62, single, "One compound", blue)
key(381, shared, "Two or more compounds", teal)
end()

start("shared-node-frequencies")
label(817, 208, "B", 37, teal, TRUE)
label(865, 208, "How widely were genes shared?", 34, ink, TRUE)
label(818, 249, sprintf("%d of %d (%.0f%%) were linked to two or three compounds.",
                       few, shared, 100 * few / shared), 25, muted)
label(882, 305, "Compounds", 22, muted, TRUE, "middle")
label(985, 305, "Shared nodes", 22, muted, TRUE)
label(1307, 305, "Example", 22, muted, TRUE)
label(1418, 305, "Species", 22, muted, TRUE)
box(818, 320, 723, 2, rule)
# Examples are illustrative, selected by ID from the matching row of the histogram.
examples <- c("2" = "9606:6648", "3" = "9606:1728", "5" = "9606:2879",
              "6" = "9606:3162", "8" = "9606:4780", "9" = "10090:18024")
for (d in degrees) {
  y <- 352 + 47 * (d - 2)
  k <- freq[d]
  w <- 246 * k / max(freq[degrees])
  start(paste0("degree-", d))
  label(882, y + 9, d, 26, ink, TRUE, "middle")
  if (k > 0) {
    box(985, y - 12, w, 24, teal, 3)
    example <- nodes[examples[as.character(d)], ]
    stopifnot(example$compound_count == d)
    label(1307, y + 8, example$symbol, 23, ink, TRUE, italic = TRUE)
    label(1418, y + 8, example$species, 23, muted)
  } else {
    box(1307, y, 19, 2, muted)
  }
  label(998 + w, y + 9, k, 26, if (k) teal else muted, TRUE)
  end()
}
end()

start("interpretation")
top <- nodes[order(-nodes$compound_count, nodes$species, method = "radix")[1:3], ]
stopifnot(all(toupper(top$symbol) == "NFE2L2"))
box(50, 737, 1500, 78, "#E7F5F1", 12)
label(76, 786, "Most widely shared", 27, teal, TRUE)
for (i in 1:3) {
  x <- 367 + (i - 1) * 395
  box(x, 758, 2, 36, "#AFD8CF")
  label(x + 21, 786, top$symbol[i], 25, ink, TRUE, italic = TRUE)
  label(x + 136, 786, sprintf("(%s), %d compounds", top$species[i], top$compound_count[i]), 23, ink)
}
label(60, 865, "Links include measured responses and provisional leads. Sharing alone does not establish direct binding or synergy.", 23, muted)
end()
emit("</svg>")
writeLines(parts, paste0(out, ".svg"), useBytes = TRUE)
invisible(rsvg::rsvg_png(paste0(out, ".svg"), file = paste0(out, ".png"),
                        width = 4000, height = 2250))
message(sprintf("%d of %d rows mapped, %d distinct links, %d single and %d shared nodes.",
                nrow(mapped), nrow(roles), sum(nodes$compound_count), single, shared))
