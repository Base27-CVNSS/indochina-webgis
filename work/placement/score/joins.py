import json,glob,math,csv,collections,sys,os
D=os.path.dirname(os.path.abspath(__file__))
names={}
def rows(o):
    if isinstance(o,dict):
        if 'id' in o and 'name' in o: names[o['id']]=o['name']
        for v in o.values(): rows(v)
    elif isinstance(o,list):
        for v in o: rows(v)
b=json.load(open('~/Work/Projects/vma-snapshots/261221-100k-live-before-run-f.json')); 
for k in ('1st','2nd'):
    if k in b: rows(b[k].get('rows',b[k]))
st={r['sheet']:r for r in csv.DictReader(open('runs/modules-2026-12-21-g/sheets.tsv'),delimiter='\t')}
S={}
for d in ('publish-run-f/auto','publish-run-f/help','publish-run-f/lines','publish-two'):
    for f in glob.glob(d+'/*.json'):
        i=os.path.basename(f)[:-5]
        if len(i)!=36: continue
        try: it=json.load(open(f)); it=(it.get('items') or [it])[0]; P=it['body']['features']
        except Exception as e: print('skip',f,e); continue
        P=[(x['geometry']['coordinates'],x['properties']['resourceCoords']) for x in P]
        cx=sum(p[1][0] for p in P)/len(P); cy=sum(p[1][1] for p in P)/len(P)
        C={}
        for g,r in P:
            k=('N' if r[1]<cy else 'S')+('W' if r[0]<cx else 'E'); q=abs(r[0]-cx)+abs(r[1]-cy)
            if k not in C or q>C[k][2]: C[k]=(g,r,q)
        S[i]=dict(src=d.split('/')[-1],n=len(P),C=C)
print(len(S),collections.Counter((s['src'],s['n']) for s in S.values()))
def xy(g,lat0): return (g[0]*111320*math.cos(math.radians(lat0)),g[1]*110700)
def dist(a,b): return math.hypot((a[0]-b[0])*111320*math.cos(math.radians(a[1])),(a[1]-b[1])*110700)
for i,s in S.items():
    C=s['C']; s['name']=names.get(i,'?'); r=st.get(i,{}); s['ed']=r.get('edition','?'); s['edge']=r.get('edge_checked','?'); s['size']=r.get('size','?')
    if len(C)==4: s['warp']=tuple((C['NW'][1][k]-C['NE'][1][k]+C['SE'][1][k]-C['SW'][1][k])/4 for k in (0,1)); s['w']=math.hypot(*s['warp'])
J=[]
ids=list(S)
for a in range(len(ids)):
    for b_ in range(a+1,len(ids)):
        A,B=S[ids[a]],S[ids[b_]]
        if A['ed']!=B['ed']: continue
        for ka,(ga,_,_) in A['C'].items():
            for kb,(gb,_,_) in B['C'].items():
                if ka!=kb and abs(ga[0]-gb[0])<.03 and abs(ga[1]-gb[1])<.03:
                    d=dist(ga,gb)
                    if d<1500: J.append((d,(gb[0]-ga[0])*111320*math.cos(math.radians(ga[1])),(gb[1]-ga[1])*110700,ids[a],ka,ids[b_],kb))
json.dump(dict(S={i:{k:v for k,v in s.items() if k!='C'}|{'C':{k:(c[0],c[1]) for k,c in s['C'].items()}} for i,s in S.items()},J=J),open(D+'/joins.json','w'))
