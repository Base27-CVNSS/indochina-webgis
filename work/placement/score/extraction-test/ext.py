"""Does the relief pull-out cause the large errors? Marks written before any reading (23 Dec 2026):
 A far: another extraction (soft), relief alone: the far sheets with 3+ supported relief readings stay over 600 m in at least 90%.
 B thin: 40 good sheets with 4 of 5 brown pixels thrown away: at most 2 pushed over 600 m by the full rule.
 C soft on the 40 good sheets: at most 2 over 600 m, or the soft extraction itself is no fair judge.
 Reported without a mark: how many unmeasured sheets become measured with soft in place of the old relief readings."""
import sys,json,random,warnings,numpy as np
warnings.filterwarnings("ignore")
from pathlib import Path
from scipy import ndimage as ndi
import chain as C, automeasure as AM, click_referee as CR
S=Path(__file__).parent; OLD=CR.masks; MODE={}
M=C.rd(C.OUT/'measure.json')['sheets']
FAR=sorted(i for i,r in M.items() if r['measured'] and r['error_m']>600); UN=sorted(i for i,r in M.items() if not r['measured'])
GOOD=random.Random('ext').sample(sorted(i for i,r in M.items() if r['measured'] and r['error_m']<=600),40)
def soft(rgb):
    a=rgb.astype(np.float32)/255; L=a.mean(2); bl=a[...,2]-(a[...,0]+a[...,1])/2
    d=ndi.gaussian_filter(L,5)-L; b=bl-ndi.gaussian_filter(bl,5)
    black=ndi.binary_dilation(L<.28,iterations=1)
    return np.clip(d-.03,0,.2)*(b<.02)*~black/.2, np.zeros(L.shape,np.float32)
def thin(rgb):
    br,bl=OLD(rgb); return br&(np.random.default_rng(1).random(br.shape)<.2),bl
def one(job):
    i,ann,mode=job; CR.masks={'soft':soft,'thin':thin}[mode]; RB=AM.G['RB']; RC=CR.RC; R,H,CELL=CR.R,CR.HALF,CR.CELL
    blue,inside,origin=RC.on_ground(ann,AM.G['pics'][i]); (x0,y1),(ny,nx)=origin,blue.shape; f,dog=CR.hills(ann,AM.G['pics'][i],origin,blue.shape); out=[]
    k=RB.STEP/CELL; n_y,n_x=int(ny//k),int(nx//k)
    for cy in (np.arange(n_y)+.5)*ny/n_y:
        for cx in (np.arange(n_x)+.5)*nx/n_x:
            y,x=int(cy),int(cx)
            if not inside[y,x]: continue
            ys,xs=slice(max(0,y-H),min(ny,y+H)),slice(max(0,x-H),min(nx,x+H)); sub=(slice(ys.start,ys.stop+2*R),slice(xs.start,xs.stop+2*R))
            out.append(dict(at=[float(x0+x*CELL),float(y1-y*CELL)],hills=CR.match(f[ys,xs],inside[ys,xs],dog[sub])))
    return i,mode,out
if __name__=='__main__':
    from multiprocessing import get_context
    C.setup(); a=C.printed(); (S/'out').mkdir(exist_ok=True)
    jobs=[(i,a[i],'soft') for i in FAR+GOOD]+[(i,a[i],'thin') for i in GOOD]+[(i,a[i],'soft') for i in UN]
    jobs=[j for j in jobs if not (S/'out'/f'{j[2]}-{j[0]}.json').exists()]; print(len(jobs),flush=True)
    with get_context('fork').Pool(3) as P:
        for n,(i,m,o) in enumerate(P.imap(one,jobs),1):
            (S/'out'/f'{m}-{i}.json').write_text(json.dumps(o)); n%20 or print(n,flush=True)
