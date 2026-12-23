"""How much of the ground check can the machine take? Development; table in docs/research/blind-test-cleared.md. Same environment as blind_cleared.py."""
import sys,json; sys.argv=["x","none"]
import blind_cleared as C, numpy as np
from collections import Counter,defaultdict
from scipy.stats import binomtest as b
t={s:c for ed in ("1st","2nd") for s,c in C.triage(ed).items()}; print("groups",Counter(t.values()),"no reading",[C.P_.name[s] for s in C.P_.edge if s not in t].__len__())
pts=defaultdict(list)
for f in (*C.T.SHOWN,"blind-targeted","blind-survey","blind-cleared"):
    for s,v in json.loads((C.M.ROOT/f/"points.json").read_text())["sheets"].items():
        if s in C.P_.edge and s in t: pts[s]+=v["pairs"]
m={s:float(np.median(C.T.misses(C.placed(C.P_.ed[s],s),p))) for s,p in pts.items() if len(p)>=2}
tot=0;R={}
for g in ("cleared","person","flagged"):
    x=[m[s] for s in m if t[s]==g]; k=sum(v>600 for v in x); ci=b(k,len(x)).proportion_ci(method="exact"); n=sum(c==g for c in t.values()); R[g]=n*k/len(x)
    print(g,"sheets",n,"measured",len(x),"median",round(np.median(x)),"over 600",k,f"{100*k/len(x):.1f}% ({100*ci.low:.1f}-{100*ci.high:.1f})","expected bad",round(R[g],1),"unmeasured",n-len(x))
print("share of bad sheets in the human part",round((R["person"]+R["flagged"])/sum(R.values()),2)); print("cleared over 600:",[(C.P_.name[s],round(v)) for s,v in m.items() if t[s]=="cleared" and v>600])
