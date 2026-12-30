# Rebuild from the repository root. SVG labels and geometric marks stay editable.
suppressPackageStartupMessages({library(grid); library(svglite); library(rsvg)})
root <- normalizePath(".")
source(file.path(root, "00_project", "paths.R"))
read <- function(folder,f) read.csv(file.path(folder,"priority_orac_v1",f),stringsAsFactors=FALSE)
x <- read(model_dir,"04_Dose_and_Scale_Ranks.csv")
first <- read(tab_selection,"01_Rank_Comparison.csv")
pass <- "RETAIN_STABLE_WITHIN_10"
hits <- tapply(x$status==pass, x$candidate_id, sum)
first$hits <- as.integer(hits[first$candidate_id])
first$original <- first$first_status==pass
d <- subset(first, hits>0 | original)
d <- d[order(!d$original,d$first_rank),]
stopifnot(nrow(first)==51,nrow(x)==918,nrow(d)==16,sum(d$original)==12,
          sum(d$hits==18 & d$original)==10)
lev <- expand.grid(dose_uM=c("both","2.5","5"),H25=c("omit","ratio","assume_molar"),
                   C21=c("omit","include"),stringsAsFactors=FALSE)
key <- function(t) with(t,paste(C21,H25,dose_uM))
z <- t(vapply(d$candidate_id, function(id) {
  part <- x[x$candidate_id==id,]
  part$max_shift[match(key(lev),key(part))]
}, numeric(18)))
stopifnot(!anyNA(z),all(rowSums(z<=10)==d$hits))
# Change palette and typography here.
ink <- "#123348"; muted <- "#466374"; linecol <- "#D4E2E5"; blue <- "#305C92"
teal <- "#08685F"; mint <- "#DDF1ED"; cream <- "#FFE6C4"; rust <- "#8A410A"
white <- "#FFFFFF"; font <- "Arial"; W <- 990; H <- 744
out <- file.path(fig_selection,"priority_orac_v1","02_Dose_and_Scale")
dir.create(dirname(out),recursive=TRUE,showWarnings=FALSE)
svglite(paste0(out,".svg"),width=W/72,height=H/72,bg=white)
grid.newpage()
pushViewport(viewport(xscale=c(0,W),yscale=c(H,0)))
u <- function(t) unit(t,"native")
box <- function(x,y,w,h,color) {
  grid.rect(u(x),u(y),width=u(w),height=unit(h/H,"npc"),just=c("left","top"),gp=gpar(fill=color,col=NA))
}
txt <- function(x,y,text,size=12,col=ink,bold=FALSE,align="left") {
  style <- gpar(fontfamily=font,fontsize=size,col=col,fontface=if(bold) 2 else 1)
  grid.text(text,u(x),u(y),just=c(align,"centre"),gp=style)
}
mid <- function(x,y,text,size=12,col=ink,bold=FALSE) txt(x,y,text,size,col,bold,"center")
xx <- 234+34*(0:17)+11*((0:17)%/%3)+12*((0:17)%/%9)
box(0,0,W,90,ink)
txt(26,22,"ORAC-FL     /     RANK STABILITY",11,"#A4E5DA",TRUE)
txt(963,22,"51 compounds    |    18 sensitivity tests",11,white,TRUE,"right")
txt(25,57,"Ten of the original twelve pass every stability test",24,white,TRUE)
txt(26,111,"Maximum rank shift",13,ink,TRUE)
box(185,103,16,16,mint); txt(209,111,"0 to 9",12,teal,TRUE)
box(276,103,16,16,teal); txt(300,111,"10  ·  limit",12,teal,TRUE)
box(397,103,16,16,cream); txt(421,111,"Above 10",12,rust,TRUE)
txt(964,111,"Dose columns refer to a single phenolic acid study (µM).",12,muted,FALSE,"right")
for(g in 0:1) {
  x0 <- xx[1+9*g]-16
  box(x0,135,326,26,c("#E5EEF7","#E8EEF0")[g+1])
  mid(x0+163,148,c("Without the 2021 pair","With the 2021 pair")[g+1],13,c(blue,ink)[g+1],TRUE)
}
for(g in 0:5) {
  k <- g*3+2
  mid(xx[k],177,rep(c("Omitted","Ratio only","Molar scale"),2)[g+1],12,ink,TRUE)
  box(xx[k]-50,189,100,1,linecol)
}
txt(26,148,"Quercetin + 5-CQA",12,blue,TRUE)
txt(26,177,"2025 acid pair",12,muted,TRUE)
txt(26,204,"First-round set",12,ink,TRUE)
mid(185,204,"Rank",11,muted,TRUE)
mid(942,204,"Passed",11,muted,TRUE)
for(j in 1:18) mid(xx[j],204,rep(c("Both","2.5","5"),6)[j],10.7,muted,TRUE)
for(i in seq_len(nrow(d))) {
  y <- 229+(i-1)*24+if(i>12) 31 else 0
  if(i==13) {
    box(26,y-37,938,1,linecol)
    txt(26,y-24,"Additional compounds passing at least one test",12,ink,TRUE)
  }
  txt(26,y,d$compound[i],12.2,ink,TRUE)
  mid(185,y,d$first_rank[i],12,muted)
  mid(942,y,sprintf("%d/18",d$hits[i]),12,if(d$hits[i]==18) teal else ink,TRUE)
  for(j in 1:18) {
    v <- z[i,j]
    box(xx[j]-16,y-11,32,22,if(v==10) teal else if(v>10) cream else mint)
    mid(xx[j],y,v,12,if(v==10) white else if(v>10) rust else teal,TRUE)
  }
}
box(26,642,938,1,linecol)
txt(26,662,"Each cell shows the largest departure from that test's own rank across five fits and whole-report omissions.",12,ink,TRUE)
txt(26,683,"The 2021 pair compares quercetin with chlorogenic acid (5-CQA). The 2025 pair compares caffeic with ferulic acid.",12,muted)
txt(26,704,"Ratio only uses their within-study ratio. Molar scale assumes the printed values are molar. Both keeps the two doses separate.",12,muted)
txt(26,725,"Only compounds passing at least one test are shown. Counts describe these analyses and do not estimate selection probabilities.",12,muted)
popViewport()
invisible(dev.off())
invisible(rsvg_png(paste0(out,".svg"),file=paste0(out,".png"),width=4*W,height=4*H))
