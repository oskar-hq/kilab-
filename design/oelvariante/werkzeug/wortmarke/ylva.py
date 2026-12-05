# hand-built letters: Y L V A from straight strokes, Roman contrast, hairline serifs
import pathops, sys, json
from wm import arch, d, union
def poly(pts):
    p=pathops.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p
def diag(xt,xb,w,top=0,bot=100,anchor='l'):
    # stroke from top (y=top) to bottom (y=bot), horizontal width w; xt/xb = left edge x at top/bottom
    return poly([(xt,top),(xt+w,top),(xb+w,bot),(xb,bot)])
def rect(x,y,w,h): return poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
def build(P):
    T,t,S,E,H=P['T'],P['t'],P['S'],P['E'],100   # thick, thin, serif height, serif overhang
    parts=[]; x=0
    # Y
    W=P['wY']; cx=x+W/2; jy=P['jy']
    parts+= [diag(x+E, cx-T/2, T, 0, jy), diag(x+W-E-t, cx+T/2-t, t, 0, jy), rect(cx-T/2,jy-6,T,H-jy+6)]
    parts+= [rect(x,0,T+2*E,S), rect(x+W-t-2*E,0,t+2*E,S), rect(cx-T/2-E,H-S,T+2*E,S)]
    x+=W+P['kYL']
    # L
    W=P['wL']
    parts+= [rect(x+E,0,T,H), rect(x,0,T+2*E,S), rect(x,H-P['Lw'],W,P['Lw']), poly([(x+W-P['Lw'],H-P['Lfoot']),(x+W,H-P['Lfoot']-8),(x+W,H),(x+W-P['Lw'],H)])]
    x+=W+P['kLV']
    # V + A ligature: thick \ , shared thin / , thick \ , A crossbar
    W=P['wV']; vx=x+W/2  # vertex left edge x at bottom
    parts+= [diag(x+E, vx-T*.5, T, 0, H+P['ov']), rect(x,0,T+2*E,S)]
    if P['lig']:
        parts[-2],parts[-1]=parts[-1],parts[-2]
        ov=P['ov']; tip=P['tip']
        # shared thin stroke: bottom right edge = vertex x (vr), top right edge = apex x (ar_)
        vr=x+E+T*.5+W/2; ap=vr+W/2-T*.15
        P_=(vr-(t+tip)*.5, H+ov)            # pointed vertex, just below the baseline
        Q_=(ap-t*.4, -ov)                   # pointed apex, just above cap height
        # shared thin stroke (V right / A left)
        parts+= [poly([(ap-t,0),(ap,0),(vr,H),(vr-t,H)]), poly([(vr-t-tip,H),(vr,H),P_]), poly([(ap-t,0),(ap+t*.2,0),Q_])]
        # V thick stroke tapers into the vertex
        parts[-4]=poly([(x+E,0),(x+E+T,0),(vr-t*.2,H),(vr-t-tip,H)])
        # A thick stroke tapers out of the apex
        br=ap+W/2+T*.35
        parts+= [poly([(ap-t*.2-tip,0),(ap+ t*.2,0),(br,H),(br-T,H)]), poly([(ap-t*.2-tip,0),(ap+t*.2,0),Q_])]
        parts+= [rect(br-T-E,H-S,T+2*E,S)]
        cb=P['cb']; h2=P['cbw']*.5
        lx=(ap-t*.5)+((vr-t*.5)-(ap-t*.5))*((cb-h2)/H); rx=(ap-t*.2-tip)+((br-T)-(ap-t*.2-tip))*((cb-h2)/H)+1
        parts+= [poly([(lx,cb-h2),(rx,cb-h2),(rx+(br-T-(ap-t*.2-tip))*2*h2/H,cb+h2),(lx+(vr-ap)*2*h2/H,cb+h2)])]
        x=br+E
    else:
        parts+= [diag(x+W-E-t, vx-T*.5+T-t, t, 0, H+P['ov']), rect(x+W-t-2*E,0,t+2*E,S)]
        x+=W+P['kVA']; W=P['wA']; ax=x+W/2
        parts+= [diag(ax-t*.8, x+E, t, -P['ov'], H), diag(ax-t*.6, x+W-E-T, T, -P['ov'], H), rect(x,H-S,t+2*E,S), rect(x+W-T-2*E,H-S,T+2*E,S)]
        cb=P['cb']; f=cb/H; lx=(ax-t*.8)+((x+E)-(ax-t*.8))*f+t; rx=(ax-t*.6)+((x+W-E-T)-(ax-t*.6))*f
        parts+= [rect(lx-1,cb-t*.5,rx-lx+2,t)]
        x+=W
    u=union(parts)
    if P.get('arch'): u=arch(u.transform(1,0,0,1,0,-100),P['arch'],0).transform(1,0,0,1,0,100)
    return u
