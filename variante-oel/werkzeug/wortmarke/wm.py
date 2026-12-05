# custom wordmark toolkit: glyph outlines -> union -> optional arch warp -> svg
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
FS='/tmp/claude-0/s/768682816372/scratchpad/logo/fnt/node_modules/@fontsource/'
_f={}
def F(fam,w,st='normal'):
    k=(fam,w,st)
    if k not in _f: _f[k]=TTFont(f'{FS}{fam}/files/{fam}-latin-{w}-{st}.woff2')
    return _f[k]
def glyph(font,ch,size,x,y,sx=1.0):
    gs=font.getGlyphSet(); n=font.getBestCmap()[ord(ch)]; k=size/font['head'].unitsPerEm
    p=pathops.Path(); gs[n].draw(TransformPen(p.getPen(),(k*sx,0,0,-k,x,y)))
    return p, gs[n].width*k*sx
def setword(font,s,size,y=0,kern=None,sx=1.0):
    """kern: list of extra advance after each letter (negative = tighter/overlap)"""
    kern=kern or [0]*len(s); x=0; ps=[]
    for i,ch in enumerate(s):
        p,w=glyph(font,ch,size,x,y,sx); ps.append(p); x+=w+kern[i]
    return ps,x-kern[-1]
def union(ps):
    out=pathops.Path()
    pathops.union(ps,out.getPen())
    return out
def bounds(p): return p.bounds
def warp(p,fn,step=4):
    rec=RecordingPen(); p.draw(rec); out=RecordingPen(); cur=None
    for op,args in rec.value:
        if op=='moveTo': cur=args[0]; out.moveTo(fn(*cur))
        elif op=='lineTo':
            (x1,y1)=args[0]; (x0,y0)=cur; n=max(1,int(((x1-x0)**2+(y1-y0)**2)**.5/step))
            for i in range(1,n+1): t=i/n; out.lineTo(fn(x0+(x1-x0)*t,y0+(y1-y0)*t))
            cur=args[0]
        elif op=='curveTo': out.curveTo(*[fn(*a) for a in args]); cur=args[-1]
        elif op=='qCurveTo': out.qCurveTo(*[fn(*a) for a in args]); cur=args[-1]
        elif op=='closePath': out.closePath()
        elif op=='endPath': out.endPath()
    q=pathops.Path(); out.replay(q.getPen()); return q
def arch(p,k,base):
    x0,y0,x1,y1=p.bounds; cx=(x0+x1)/2; hw=(x1-x0)/2
    def fn(x,y):
        u=(x-cx)/hw; return (x, base-(base-y)*(1+k*(1-u*u)))
    return warp(p,fn)
def d(p):
    pen=SVGPathPen(None); p.draw(pen); return pen.getCommands()
def svg(items,pad=4):
    # items: list of (path, fill)
    bs=[p.bounds for p,_ in items]; x0=min(b[0] for b in bs)-pad; y0=min(b[1] for b in bs)-pad; x1=max(b[2] for b in bs)+pad; y1=max(b[3] for b in bs)+pad
    body=''.join(f'<path d="{d(p)}" fill="{c}"/>' for p,c in items)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {x1-x0:.1f} {y1-y0:.1f}">{body}</svg>'
