import itertools
import runpy
from collections import defaultdict
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
GEOM = runpy.run_path(str(HERE.parent/"landing_skip_conditioned_rank/geometry.py"))
P = 83


class BookGeometry(GEOM["Geometry"]):
    def __init__(self,rows,case,windows,which):
        super().__init__(rows,case,windows,which)
        words,_,labels,_,modes = case
        pos = {x:i for i,x in enumerate(labels)}
        middles = defaultdict(set)
        for a,b,c in words.values():
            if a!=c:
                middles[a,c].add(b)
        frames = {w for w in modes}
        for (a,c),seen in middles.items():
            if len(seen)>1 and a in pos and c in pos:
                frames.add((a,min(seen),c))
        self.frames = sorted(frames)
        self.inputs = np.zeros((len(frames),len(pos)),dtype=np.int64)
        for k,(a,b,c) in enumerate(self.frames):
            self.inputs[k,pos[c]] += 1
            self.inputs[k,pos[a]] -= 1

    def certificate(self,selected):
        q = self.space
        changed,outside,embed,current,profile,prov,pivots = q.project(selected)
        on = set(selected)
        scale = np.array([42 if self.modes.get(w) in on else 1 for w in self.frames],dtype=np.int64)
        inputs = self.inputs*scale[:,None]
        effects = inputs@profile%P
        crossing = defaultdict(list)
        for i,e in enumerate(effects):
            if np.any(e):
                crossing[e.tobytes()].append(i)
        book = []
        for j,e in enumerate(effects):
            for i in crossing.get((2*e%P).tobytes(),[])[:3]:
                book.append((i,j))
                if len(book)==96:
                    break
            if len(book)==96:
                break
        groups = defaultdict(list)
        for j,row in enumerate(profile):
            groups[row.tobytes()].append(j)
        same = [pair for v in groups.values() for pair in itertools.combinations(v,2)]
        broken = np.flatnonzero(np.all(self.forms@profile%P==0,axis=1))
        if not book and not same and not len(broken):
            return None
        m = len(q.pairs)
        lift = np.zeros((len(q.kernel)+len(current),m+len(selected)),dtype=np.int64)
        lift[:len(q.kernel),outside] = -q.kernel[:,outside]
        lift[len(q.kernel):,outside] = -current@q.z[:,outside]
        ids = changed+list(range(m,m+len(selected)))
        lift[len(q.kernel)+np.arange(len(ids)),ids] = 1
        expr = (embed[:,pivots]@prov@lift)%P
        expr[:,outside] = (expr[:,outside]+q.z[:,outside])%P
        items = []
        if same:
            x,y = np.array(same).T
            items.append(([(self.labels[i],self.labels[j]) for i,j in same],"pair",expr[x]-expr[y]))
        if len(broken):
            items.append(([(self.other[i][0],self.other[i][1]) for i in broken],"state",self.forms[broken]@expr))
        if book:
            i,j = np.array(book).T
            items.append(([(self.frames[i],self.frames[j]) for i,j in book],"book",(inputs[i]-2*inputs[j])@expr))
        best = None
        for targets,kind,forms in items:
            forms %= P
            size = np.count_nonzero(forms,axis=1)
            for k in np.argsort(size,kind="stable")[:32]:
                co = forms[k]
                support = np.flatnonzero(co)
                reach = set().union(*(q.child_options[i] for i in support if i<self.primary))
                if kind=="book":
                    reach.update(self.modes[word] for word in targets[k] if word in self.modes)
                score = (len(reach),len(support),kind!="book")
                if best is None or score<best[0]:
                    best = score,dict(kind=kind,target=targets[k],weights=[[int(i),int(co[i])] for i in support])
        return best[1]

    def clause(self,selected,proof,blocking):
        origin = set(super().clause(selected,proof,blocking))
        if proof["kind"]=="book":
            for w in proof["target"]:
                if w in self.modes:
                    identifier = self.modes[w]
                    origin.add(-identifier-1 if identifier in selected else identifier+1)
        return tuple(sorted(origin,key=abs))
