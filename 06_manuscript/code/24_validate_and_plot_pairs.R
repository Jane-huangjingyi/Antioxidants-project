# Independent hypergeometric and Benjamini-Hochberg checks, then a pair overview.
source("06_manuscript/code/08_render_antioxidant_interaction_map.R")
td <- "06_manuscript/result/table/evidence"
read_table <- function(stem, key) {
  d <- read.csv(file.path(td,paste0(stem,".csv")),encoding="UTF-8",stringsAsFactors=FALSE)
  names(d)[1] <- key
  d
}
p <- read_table("Redox_Target_Pathway_Pilot","cohort")
cvg <- read_table("Redox_Target_Pathway_Coverage","cohort")
tested <- subset(cvg,status=="EXPLORATORY_ORA")
n <- 0L
for (i in seq_len(nrow(tested))) {
  row <- tested[i,]
  z <- subset(p,cohort==row$cohort & tax_id==row$tax_id & source==row$source)
  pv <- phyper(z$hit_n-1,z$term_size,row$background_n-z$term_size,row$annotated_n,lower.tail=FALSE)
  q <- p.adjust(pv,method="BH",n=row$tested_terms)
  stopifnot(all(abs(pv-z$p_value)<1e-10), all(abs(q-z$bh_fdr)<1e-10),
            sum(q<=.05 & z$hit_n>=2)==row$fdr_005_and_at_least_2_hits)
  n <- n+length(pv)
}
stopifnot(n==sum(!is.na(p$p_value)),nrow(cvg)==90)
cat(n,"adjusted results verified across",nrow(tested),"families\n")
pairs <- read_table("Pairwise_Mechanism_Evidence","compound_1")
comp <- read_table("Target_Coverage_Audit","compound")$compound
codes <- c("Q","CAT","HT","GEN","HD","MY","PC","CGA","GA","SA","VC")
stopifnot(nrow(pairs)==55,length(comp)==11,!anyDuplicated(pairs[1:2]))
draw <- function(){
  pushViewport(viewport(xscale=c(0,100),yscale=c(0,100)))
  on.exit(popViewport())
  network_box(50,50,99,98,"white")
  network_label(3,94,"A   Pair studies",20,network_colors["navy"],TRUE)
  network_label(27,94,"B   Shared redox dependency",20,network_colors["teal"],TRUE)
  network_label(3,89,"Upper triangle   /   C numbers link to experiments.     Lower triangle   /   Human or mouse gene tested in both compounds.",13,network_colors["muted"])
  xx <- seq(19,69,5)
  yy <- seq(78,13,-6.5)
  for (i in seq_along(comp)) {
    network_label(xx[i],84,codes[i],13,bold=TRUE,align="centre")
    network_label(3,yy[i],comp[i],13,bold=TRUE)
    network_box(xx[i],yy[i],4.7,6,"#E9EFF0",NA)
  }
  for (i in seq_len(nrow(pairs))) {
    a <- match(pairs$compound_1[i],comp)
    b <- match(pairs$compound_2[i],comp)
    k <- pairs$experiment_ids[i]
    d <- pairs$shared_dependency[i]
    stopifnot(a<b,d %in% c("","9606/NFE2L2","10090/Nfe2l2"))
    network_box(xx[b],yy[a],4.7,6,if(nzchar(k)) "#315D8A" else "#F0F5FA",NA)
    network_box(xx[a],yy[b],4.7,6,if(nzchar(d)) "#08746D" else "#EEF6F4",NA)
    if(nzchar(k)){
      ids <- strsplit(k,";",fixed=TRUE)[[1]]
      network_label(xx[b],yy[a],if(length(ids)>1) paste(length(ids),"refs") else k,11,"white",TRUE,"centre")
    }
    if(nzchar(d)) network_label(xx[a],yy[b],if(startsWith(d,"9606")) "H" else "M",14,"white",TRUE,"centre")
  }
  note <- function(y,t,b=FALSE,col=network_colors["ink"])network_label(74,y,t,13,col,b)
  note(81,"Pair evidence",TRUE,network_colors["navy"])
  note(76,"7 pairs with reports")
  note(71,paste(sum(lengths(strsplit(pairs$experiment_ids,";",fixed=TRUE))),"experimental records"))
  note(66,"See the Experiments tab.")
  note(57,"NFE2L2 overlap",TRUE,network_colors["teal"])
  note(52,"H   Human models")
  note(47,"M   Mouse models")
  note(42,"Four shared dependencies")
  note(37,"across separate studies.")
  note(28,"Interpretation",TRUE)
  note(23,"Pale cells mean no match")
  note(18,"in the current inventory.")
  note(13,"No pair is validated here.")
  network_label(3,5,"Shared dependence does not determine synergy. The target aqueous assay has no combination measurements.",13,network_colors["muted"])
}
export_network(file.path(network_dir,"Pairwise_Interaction_Map"),15,10.3,
               function() network_standalone("Antioxidant pairs and shared mediators","11 compounds   /   55 pairs   /   Separate chemical and biological evidence",draw))
