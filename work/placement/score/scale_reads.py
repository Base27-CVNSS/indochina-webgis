"""How the scale checks the km readers (docs/research/scale-readers.md): readings on opposite edges must differ by the frame size in pixels times 8.47 m (4%), on one edge be equal. Run from the repo: python3 work/placement/score/scale_reads.py"""
import json, math
from pathlib import Path
from collections import Counter
R=Path('work/placement/runs/modules-2026-12-21-c/results'); A=Path('work/placement/runs/modules-2026-12-21-a/results')
N=json.load(open('work/placement/inputs/sheet-names.json'))['names']
LR=[('NW','NE'),('SW','SE')]; TB=[('NW','SW'),('NE','SE')]
def fits(a,b,size,tol): return any(abs(x-size)<=tol for x in (abs(abs(a)-abs(b)), abs(a)+abs(b)))
def check(q,reads,mpx):
    t=(math.dist(q['NW'],q['NE'])+math.dist(q['SW'],q['SE']))/2*mpx/1000; h=(math.dist(q['NW'],q['SW'])+math.dist(q['NE'],q['SE']))/2*mpx/1000
    bad=set(); good=set()
    for lv in (True,False):
        r={c:v for (c,l),v in reads.items() if l==lv and v is not None}
        best=None
        for size_pairs,same_pairs,size in ((LR,TB,t),(TB,LR,h)):
            ok=[];no=[]
            for a,b in size_pairs:
                if a in r and b in r: (ok if fits(r[a],r[b],size,max(0.3,size*0.04)) else no).append((a,b))
            for a,b in same_pairs:
                if a in r and b in r: (ok if abs(r[a]-r[b])<=0.05 else no).append((a,b))
            if best is None or len(ok)>len(best[0]): best=(ok,no)
        ok,no=best
        inok={c for p in ok for c in p}
        for p in no:
            for c in p:
                if c not in inok: bad.add((c,lv,r[c]))
    return bad
out=Counter(); flagged=[]
for ed in ('1st','2nd'):
    for p in (R/ed/'verdict').glob('*.json'):
        i=p.stem; v=json.loads(p.read_text()); placed=not v['declined']
        bp=A/ed/'box_numbers'/f'{i}.json'
        if not bp.exists(): continue
        b=json.loads(bp.read_text())['answer'] or []
        reads={(x['corner'],x['level']):x['km'] for x in b}
        if sum(v is not None for v in reads.values())<2: continue
        q={c:x['px'] for c,x in json.loads((A/ed/'corners'/f'{i}.json').read_text())['answer'].items()}
        w=math.dist(q['NW'],q['NE']); mpx=14.3 if w<3500 else 8.47
        bad=check(q,reads,mpx)
        out[('placed' if placed else 'stopped', 'sheets with reads')]+=1
        out[('placed' if placed else 'stopped','reads')]+=sum(v is not None for v in reads.values())
        out[('placed' if placed else 'stopped','flagged reads')]+=len(bad)
        if bad: flagged.append(('placed' if placed else 'STOPPED', ed, N[i], sorted(bad, key=str)))
for k,v in sorted(out.items()): print(k,v)
for f in flagged: print(f)

# placed sheets: is each flagged read wrong against the placed frame?
import sys; sys.path.insert(0,'work/placement')
from vma_place.own_print import want
right=wrong=0; detail=[]
for f in flagged:
    if f[0]!='placed': continue
    ed=f[1]; i=[k for k,n in N.items() if n==f[2] and (R/ed/'verdict'/f'{k}.json').exists()][0]
    a=json.loads((R/ed/'verdict'/f'{i}.json').read_text())['answer']; fr=a['frame']; fr=fr['frame'] if isinstance(fr,dict) else fr
    for c,lv,v in f[3]:
        ok=any(abs(want((c,lv,v),fr,o)-v)<=0.05 for o in ('axes','turned'))
        right+=ok; wrong+=not ok; detail.append((f[2],c,lv,v,'RIGHT (false alarm)' if ok else 'misread'))
print('flagged on placed sheets: misreads',wrong,'| right values (false alarms)',right)
for d in detail: print(d)
