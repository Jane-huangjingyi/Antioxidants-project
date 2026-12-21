# From the repository root. All geometry is in one 1200 x 1150 grid.
source("06_manuscript/code/08_render_antioxidant_interaction_map.R")
paths <- jsonlite::fromJSON("config/paths.json")$panel_24_v1
d <- read.csv(file.path(paths$selection_tables,"01_class_panel.csv"), encoding="UTF-8",check.names=FALSE)
stopifnot(nrow(d)==24, sum(d$model_status=="Stable")==12)
navy <- "#113349"; muted <- "#486578"; ink <- "#193445"; teal <- "#07756D"
blue <- "#345F96"; plum <- "#72558C"; rust <- "#96561C"
route <- c("Check water"="Check recovery","Reserve"="Reserve","Water data"="Water data",
           "Peptide review"="Peptide review","Reference"="Comparator")
colors <- c("Check water"=blue,"Reserve"=rust,"Water data"=teal,"Peptide review"=plum,"Reference"=navy)
# Each marker is a conditional first-round estimate.
draw <- function(){
  pushViewport(viewport(xscale=c(0,1200),yscale=c(1150,0)))
  on.exit(popViewport())
  u <- function(x)unit(x,"native")
  rect <- function(x,y,w,h,fill)grid.rect(u(x+w/2),u(y+h/2),unit(w/1200,"npc"),unit(h/1150,"npc"),gp=gpar(fill=fill,col=NA))
  tx <- function(x,y,v,s=13,c=ink,b=FALSE,j="left")grid.text(v,u(x),u(y),just=c(j,"centre"),
    gp=gpar(fontfamily="sans",fontsize=s,col=c,fontface=if(b)"bold" else "plain"))
  line <- function(x1,x2,y,col,lwd=1)grid.lines(u(c(x1,x2)),u(c(y,y)),gp=gpar(col=col,lwd=lwd,lineend="round"))
  rect(0,0,1200,1150,"white")
  rect(0,0,1200,98,navy)
  tx(25,33,"Dietary antioxidants for aqueous screening",25,"white",TRUE)
  tx(26,70,"12 retained in the first round and 12 class-based additions. Two glycosides remain in reserve.",14,"#D2E8EE")
  tx(1171,35,"24 compounds",17,"white",TRUE,"right")
  tx(1171,69,"7 classes + ascorbate",13,"#D2E8EE",FALSE,"right")
  rect(0,98,1200,64,"#E7EFF3")
  tx(24,122,"Class",13,navy,TRUE);tx(206,122,"Compound",13,navy,TRUE)
  tx(424,122,"Da",13,navy,TRUE,"right");tx(474,122,"ORAC-FL rank and range",13,navy,TRUE)
  tx(762,122,"Rank",13,navy,TRUE,"right");tx(822,122,"DOIs",13,navy,TRUE,"right")
  tx(858,122,"Aging result",13,navy,TRUE);tx(1035,122,"Water review",13,navy,TRUE)
  pos <- function(k)475+(k-1)*4.45
  for (k in c(1,10,20,30,40,51))tx(pos(k),148,k,10,muted,FALSE,"centre")
  y <- 163
  for(g in unique(d$family)){
    rows <- d[d$family==g,];h <- 35*nrow(rows)
    rect(14,y,177,h,"#EBF3F4")
    gg <- switch(g,"Hydroxycinnamates"="Hydroxycinnamic\nacids and esters","Hydroxybenzoates"="Hydroxybenzoic\nacids","Reference"="Reference",g)
    tx(24,y+h/2,gg,13,navy,TRUE)
    for(i in seq_len(nrow(rows))){
      r <- rows[i,]; cy <- y+17.5
      if(i%%2==0)rect(192,y,993,35,"#F5F8FA")
      col <- if(r$model_status=="Stable")teal else if(r$model_status=="Shift >10")blue else rust
      nm <- if(r$compound=="Glutathione")"Glutathione (GSH)" else r$compound
      tx(206,cy,nm,13,ink,TRUE);tx(424,cy,sprintf("%.1f",r$mass),12,muted,FALSE,"right")
      if(!is.na(r$shift)){
        line(pos(1),pos(51),cy,"#DCE6EC")
        line(pos(r$best),pos(r$worst),cy,col,2.8)
        grid.circle(u(pos(r$rank)),u(cy),r=unit(1.9,"mm"),gp=gpar(fill=col,col="white",lwd=1.1))
      } else tx(475,cy,if(is.na(r$rank))"Outside model" else "Lost on DOI deletion",11.7,col)
      tx(762,cy,if(is.na(r$rank))"-" else r$rank,13,col,TRUE,"right")
      tx(822,cy,r$reports,12,ink,FALSE,"right")
      tx(858,cy,r$aging,12,ink);tx(1035,cy,route[[r$route]],12,colors[[r$route]],TRUE)
      y <- y+35
    }
    line(14,1185,y,"#CCDCE2")
    y <- y+4
  }
  rect(0,1040,1200,110,"#EDF3F6")
  for(j in 1:2){
    x <- c(28,323)[j];cc <- c(teal,blue)[j]
    line(x,x+27,1067,cc,3)
    tx(x+39,1067,c("Stable within 10 places","Shift above 10 places")[j],12.5,cc,TRUE)
  }
  tx(612,1067,"Dots show the first-round rank. Lines span model and deletion scenarios.",12,ink)
  tx(28,1099,"DOIs count first-round model reports. Aging labels identify the endpoint examined. A null result applies only to the tested model.",12,muted)
  tx(28,1126,"Water data indicate a quantitative solubility reference for an acid or hydrate. All 24 materials still require testing in the intended buffer.",12,muted)
}
export_network(file.path(paths$selection_figures,"aqueous_class_panel"), 16, 1150/75,draw,dpi=165)
