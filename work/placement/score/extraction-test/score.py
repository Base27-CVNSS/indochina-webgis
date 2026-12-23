import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
import ext as E,json,numpy as np
from scipy.spatial import cKDTree
C=E.C; M=E.M; N=json.load(open('work/placement/inputs/sheet-names.json'))['names']; sh=np.array([505.,-13.])
base={s:o for s,o in E.AM.load(C.OUT/'read').items() if s not in C.TWICE}; B=C.supported(base)
def swap(i,m):
    f=E.S/'out'/f'{m}-{i}.json'
    if not f.exists(): return None
    new=json.loads(f.read_text()); assert len(new)==len(base[i]); return [dict(at=q['at'],rivers=q['rivers'],hills=n['hills']) for q,n in zip(base[i],new)]
def full(i,o):
    A=[(q['at'],q[w],s==i,w) for s in base if C.ED[s]==C.ED[i] and (s==i or near(s,i)) for q in (o if s==i else base[s]) for w in ('rivers','hills') if q[w]]
    if not A: return np.empty((0,2)),np.empty(0),0
    p,v,own,k=[np.array([x[j] for x in A]) for j in range(4)]; J=np.where(own)[0]
    if not len(J): return np.empty((0,2)),np.empty(0),0
    T=cKDTree(p); keep=np.array([j for j in J if (np.hypot(*(v[T.query_ball_point(p[j],9000)]-v[j]).T)<=500).sum()-1>=2],int)
    return v[keep],k[keep],len(J)
at={s:np.array([q['at'] for q in o]) if o else np.empty((0,2)) for s,o in base.items()}
def near(s,i): return len(at[s])>0 and np.hypot(*(at[s].mean(0)-at[i].mean(0)))<150000
def err(v): return float(np.median(np.hypot(*(v+sh).T))) if len(v)>=3 else None
t=[i for i in E.FAR+E.GOOD+E.UN if i in B]; print('same as the original rule on the old readings:',sum(len(full(i,base[i])[0])==len(B[i][0]) and full(i,base[i])[2]==B[i][2] for i in t),'of',len(t))
# support uses the other sheets' readings as they were
rows={}
for lab,I,m in(('far soft',E.FAR,'soft'),('good soft',E.GOOD,'soft'),('good thin',E.GOOD,'thin'),('unmeasured soft',E.UN,'soft')):
    R=[]
    for i in I:
        o=swap(i,m)
        if o is None: continue
        v,k,n=full(i,o); h=v[k=='hills']; b=B.get(i,(np.empty((0,2)),np.empty(0),0)); 
        R.append(dict(i=i,name=N.get(i),old=M[i].get('error_m'),relief_old=err(b[0][b[1]=='hills']),relief=err(h),n_h=len(h),ok=bool(len(v)>=3 and len(v)>=.5*n),e=err(v),given=sum(q['hills'] is not None for q in o),given_old=sum(q['hills'] is not None for q in base[i]),sq=len(o),share=(len(v),n)))
    rows[lab]=R
    if not R: continue
    r=[x for x in R if x['relief'] is not None]; f=[x for x in R if x['ok']]
    print(f"{lab}: {len(R)} of {len(I)} | relief alone answers {len(r)} (old {sum(x['relief_old'] is not None for x in R)}), over 600: {sum(x['relief']>600 for x in r)} | full rule: measured {len(f)}, over 600: {sum(x['e']>600 for x in f)}, median {np.median([x['e'] for x in f]) if f else None} | squares with relief reading {sum(x['given'] for x in R)/sum(x['sq'] for x in R):.2f} (old {sum(x['given_old'] for x in R)/sum(x['sq'] for x in R):.2f})")
for x in rows['far soft']:
    if x['relief'] is None or x['relief']<=600 or not x['ok'] or x['e']<=600: print('  far, check:',x['name'],{k:x[k] and round(x[k]) if k!='share' and k!='ok' else x[k] for k in('old','relief_old','relief','n_h','e','ok','share')})
for lab in('good soft','good thin'):
    for x in rows[lab]:
        if (x['ok'] and x['e']>600) or (x['relief'] or 0)>600: print('  ',lab,x['name'],x['old'] and round(x['old']),'->',x['e'] and round(x['e']),'relief',x['relief'] and round(x['relief']),x['ok'])
json.dump(rows,open(E.S/'rows.json','w'))
