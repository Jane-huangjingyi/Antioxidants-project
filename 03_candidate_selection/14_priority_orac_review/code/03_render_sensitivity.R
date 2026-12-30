# Run from the repository root. All labels and marks are native SVG objects.
suppressPackageStartupMessages({library(grid); library(svglite); library(rsvg)})
root <- normalizePath(".")
source(file.path(root, "00_project", "paths.R"))
folder <- file.path(tab_selection,"priority_orac_v1")
pull <- function(f) read.csv(file.path(folder, f), stringsAsFactors=FALSE, check.names=FALSE)
ranked <- pull("01_Rank_Comparison.csv")
diag <- pull("02_Scenario_Diagnostics.csv")
scale <- pull("04_Scale_Check.csv")
base <- read.csv(file.path(tab_selection, "04_figure1_candidate_ranks.csv"))
wanted <- c("AFF-0009","AFF-0069","AFF-0036","AFF-0071","AFF-0076","AFF-0070","AFF-0104")
d <- ranked[match(wanted,ranked$candidate_id),]
d$first_max_shift <- base$max_absolute_rank_shift[match(wanted,base$candidate_id)]
stopifnot(nrow(ranked)==51,all(diag$test==c("REF","A","B","AB")),all(diag$matched_n==105))
ink <- "#133349"; mid <- "#486376"; paper <- "#FFFFFF"; rule <- "#DCE6EB"
teal <- "#08665E"; mint <- "#E1F4EF"; brown <- "#8D4D15"; cream <- "#FFF0DA"
accent <- "#305CA0"; font <- "Arial"; W <- 885; H <- 675
out <- file.path(fig_selection,"priority_orac_v1","01_ORAC_Sensitivity")
dir.create(dirname(out),recursive=TRUE,showWarnings=FALSE)
svglite(paste0(out,".svg"), width=W/72, height=H/72, bg=paper)
grid.newpage()
pushViewport(viewport(xscale=c(0,W),yscale=c(H,0)))
u <- function(x) unit(x,"native")
label <- function(x,y,z,size=12,col=ink,face=1,just="left") {
  grid.text(z,u(x),u(y),just=c(just,"center"),gp=gpar(col=col,fontsize=size,fontface=face,fontfamily=font))
}
line <- function(x,y,x2,y2,col=rule,lwd=1) {
  grid.lines(u(c(x,x2)),u(c(y,y2)),gp=gpar(col=col,lwd=lwd,lineend="round"))
}
rect <- function(x,y,w,h,fill) {
  grid.rect(u(x),u(y),width=u(w),height=unit(h/H,"npc"),just=c("left","top"),gp=gpar(fill=fill,col=NA))
}
dot <- function(x,y,r,col) grid.circle(u(x),u(y),r=unit(r,"pt"),gp=gpar(fill=col,col=NA))
label(28,25,"ORAC-FL    /    EVIDENCE SENSITIVITY",11,teal,2)
label(854,25,"51 compounds   /   exploratory fits",11,mid,2,"right")
label(27,57,"How new observations affect rank stability",23,ink,2)
label(28,86,"A adds quercetin and chlorogenic acid. B assumes that the caffeic and ferulic acid values are molar.",13,mid)
line(28,105,857,105,ink,1.5)
xs <- c(304,462,620,778)
label(28,129,"Selected compounds",13,ink,2)
label(28,150,"Rank  /  maximum shift",11,mid)
cols <- c("first","A","B","AB")
for (j in 1:4) {
  label(xs[j],129,c("First round","+ A","+ B","+ A and B")[j],13,ink,2,"center")
  label(xs[j],150,sprintf("%d rows, %d reports",diag$conditional_rows[j],diag$conditional_dois[j]),11,mid,1,"center")
}
for (i in seq_along(wanted)) {
  y <- 182+(i-1)*35
  label(28,y,d$compound[i],13,ink,2)
  for (j in 1:4) {
    ok <- d[[paste0(cols[j],"_status")]][i]=="RETAIN_STABLE_WITHIN_10"
    sh <- d[[paste0(cols[j],"_max_shift")]][i]
    rk <- d[[paste0(cols[j],"_rank")]][i]
    stopifnot(!is.na(sh),ok==(sh<=10))
    fg <- if (ok) teal else brown
    rect(xs[j]-77,y-15.8,154,31.6,if (ok) mint else cream)
    label(xs[j]-14,y,rk,15,fg,2,"right")
    label(xs[j],y,"/",11,fg,1,"center")
    label(xs[j]+14,y,sh,12,fg)
  }
}
line(28,416,854,416)
label(28,436,"Retained among 51",12.5,ink,2)
label(28,459,"Matched log RMSE",12,mid)
for(j in 1:4) {
  label(xs[j],436,diag$protocol_retained[j],14,ink,2,"center")
  label(xs[j],459,sprintf("%.5f",diag$matched_log_rmse[j]),12,mid,1,"center")
}
dot(33,488,4,teal); label(45,488,"Retained",11,teal,2)
dot(128,488,4,brown); label(140,488,"Held",11,brown,2)
label(197,488,"Retention requires an estimable rank and a shift of at most 10 places. RMSE uses 105 matched observations.",11,mid)
rect(27,511,830,139,"#F1F6FA")
label(44,535,"Caffeic acid rank depends on the scale assumed for B",15,ink,2)
s <- subset(scale,background=="REF" & candidate_id=="AFF-0069")
r <- c(s$without_B,s$B_ratio_only,s$B_assumed_molar)
x <- function(rank) 80+(rank-1)*31
line(x(1),589,x(25),589,"#C5D5E1",2)
for(tick in c(1,5,10,15,20,25)) {
  line(x(tick),585,x(tick),594,mid)
  if(!tick %in% r) label(x(tick),605,tick,10,mid,1,"center")
}
for(i in 1:3) {
  colour <- c(ink,accent,brown)[i]
  dot(x(r[i]),589,12,colour)
  label(x(r[i]),589,r[i],11,paper,2,"center")
  label(x(r[i]),566,c("First round","Ratio only","Molar assumption")[i],11,colour,2,"center")
}
label(44,631,"Ranks 1 to 25 shown. The ratio-only fit uses the within-report comparison and leaves the common scale free.",11,mid)
popViewport()
invisible(dev.off())
invisible(rsvg_png(paste0(out,".svg"),file=paste0(out,".png"),width=4*W,height=4*H))
