# Run from the repository root. All labels and geometry are native R grid objects.
source("06_manuscript/code/08_render_antioxidant_interaction_map.R")
paths <- jsonlite::fromJSON("config/paths.json")$panel_24_v1
master <- file.path(paths$tables, "audit", "all_24")
navy <- "#102F44"; ink <- "#193449"; subcol <- "#4A6578"; light <- "#EFF5F6"
green <- "#006F65"; blue <- "#305F9D"; amber <- "#9B5914"; plum <- "#704B90"; red <- "#A13C31"
pale <- "#C4E4E4"; white <- "#FFFFFF"
cc <- c(Original=green,Added=blue)
grade <- c("Functional"="#0B5860","Body readout"="#56A99F","Cell / assay"="#7C74A7","Abstract"="#E7B461","On hold"="#CD735B","Unassigned"="#DFE8EB")
pathnames <- c("NRF2 / ARE","ROS detoxification","GSH recycling","Oxidative stress","Thioredoxin","Lipid oxidation","Ascorbate","Vascular NOX","NF-kB / TLR4","PI3K / AKT","MAPK","HIF-1","PGC-1 alpha","CFTR transport","AMPK","FoxO","Apoptosis","Autophagy","NLRP3","ER stress")
short <- c("Q","MY","K","CT","EC","EGC","HT","NG","HD","GEN","DE","GLY","DZ","CGA","PC","CA","FA","GA","SA","PCA","GSH","CAR","ANS","VC")
readfile <- function(p)read.csv(p,encoding="UTF-8",check.names=FALSE,stringsAsFactors=FALSE)
key <- readfile(file.path(master,"09_figure_key.csv"))
stopifnot(nrow(key)==24)
abbr <- setNames(short,key$compound)
u <- function(x)unit(x,"native")
box <- function(x,y,w,h,col)grid.rect(u(x+w/2),u(y+h/2),unit(w/W,"npc"),unit(h/H,"npc"),gp=gpar(fill=col,col=NA))
disc <- function(x,y,r,col)grid.circle(u(x),u(y),unit(r,"pt"),gp=gpar(fill=col,col=NA))
txt <- function(x,y,v,s=15,col=ink,b=FALSE,j="left",lim=Inf){
  gp <- gpar(fontfamily="sans",fontsize=s,col=col,fontface=if(b)"bold" else "plain")
  if(is.finite(lim)){
    size <- convertWidth(grobWidth(textGrob(v,gp=gp)),"in",valueOnly=TRUE)*72
    if(size>lim)gp$fontsize <- s*lim/size
  }
  grid.text(v,u(x),u(y),just=c(j,"centre"),gp=gp)
}
seg <- function(x1,y1,x2,y2,col="#D6E4E8",w=1)grid.lines(u(c(x1,x2)),u(c(y1,y2)),gp=gpar(col=col,lwd=w,lineend="round"))
start <- function(title,caption,tag){
  pushViewport(viewport(xscale=c(0,W),yscale=c(H,0)))
  box(0,0,W,H,white);box(0,0,W,107,navy)
  txt(31,37,title,30,white,TRUE);txt(32,79,caption,16,pale)
  txt(W-30,36,tag,15,pale,TRUE,"right")
  txt(W-30,78,if(n==24)"ORIGINAL 12   /   ADDED 12" else "ADDED 12",15,white,TRUE,"right")
}
savefig <- function(f,width,height,fn){
  W <<- width; H <<- height
  export_network(file.path(folder,f),W/72,H/72,fn,dpi=168)
}
overview <- function(){
  start("Dietary antioxidants across 20 pathways",
      "Each row links a compound to one reported response. The matrix at right shows the strongest mapped evidence per pathway.","01    /    EVIDENCE ATLAS")
  on.exit(popViewport())
  for(k in if(n==24)1:2 else 2){
    col <- c(green,blue)[k];disc(37+155*(k-1),133,6,col)
    txt(50+155*(k-1),133,c("Original panel","Added panel")[k],14,col,TRUE)
  }
  for(q in 1:6){xx <- 418+(q-1)*167;box(xx,125,16,16,grade[q]);txt(xx+23,133,names(grade)[q],14,ink,TRUE)}
  box(24,157,W-48,41,light)
  for(j in 1:5)txt(c(38,239,303,487,826)[j],177,c("Compound","Rank","Node / readout","Reported response","Source key")[j],14,navy,TRUE)
  X <- 1008+(0:19)*22.5
  for(j in 1:20)txt(X[j],177,j,13,subcol,TRUE,"centre")
  for(i in 1:n){
    z <- a[i,]; y <- 220+(i-1)*43
    if(i%%2==0)box(24,y-21,W-48,42,"#F5F8F9")
    if(i>1 && z$family!=a$family[i-1])seg(24,y-21,W-24,y-21)
    col <- cc[z$cohort]
    box(24,y-14,5,28,col)
    txt(38,y,z$compound,16,col,TRUE,lim=190)
    if(is.na(z$rank))seg(249,y,261,y,subcol,2) else txt(255,y,z$rank,16,ink,TRUE,"centre")
    txt(303,y,z$feature,15.5,ink,TRUE,lim=175)
    txt(487,y-9,z$effect,15,ink,TRUE,lim=330)
    txt(487,y+10,z$process,13.5,subcol,lim=330)
    txt(826,y-9,z$ref,14,subcol,TRUE,lim=159)
    txt(826,y+10,z$tag,13,if(z$tag=="Adverse")red else subcol,lim=159)
    for(j in 1:20){
      state <- states[i,j]
      if(state==6)disc(X[j],y,3.1,grade[6]) else {
        box(X[j]-9,y-10,18,20,grade[state])
        if(state==1)disc(X[j],y,2.6,white)
      }
    }
  }
  yy <- 208+n*43
  box(24,yy,W-48,155,light)
  for(j in 1:20){
    x <- 40+((j-1)%/%4)*283;y <- yy+24+((j-1)%%4)*35
    txt(x,y,paste0("U",j),14,blue,TRUE)
    txt(x+43,y,pathnames[j],15,ink,lim=230)
  }
  txt(31,yy+184,"Rank refers to the 51-compound ORAC-FL model. A dash indicates no estimate. Cell colour describes evidence scope, not effect direction.",15,ink,TRUE)
  txt(31,yy+212,"Functional evidence refers to the tested endpoint. Source keys resolve to a DOI and study location in the workbook. An unassigned cell does not imply no effect.",14,subcol)
}
ranking <- function(){
  start("Chemical capacity and rank stability",sprintf("%d observations from %d DOI reports cover %d of %d compounds. Positions refer to the full model of 51 compounds.",nrow(obs),length(unique(obs$doi)),sum(!is.na(p$rank)),n),"02    /    MODEL")
  on.exit(popViewport())
  box(26,126,W-52,55,light)
  txt(42,153,"Comparable ORAC-FL data",16,navy,TRUE)
  for(x in c(284,614,949))arrowline(x,153,x+18,blue)
  txt(313,153,"log capacity with protocol terms",16,blue,TRUE)
  txt(643,153,"reliability weights and shrinkage",16,blue,TRUE)
  txt(978,153,"fitted capacity and rank",16,green,TRUE)
  q <- p[order(p$rank,p$compound,na.last=TRUE),]
  X <- function(v)384+(v-1)*9.2
  for(k in 1:6)txt(c(34,232,313,878,1048,1202)[k],212,c("Compound","Fit","DOIs","Stability","Water review","Group")[k],15,ink,TRUE)
  for(j in c(1,10,20,30,40,51)){
    seg(X(j),232,X(j),232+35*n)
    txt(X(j),212,j,14,subcol,TRUE,"centre")
  }
  for(i in 1:n){
    z <- q[i,];y <- 249+(i-1)*35
    col <- switch(z$model_status,"Stable"=green,"Shift >10"=amber,"Rank lost"=red,subcol)
    g <- a$cohort[match(z$compound,a$compound)]
    txt(34,y,z$compound,15.5,cc[g],TRUE,lim=186)
    if(!is.na(z$rank)){
      txt(234,y,sprintf("%.2f",z$fit),15,ink,TRUE)
      txt(330,y,z$reports,15,ink,FALSE,"centre")
      if(z$model_status!="Rank lost")seg(X(z$best),y,X(z$worst),y,col,3.3)
      disc(X(z$rank),y,11.8,col);txt(X(z$rank),y,z$rank,13,white,TRUE,"centre")
    } else txt(384,y,"No comparable model estimate",14,subcol)
    txt(878,y,z$model_status,15,col,TRUE)
    txt(1048,y,z$route,15,if(z$route=="Reserve")red else ink)
    txt(1202,y,g,14,cc[g],TRUE)
    seg(30,y+17,W-30,y+17,"#E2EBEE",.8)
  }
  yy <- 254+n*35
  txt(32,yy,"Fit in mol Trolox equivalents per mol. Lines span tested model and deletion scenarios. Rank lost indicates at least one failed estimate.",14,ink,TRUE)
  txt(32,yy+29,"The original rule permits a maximum shift of 10 places. Additions extend chemical coverage. Water review identifies the next feasibility check.",14,subcol)
}
pairs_map <- function(){
  start("Pair evidence and pathway overlap",sprintf("%d distinct pairs    /    %d pairs with a study context    /    No target-buffer mixture results",nrow(pr),sum(pr$source_count>0)),"03    /    COMBINATIONS")
  on.exit(popViewport())
  d <- 34;xs <- 233+(0:(n-1))*d;ys <- 184+(0:(n-1))*d
  for(i in 1:n){
    txt(30,ys[i],a$compound[i],16,cc[a$cohort[i]],TRUE,lim=173)
    txt(xs[i],143,abbr[a$compound[i]],13,cc[a$cohort[i]],TRUE,"centre",31)
    box(xs[i]-16,ys[i]-16,32,32,"#F5F7F9")
  }
  ramp <- colorRampPalette(c("#E3F2EF","#74BCAE","#00695F"))(101)
  for(k in 1:nrow(pr)){
    z <- pr[k,];i <- match(z$a,a$compound);j <- match(z$b,a$compound);stopifnot(i<j)
    x <- xs[j];y <- ys[i]
    box(x-16,y-16,32,32,if(z$source_count>0)if(z$held_rows>0)"#F5CABF" else "#BDD6F5" else "#EDF2F4")
    if(z$source_count>0)txt(x,y,if(z$held_rows>0)"!" else z$source_count,15,if(z$held_rows>0)red else blue,TRUE,"centre")
    x <- xs[i];y <- ys[j];val <- round(100*z$jaccard)
    if(is.na(val)){
      box(x-16,y-16,32,32,"#F5F7F9");seg(x-4,y,x+4,y,"#8DA3AF",1.8)
    } else {
      box(x-16,y-16,32,32,ramp[1+val]);txt(x,y,val,13.5,if(val>55)white else navy,TRUE,"centre")
    }
  }
  x <- tail(xs,1)+46
  txt(x,145,"Above the diagonal",17,blue,TRUE)
  box(x,172,27,26,"#BDD6F5");txt(x+13,185,"1",15,blue,TRUE,"centre")
  txt(x+35,185,"DOI count for this pair",15)
  box(x,207,27,26,"#F5CABF");txt(x+13,220,"!",15,red,TRUE,"centre")
  txt(x+35,220,"Arithmetic on hold",15)
  txt(x,255,"Blank cells lack a linked study.",14,subcol)
  txt(x,316,"Below the diagonal",17,green,TRUE)
  txt(x,351,"Jaccard overlap (%)",15,ink,TRUE)
  for(k in 0:100)box(x+2.32*k,373,2.5,15,ramp[k+1])
  for(k in c(0,50,100))txt(x+2.32*k,406,k,13,subcol,TRUE,"centre")
  txt(x,446,"Only eligible U cells enter.",14,subcol)
  txt(x,472,"A dash marks an empty set.",14,subcol)
  if(n==24){
    txt(x,551,"Reading a pair",17,navy,TRUE)
    txt(x,588,"Q  +  VC",16,blue,TRUE)
    txt(x,618,"Oxidation rates changed",15)
    txt(x,642,"in opposite directions.",15)
    txt(x,677,"C01   /   peroxide model",14,subcol)
    txt(x,737,"CAR  +  ANS",16,blue,TRUE)
    txt(x,768,"Two human combination",15)
    txt(x,792,"studies, no synergy test.",15)
    txt(x,827,"PEP1   /   PEP2",14,subcol)
  }
  txt(30,H-51,"Shared pathways alone cannot predict synergy or antagonism.",16,navy,TRUE)
  txt(30,H-22,"CAR + ANS marks co-administration only. See Pair sources and Mixtures for study details.",14,subcol)
}
arrowline <- function(x,y,end,col)grid.lines(u(c(x,end)),u(c(y,y)),arrow=grid::arrow(length=unit(6,"pt"),type="closed"),gp=gpar(col=col,fill=col,lwd=1.8))
mechanisms <- function(){
  start("From compound to measured response","Each horizontal path describes one experiment. Arrows follow the evidence from intervention to endpoint.","04    /    TARGETS")
  on.exit(popViewport())
  for(j in 1:5)txt(c(35,290,565,880,1275)[j],138,c("Compound","Molecular focus","Experimental setting","Observed result","Source key")[j],15,navy,TRUE)
  # The same compound can have different roles across models. Route order is independent of model rank.
  groups <- list(
    c("M11","M12","M01","V02","V05","GCL-CAT","SIRT-HT","HSPA-HD-F"),
    c("M06","M07","M08","M09","M10","M13","M15","M16","M05","V10","M17"),
    c("XO-Q-D","DAF-MYR","GEN-ER-SPR","ENO-CGA","CTSB-PC-B-2026","DUSP1-GA-2026-F","AR-SA-2012-E","GSTO-VC"))
  extras <- data.frame(ref=c("M12","V05","M07","M09"),
    feature=c("KEAP1 / p62 / NRF2","AKT / GSK3 / NRF2","Parkin","JNK / AP-1"),
    process=c("H9c2 cells under peroxide stress","Concanavalin A in mice","Prkn knockout in diabetic mice","Peroxide in lung fibroblasts"),
    effect=c("KEAP1 loss and nuclear NRF2 increase","Lower DHE signal and MDA","Less benefit for wound repair","ROS, JNK response and apoptosis fell"),
    tag=c("Readout","Readout","Repair mediator","Abstract"))
  look <- rbind(a[,names(extras)],extras)
  stopifnot(all(a$ref %in% unlist(groups)) || all(setdiff(a$ref,unlist(groups))=="V06"))
  groups[[2]] <- append(groups[[2]],"V06",after=4)
  y <- 161
  for(g in seq_along(groups)){
    co <- c(green,blue,plum)[g]
    refs <- intersect(groups[[g]],look$ref)
    if(!length(refs))next
    box(24,y,W-48,35,c("#DCF1EB","#E5EFFB","#F1EAF6")[g])
    txt(36,y+17,c("NRF2 signaling and lipid protection","Stress, transport and functional responses","Additional protein and enzyme evidence")[g],16,co,TRUE)
    y <- y+60
    for(r in refs){
      t <- look[match(r,look$ref),];z <- target[match(r,target$ref),]
      stopifnot(!is.na(z$compound))
      box(30,y-15,203,30,c("#E9F6F2","#EFF4FC","#F6F2FA")[g])
      txt(41,y,z$compound,16,co,TRUE,lim=184);arrowline(239,y,271,co)
      txt(290,y,t$feature,16,"#813536",TRUE,lim=206)
      arrowline(506,y,541,co)
      txt(565,y,t$process,15,ink,lim=252)
      arrowline(826,y,858,co)
      txt(880,y,t$effect,15,ink,TRUE,lim=370)
      txt(1275,y-8,r,13,co,TRUE,lim=161);txt(1275,y+9,t$tag,12.6,subcol)
      seg(29,y+21,W-30,y+21,"#E6EBED")
      y <- y+44
    }
    y <- y-10
  }
  box(24,y+3,W-48,69,light)
  txt(38,y+23,"Separate studies can converge on a node without demonstrating a combination effect. Response direction applies to the indicated model.",15,navy,TRUE)
  txt(38,y+51,"Find each key under Mechanisms for the original DOI, comparator and figure location. Binding, pathway dependence and biomarker changes have distinct meanings.",14,subcol)
}
enrich <- function(){
  start("Pathway enrichment and evidence scope","Species-specific tests use annotated backgrounds. Displayed counts require at least two hits and BH q at most 0.05.","05    /    GO AND KEGG")
  on.exit(popViewport())
  channels <- c("GO_BP","GO_MF","GO_CC","KEGG","Reactome")
  cohorts <- if(n==24)c("All 24 dependencies","Add abstract leads","Protective sensitivity","Added 12 dependencies","Added 12 measured nodes") else c("Added 12 dependencies","Added 12 measured nodes")
  view <- unique(en[en$cohort %in% cohorts,c("cohort","species","input_n")])
  box(24,132,W-48,44,light)
  for(i in 1:8)txt(c(38,340,556,695,811,927,1043,1159)[i],154,c("Evidence set","Organism","Genes","GO BP","GO MF","GO CC","KEGG","Reactome")[i],16,ink,TRUE,if(i<3)"left" else "centre")
  for(i in seq_len(nrow(view))){
    row <- view[i,];Y <- 206+(i-1)*46
    z <- en[en$species==row$species & en$cohort==row$cohort,]
    co <- if(row$cohort=="Added 12 measured nodes")blue else green
    txt(38,Y,row$cohort,16,co,TRUE);txt(340,Y,row$species,16);txt(556,Y,row$input_n,16,ink,TRUE,"centre")
    for(j in 1:5){
      x <- 695+(j-1)*116
      val <- z[z$source==channels[j],]
      lab <- if(!nrow(val))"n/a" else if(val$tested_terms==0)"sparse" else val$supported
      yes <- nrow(val)>0 && val$supported>0
      box(x-51,Y-18,102,36,if(yes)co else light)
      txt(x,Y,lab,15,if(yes)white else subcol,yes,"centre")
    }
  }
  y <- 191+nrow(view)*46
  txt(33,y+11,"Sparse sets have too few annotated genes to test. Reactome was evaluated for human genes only.",15,subcol)
  box(24,y+41,W-48,166,light)
  if(n==24){
    z <- terms[terms$term_id=="hsa04010",]
    q <- as.numeric(z$bh_fdr[match(cohorts[1:3],z$cohort)])
    txt(42,y+69,"Human MAPK signaling    /    hsa04010",19,navy,TRUE)
    txt(42,y+108,"DUSP1, EGFR, HSPA1L and HSPB1 overlap the pathway.",15,ink,TRUE)
    txt(42,y+139,"The q-value crosses 0.05 under both sensitivity analyses.",15)
    txt(42,y+170,"Retained in 9 of 13 DOI omissions and 4 of 8 gene omissions.",15)
    for(i in 1:3){
      yy <- y+81+(i-1)*44
      txt(625,yy,cohorts[i],15,ink,TRUE)
      seg(846,yy,846+q[i]*1510,yy,if(i==1)green else amber,9)
      txt(1126,yy,sprintf("q = %.4f",q[i]),15,navy,TRUE)
    }
    seg(921.5,y+55,921.5,y+196,navy,1.6)
  }else{
    txt(44,y+80,"One human dependency in the additions",19,navy,TRUE)
    txt(44,y+119,"Kaempferol protection in AC16 cells weakened after NFE2L2 knockdown (M01). This set cannot support a stand-alone enrichment test.",15)
    txt(44,y+160,"The measured-node analysis also includes expression changes and abstract leads. It serves as a separate hypothesis screen.",15)
  }
}
for(mode in c("added_12","all_24")){
  folder <- file.path(paths$figures, mode)
  a <- if(mode=="all_24")key else key[key$cohort=="Added",]
  n <- nrow(a)
  getdata <- function(f){
    x <- readfile(file.path(master,paste0(f,".csv")))
    if(mode=="all_24")return(x)
    if("cohort" %in% names(x))return(x[startsWith(x$cohort,"Added"),])
    if("a" %in% names(x))return(x[x$a %in% a$compound & x$b %in% a$compound,])
    x[tolower(x$compound) %in% tolower(a$compound),]
  }
  p <- readfile(file.path(paths$selection_tables, "01_class_panel.csv"))
  p <- p[match(a$compound,p$compound),]
  m <- getdata("07_pathway_framework_matrix")
  obs <- getdata("20_model_observations")
  pr <- getdata("13_pairwise_evidence")
  states <- matrix(6L,n,20)
  for(i in seq_len(nrow(m))){
    z <- m[i,];ii <- match(tolower(z$compound),tolower(a$compound));jj <- as.integer(sub("U","",z$pathway_code))
    states[ii,jj] <- switch(z$cell_state,"FUNCTIONAL"=if(z$solid_included=="YES")1 else 5,
      "BODY_READOUT"=if(z$solid_included=="YES")2 else 5,"CELL_ONLY"=3,"ABSTRACT_ONLY"=4,6)
  }
  stopifnot(all(rowSums(states<=2)==a$solid_U),nrow(pr)==choose(n,2))
  savefig("01_pathway_atlas",1480,448+n*43,overview)
  savefig("02_rank_stability",1320,312+n*35,ranking)
  savefig("03_pair_evidence",530+n*34,253+n*34,pairs_map)
  target <- getdata("12_mechanism_evidence");en <- getdata("16_pathway_coverage")
  terms <- readfile(file.path(paths$model,"pathways/term_hits.csv"))
  savefig("04_target_routes",1470,161+(if(n==24)150 else 100)+44*(n+4)+100,mechanisms)
  savefig("05_pathway_tests",1260,426+46*nrow(unique(en[,c("cohort","species")])),enrich)
}
