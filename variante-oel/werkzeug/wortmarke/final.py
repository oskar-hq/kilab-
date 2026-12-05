# Wortmarke YLVA: eigene Buchstaben (Y, L, V, A aus geraden Strichen, VA-Ligatur). LABS aus Cinzel (OFL). Erzeugt mit: python3 final.py (Pfad zu den Fonts in wm.py anpassen).
from ylva import build, rect, poly
from wm import svg, union, glyph, F
import pathops
P=dict(T=34,t=9,S=5,E=8,wY=84,jy=50,wL=70,kYL=8,kLV=4,Lw=14,wV=94,kVA=-8,wA=86,cb=58,cbw=8,Lfoot=26,ov=3,tip=5,lig=True)
INK='#1d2330'; PAPER='#f4efe6'
m=build(P); x0,y0,x1,y1=m.bounds
# LABS justified across the full width underneath
f=F('cinzel',700); size=30; ps=[]
gl=[glyph(f,c,size,0,0) for c in 'LABS']; gap=size*.62; total=sum(w for _,w in gl)+3*gap; x=(x0+x1)/2-total/2
for (p,w),c in zip(gl,'LABS'):
    p2,_=glyph(f,c,size,x,y1+36); ps.append(p2); x+=w+gap
labs=union(ps)
for nm,col in [('ink',INK),('paper',PAPER)]:
    open(f'ylva-{nm}.svg','w').write(svg([(m,col)],pad=4))
    open(f'ylva-labs-{nm}.svg','w').write(svg([(m,col),(labs,col)],pad=4))
# favicon: the Y alone on ultramarine
yb=pathops.op(m,rect(x0-1,-10,P['wY']+2,125),pathops.PathOp.INTERSECTION)
bx0,by0,bx1,by1=yb.bounds; sc=40/(by1-by0); cx=(bx0+bx1)/2; cy=(by0+by1)/2
yb=yb.transform(sc,0,0,sc,32-cx*sc,33-cy*sc)
from wm import d
open('fav.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#24508c"/><path d="{d(yb)}" fill="#f4efe6"/></svg>')
