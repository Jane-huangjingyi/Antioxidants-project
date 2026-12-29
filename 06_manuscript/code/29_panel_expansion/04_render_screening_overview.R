# Slide 1. Dietary antioxidant screening overview. Run with Rscript from the repo root.
# install.packages("rsvg")     # only required for PNG rendering
# Optional first argument: a different output directory. All positions are SVG user units.
# Final artwork is native vector geometry. The illustrated robot is schematic.
# A built-in image generation concept informed the layout. No bitmap is needed to redraw it.
# Concept prompt: four scientific vignettes on white, food sources, trans-caffeic acid,
# literature and quantitative modeling, and planned robotic testing of antioxidant pairs.
if (.Platform$OS.type == "windows" && !requireNamespace("rsvg", quietly=TRUE)) {
  version_dir <- paste(R.version$major, sub("[.].*$","",R.version$minor), sep=".")
  user_lib <- file.path(Sys.getenv("USERPROFILE"),"AppData","Local","R","win-library",version_dir)
  if (dir.exists(user_lib)) .libPaths(c(user_lib,.libPaths()))
}
out <- commandArgs(trailingOnly = TRUE)
folder <- if (length(out)) out[1] else "06_manuscript/result/figure/selection/panel_24_v1"
dir.create(folder, recursive = TRUE, showWarnings = FALSE)
stem <- file.path(folder, "dietary_antioxidant_workflow")
W <- 1728
H <- 492
scale_png <- 3
navy <- "#102E48"
ink <- "#2D4558"
teal <- "#008777"
pale <- "#BBD3DC"
white <- "#FFFFFF"
font <- "Arial, Helvetica, sans-serif"
titles <- c("Dietary sources","Bioactive compounds","Evidence-based screening","High-throughput validation")
captions <- list(c("Fruits, vegetables,", "soybeans and tea"),
                 c("Flavonoids, phenolic acids","and peptides"),
                 c("Literature review and","quantitative modeling"),
                 c("Planned robotic testing","of antioxidant pairs"))
elements <- character()
emit <- function(fmt, ...) elements <<- c(elements, sprintf(fmt,...))
g <- function(t="", id="") emit('<g transform="%s"%s>',t,if(nzchar(id))sprintf(' id="%s"',id)else "")
end <- function() emit('</g>')
fill <- function(name) sprintf("url(#%s)",name)
grad <- function(id,cols,dir="V"){
  israd <- dir=="R"
  attr <- switch(dir,H='x2="100%" y2="0%"',V='x2="0%" y2="100%"',
                 D='x2="85%" y2="100%"',R='cx="32%" cy="20%" r="83%"')
  tag <- if (israd) "radialGradient" else "linearGradient"
  emit('<%s id="%s" %s>',tag,id,attr)
  for(i in seq_along(cols)) emit('<stop offset="%.4f" stop-color="%s"/>',(i-1)/(length(cols)-1),cols[i])
  emit('</%s>',tag)
}
style <- function(f,s,w,o) sprintf('fill="%s" stroke="%s" stroke-width="%g" opacity="%g"',f,s,w,o)
p <- function(d,f="none",s="none",w=1,o=1) emit('<path d="%s" %s/>',d,style(f,s,w,o))
l <- function(d,s=navy,w=2,o=1) p(d,"none",s,w,o)
b <- function(x,y,width,height,r,f,s="none",w=1,o=1)
 emit('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" %s/>',x,y,width,height,r,style(f,s,w,o))
e <- function(x,y,rx,ry,f,s="none",w=1,o=1)
 emit('<ellipse cx="%g" cy="%g" rx="%g" ry="%g" %s/>',x,y,rx,ry,style(f,s,w,o))
txt <- function(x,y,t,size=28,col=ink,bold=FALSE,anchor="middle")
 emit('<text x="%g" y="%g" text-anchor="%s" font-size="%g" font-weight="%d" fill="%s">%s</text>',
      x,y,anchor,size,if(bold)700 else 400,col,t)
emit('<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" viewBox="0 0 %g %g" font-family="%s" stroke-linejoin="round" stroke-linecap="round">',W,H,W,H,font)
emit('<title>Dietary antioxidants and planned pair testing</title>')
emit('<desc>Caffeic acid represents the dietary compounds. The monitor illustrates evidence screening. Robotic validation is planned.</desc>')
emit('<defs>')
grad("shell",c("#FFFFFF","#E4EEF4","#ABBECD"))
grad("side",c("#D9E5ED","#7D98AE"),"D")
grad("metal",c("#98B0C0","#FBFDFF","#B5CBDB","#6A879B"),"H")
grad("rim",c("#193F60","#0D253C"))
grad("blue",c("#488DB0","#1C5279"))
grad("screen",c("#FFFFFF","#DAF0F5"),"D")
grad("leaf",c("#C1DD50","#6DA72D","#2B7425"),"D")
grad("bud",c("#B1CE47","#5FA336","#216B32","#195331"),"R")
grad("berry",c("#97B3DC","#486794","#142E56"),"R")
grad("orange",c("#FFCA42","#FF990C","#E65D00"),"D")
grad("pulp",c("#FFD362","#FFAA12","#FF8113"),"R")
grad("soy",c("#FFFECD","#F7CE77","#BF792A"),"R")
grad("tea",c("#7D991B","#BDCE40","#E4E980"))
grad("well",c("#086D70","#13A99C","#91D6BB"))
grad("amber",c("#BF621B","#F1A332","#F6D378"))
emit('</defs>')
b(0,0,W,H,0,white)
shadow <- function(x,y,r) for(j in 1:4)e(x,y,r*(1.08-.065*j),13-2*j,"#3F6677",o=.042)
# I. A still life of fruit, broccoli, tea and soybeans.
g("translate(29 15)","dietary-sources")
shadow(182,267,161)
p("M105 187 Q148 152 97 96 L124 83 L149 120 L132 57 L153 55 L175 120 L204 64 L225 76 L188 141 L166 201 Z",fill("leaf"),"#51842D",2)
l("M153 162 Q174 143 147 80 M171 153 L210 89","#C7DE75",4)
for(a in list(c(102,83,41),c(214,85,47),c(166,61,47),c(132,67,37),c(185,99,38),c(131,103,37))){
 g(sprintf("translate(%d %d) scale(%g)",a[1],a[2],a[3]/40))
 e(0,0,40,36,"#295F34")
 for(k in 0:9){
   z <- k*pi/5
   e(29*cos(z),24*sin(z),16,16,fill("bud"))
 }
 e(0,-2,32,29,fill("bud"))
 for(j in 1:52){
   z <- j*2.4
   x <- 5.3*sqrt(j)*cos(z)
   y <- 4.8*sqrt(j)*sin(z)
   e(x,y,2.7,2.5,if(j%%3==0)"#164F2D" else "#D9EB67",o=if(y<0).47 else .22)
 }
 end()
}
leaf <- function(x,y,a,k=1){
 g(sprintf("translate(%g %g) rotate(%g) scale(%g)",x,y,a,k))
 p("M0 0 Q32 -45 92 -6 Q47 30 0 0Z",fill("leaf"),"#457D2C",1.1)
 l("M1 0 Q43 -11 85 -6 M30 -5 L41 -18 M47 -6 L63 -15 M38 -6 L53 6","#DCF39F",1.6,.72)
 end()
}
leaf(225,213,-38,1.42)
leaf(248,234,-15,1.25)
# Orange.
g("translate(93 163) rotate(-16)")
e(12,1,83,78,fill("orange"),"#D96513",1.5)
e(-3,-1,75,78,"#FFB31A","#F6810D",2)
e(-3,-1,70,74,"#FFFADE")
g("translate(-3 -1) scale(.95 1)")
for(i in 0:9){
 g(sprintf("rotate(%d)",36*i))
 p("M6 0 Q7 -2 15 -4 L59 -18 Q66 -20 67 -13 Q70 0 67 13 Q66 20 59 18 L15 4 Q7 2 6 0",fill("pulp"))
 for(j in -2:2){
   g(sprintf("rotate(%d)",j*6))
   l(sprintf("M%d 0 L%d 0",15+((i+j*3)%%9),58-((i*j)%%8)),"#FFF0A1",1.1,.73)
   e(53+(j%%2)*5,1,4,.95,"#FFFDCE",o=.8)
   end()
 }
 end()
}
e(0,0,8,8,"#FFF8CD")
end();end()
# Ceramic teacup.
p("M304 163 C386 128 367 235 288 224", "none","#8BA3AC",20)
p("M304 163 C386 128 367 235 288 224", "none",fill("shell"),16)
e(244,247,40,9,"#7391A4")
p("M164 154 C169 263 221 253 246 254 Q321 254 324 154Z",fill("shell"),"#93AAB5",1.7)
l("M179 174 Q186 216 208 226",white,5,.86)
e(244,154,80,22,white,"#9DADBA",1.5)
e(244,154,72,17,fill("side"))
e(244,158,68,13,fill("tea"))
l("M193 156 Q212 148 265 151","#F6F6CA",2.5)
leaf(128,238,-29,.88)
leaf(79,249,201,.76)
leaf(72,252,173,.70)
# Blueberries and calyces.
for(item in list(c(85,223,26),c(47,246,27),c(115,252,28),c(80,261,24))){
 g(sprintf("translate(%d %d) rotate(-20) scale(%g)",item[1],item[2],item[3]/27))
 e(0,0,27,27,fill("berry"),"#243C60",1)
 e(-3,-13,11,7,"#819FBE")
 p("M-12 -15 L-6 -15 L-3 -21 L1 -16 L7 -18 L5 -12 L9 -9 L1 -9 L-3 -7 L-5 -12 L-11 -9 Z","#142C50")
 l("M-20 3 Q-21 -5 -15 -9","#CBDEEF",2.5,.75)
 end()
}
# Soy pod.
g("translate(160 217) rotate(15)")
p("M-15 -5 Q-5 1 12 -10 C53 -40 84 -13 148 -2 Q136 32 100 27 Q80 30 58 22 Q14 30 -15 -5Z",fill("leaf"),"#55862D",2)
p("M0 1 Q27 -24 60 -13 L140 0 Q105 17 73 13 L24 10Z","#406920")
for(i in 0:2)e(29+38*i,1+i,18,15,fill("soy"),"#C29540",1)
p("M1 1 Q18 12 49 9 Q68 9 79 15 Q106 22 143 0 Q130 42 75 30 Q52 23 33 27 Q6 22 1 1",fill("leaf"),"#5E942A",1.4)
l("M8 8 Q19 18 47 13 Q68 11 88 21 Q118 26 137 9","#CADA72",2.8)
end()
e(166,258,18,13,fill("soy"),"#C69447")
e(197,272,18,13,fill("soy"),"#C69447")
end()
# II. trans-Caffeic acid, CID 689043, checked against the panel identity table.
# O=C(O)/C=C/c1ccc(O)c(O)c1. Both left-hand HO bonds point at O.
g("translate(658 165)","trans-caffeic-acid")
l("M-115 -5 L-74 -29 L-33 -5 L-33 43 L-74 67 L-115 43 Z M-106 1 V37 M-74 -19 L-42 -1 M-42 39 L-74 57 M-115 -5 L-141 -20 M-115 43 L-141 58 M-33 -5 L8 -29 L49 -5 L90 -29 L117 -13 M12 -37 L49 -15 M86 -27 V-58 M94 -27 V-58",navy,4.4)
txt(-143,-13,"HO",29,teal,TRUE,"end")
txt(-143,73,"HO",29,teal,TRUE,"end")
txt(90,-66,"O",29,teal,TRUE)
txt(121,-1,"OH",29,teal,TRUE,"start")
txt(-10,116,"Caffeic acid",23,"#356173",TRUE)
end()
# III. Literature review and quantitative modeling. The plot is illustrative.
g("translate(897 18)","evidence-screening")
shadow(182,264,162)
p("M154 204 H212 L218 237 L251 246 V251 H115 V246 L147 237Z",fill("metal"),"#536F83",1.6)
l("M114 246 H249","#B5C9D2",3)
b(31,28,304,195,13,fill("rim"),navy,2)
b(35,31,296,188,10,"none","#7898A9",1.5)
b(44,40,278,166,5,fill("screen"))
p("M45 41 H266 L117 205 H45 Z",white,o=.52)
e(183,214,2.5,2.5,"#94E2C9")
l("M182 53 V192","#7793A5",2.2)
for(r in list(c(85,116,141,71),c(168,215,252,103),c(110,146,176,135),c(185,243,280,167))){
 g(sprintf("translate(0 %i)",r[4]))
 l(sprintf("M%i -6 V6 M%i 0 H%i M%i -6 V6",r[1],r[1],r[3],r[3]),teal,3.5)
 e(r[2],0,7.9,7.9,teal,white,1.1)
 end()
}
# Journal pages and magnifier.
g("translate(80 226) rotate(-16) skewX(19)")
for(i in 3:0){
 g(sprintf("translate(%d %d)",-i*3,i*7))
 b(-62,-42,125,80,3,"#B1AD9E","#8E9189",1)
 b(-62,-45,125,80,3,"#FFFEFA","#A9AFA9",1.1)
 end()
}
b(-48,-34,77,6,.8,"#47637B")
for (j in 0:2) b(-48,-21+j*6,83,2,1,pale)
for(i in 0:3)b(-46+i*13,22-c(8,17,12,24)[i+1],9,c(8,17,12,24)[i+1],.5,c("#5BAEA4","#179184","#81C1BA","#00796C")[i+1])
for (j in 0:3) b(11,1+j*6,36,2.5,1,pale)
end()
g("translate(261 214) rotate(33)")
l("M31 0 H63",navy,14)
l("M38 0 H63","#98B6C5",9)
b(52,-11,65,22,8,fill("rim"),navy,1.5)
l("M60 -5 H108","#537E9A",2.8)
e(0,0,41,41,fill("metal"),navy,2.8)
e(0,0,34.5,34.5,"#BEE9F4",navy,2.3,.93)
l("M-23 10 Q-30 -7 -15 -21",white,5,.92)
l("M-7 26 L9 -27 M2 25 L17 -21",white,3,.65)
end();end()
# IV. Cutaway illustration of a liquid handler and an 8 by 12 well plate.
g("translate(1350 20)","planned-robotic-validation")
shadow(164,265,158)
for(x in c(29,245))b(x,252,48,15,5,navy)
p("M274 36 L312 12 Q327 15 327 32 V228 Q326 241 291 258 L262 243Z",fill("side"),"#6D8FA4",1.6)
p("M302 102 L327 85 V216 L302 230Z",fill("blue"))
p("M13 38 L42 14 Q49 8 60 8 H303 Q318 9 323 18 L290 46Z",fill("shell"),"#9DB3BF",1.7)
b(11,33,288,225,18,fill("shell"),"#8099A9",1.9)
b(26,63,257,172,10,fill("rim"),"#395970",2)
p("M26 201 L56 178 H258 L283 201 V224 Q283 235 272 235 H36 Q26 235 26 224Z",fill("metal"))
p("M26 74 L44 66 V187 L26 204Z","#68879D")
p("M283 74 L266 66 V186 L283 204Z","#57768D")
p("M94 62 V42 Q94 32 132 8 H268 L235 34 Q230 38 230 44 V62Z",fill("blue"),"#235376",1.4)
l("M101 34 H229","#96C7E1",1.7)
b(45,82,220,21,3,fill("metal"),"#486479",2)
l("M45 91 H265","#708EA5",5)
b(124,64,64,48,3,fill("metal"),"#54778A",1.2)
b(131,64,48,40,2,fill("shell"))
b(102,105,107,23,4,fill("shell"),"#688196",1.6)
# Microplate, drawn in perspective.
p("M45 207 H264 V228 H45Z","#B2DBE2","#4C8291",1.2)
for(i in 0:11) b(52+17.3*i,210,13,15,4,if(i>7)"#E2A749" else "#40A598",o=.78)
p("M45 210 L74 170 H236 L264 210Z","#F5FEFF","#8BBAC5",1.5)
for (row in 0:7){
  step <- 13.1+.57*row
  for (j in 0:11) e(154.5+(j-5.5)*step,173+row*4.85,step*.395,2.05,fill(if(j>=8)"amber" else "well"),"#56848A",.45)
}
for (i in 0:7){
 g(sprintf("translate(%g 128)",110.5+i*12.7))
 b(-4.7,0,9.4,9,1.3,fill("metal"))
 p("M-4 9 H4 L1 30 H-1Z",fill("screen"),"#9AC3CD",.8)
 p("M0 26 Q-4 31 -2 34 Q0 36 2 34 Q4 31 0 26",if(i==7)"#F7B447" else "#31CDB3")
 end()
}
b(232,243,39,4,2,"#7895AA")
e(270,245,2.5,2.5,teal)
end()
# Reading direction, headings and two short lines of text per stage.
g("translate(0 0)","connections")
for (x in W*(1:3)/4){
 g(sprintf("translate(%g 166)",x))
 p("M-23 -4 H5 V-14 L24 0 L5 14 V4 H-23Z",teal)
 end()
}
end()
g("translate(0 0)","labels")
for(i in 1:4){
  x <- (i-.5)*W/4
  txt(x,355,titles[i],29,navy,TRUE)
  txt(x,404,captions[[i]][1],27)
  txt(x,440,captions[[i]][2],27)
}
end()
emit('</svg>')
writeLines(elements,paste0(stem,".svg"),useBytes=TRUE)
if(!requireNamespace("rsvg",quietly=TRUE)) stop("Install the R package rsvg for PNG export.")
invisible(rsvg::rsvg_png(paste0(stem,".svg"),file=paste0(stem,".png"),width=W*scale_png,height=H*scale_png))
