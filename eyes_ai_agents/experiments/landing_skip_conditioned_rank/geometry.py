import itertools
import runpy
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
CORE = runpy.run_path(str(HERE.parent/"landing_skip_low_rank/run.py"))
P = 83


def state_rows(rows,windows):
    result = []
    for w in windows:
        (a,p,q),(b,r,s) = w["cells"]
        x,y = rows[a][p:q],rows[b][r:s]
        for j,((first,second),(other,following)) in enumerate(zip(
                itertools.pairwise(x),itertools.pairwise(y),strict=True)):
            # q[following]-q[second] - q[other]+q[first].
            result.append((w["policy"],j,((second,-1,following),(first,-1,other))))
    return result


class Geometry:
    def __init__(self,rows,case,windows,which):
        _,pairs,labels,available,modes = case
        self.primary = len(pairs)
        self.pairs = pairs
        self.modes = modes
        all_rows = state_rows(rows,windows)
        self.fixed = [value for group,_,value in all_rows if group==which]
        self.other = [(group,j,value) for group,j,value in all_rows if group!=which]
        self.space = CORE["Quotient"](pairs+self.fixed,labels,available,modes)
        self.labels = labels
        rank_id = {x:i for i,x in enumerate(labels)}
        n = len(labels)
        self.forms = np.zeros((len(self.other),n),dtype=np.int64)
        for i,(_,_,((a,_,c),(b,_,d))) in enumerate(self.other):
            for x,v in [(a,-1),(c,1),(b,1),(d,-1)]:
                self.forms[i,rank_id[x]] += v

    def certificate(self,selected):
        q = self.space
        changed,outside,embed,current,profile,prov,pivots = q.project(selected)
        blocks = {}
        for i,row in enumerate(profile):
            blocks.setdefault(row.tobytes(),[]).append(i)
        collisions = [p for group in blocks.values() for p in itertools.combinations(group,2)]
        broken = np.flatnonzero(np.all((self.forms@profile)%P==0,axis=1))
        if not collisions and not len(broken):
            return None
        m = len(q.pairs)
        lift = np.zeros((len(q.kernel)+len(current),m+len(selected)),dtype=np.int64)
        lift[:len(q.kernel),outside] = -q.kernel[:,outside]
        lift[len(q.kernel):,outside] = -current@q.z[:,outside]
        ids = changed+list(range(m,m+len(selected)))
        lift[len(q.kernel)+np.arange(len(ids)),ids] = 1
        expr = (embed[:,pivots]@prov@lift)%P
        expr[:,outside] = (expr[:,outside]+q.z[:,outside])%P
        props = []
        if collisions:
            x,y = np.array(collisions).T
            props.append(([(self.labels[a],self.labels[b]) for a,b in collisions],"pair",(expr[x]-expr[y])%P))
        if len(broken):
            props.append(([(self.other[i][0],self.other[i][1]) for i in broken],"state",self.forms[broken]@expr%P))
        best = None
        for values,kind,forms in props:
            weights = (forms!=0).sum(axis=1)
            for i in np.argsort(weights,kind="stable")[:32]:
                co = forms[i]
                support = np.flatnonzero(co)
                mode_inputs = set().union(*(q.child_options[j] for j in support if j<self.primary))
                size = (len(mode_inputs),len(support))
                if best is None or size<best[0]:
                    best = size,dict(kind=kind,target=values[i],weights=[[int(j),int(co[j])] for j in support])
        return best[1]

    def clause(self,selected,proof,blocking):
        end = len(self.space.pairs)
        rank = []
        for row,mult in proof["weights"]:
            if row<self.primary:
                rank.append([row,mult])
            elif row>=end:
                rank.append([self.primary+row-end,mult])
        return blocking(self.pairs,self.modes,selected,dict(weights=rank))
