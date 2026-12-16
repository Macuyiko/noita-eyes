from route_safe import wt,run,D,C,P as source,ProcessPoolExecutor
from pathlib import Path
import random,json,hashlib
P=Path(__file__);orig=wt.build
import route_safe
class Longer(route_safe.Cadical195):
    def conf_budget(self,n):super().conf_budget(180000)
route_safe.Cadical195=Longer
def test(job):
    d,plant=job
    def custom(rows,dist):
        f,card=orig(rows,dist)
        events=[cl[2] for cl in f if len(cl)==3 and cl[0]<-166 and cl[1]==-84]
        assert len(events)==sum(map(len,rows))
        it=iter(events);heads={}
        for row in rows:
            g=next(it)
            for t in range(1,len(row)):
                x=next(it);ls=heads.setdefault(tuple(row[1:t+1]),[])
                for h,y in ls:
                    for m in (-1,1):
                        f.extend(([m*g,m*h,-x,y],[m*g,m*h,x,-y]))
                ls.append((g,x))
        return f,card
    if plant:
        # Construct safe deterministic prefix policies, using the target's prefix tree for input shape.
        rng=random.Random(22100+d)
        H={0}
        for h in rng.sample(range(2,82),80):
            if h!=d and h-1 not in H and h+1 not in H:H.add(h)
        root=rng.sample(range(83),83)
        lookup={};mapped={};flags=[]
        for k,r in D.items():
            state=root[:];h=sorted(H-{0})[len(mapped)]
            out=[state[h]];g=len(mapped)%2;flags.append(g);mapped[k]=out
            if g:state[0],state[d]=state[d],state[0]
            state=state[1:]+state[:1]
            for i in range(1,len(r)):
                h=rng.choice(sorted(H)) if i>25 else sorted(H)[r[i]%len(H)]
                out.append(state[h])
                b=lookup.setdefault((g,tuple(out[1:])),rng.choice([z for z in range(2) if ((d-h if z and h in (0,d) else h)-1)%83 not in H]))
                flags.append(b)
                if b:state[0],state[d]=state[d],state[0]
                state=state[1:]+state[:1]

        def pinned(rows,dist):
            f,card=custom(rows,dist)
            events=[cl[2] for cl in f if len(cl)==3 and cl[0]<-166 and cl[1]==-84]
            for i,c in enumerate(root):f.extend(([card(i,c)],[i+1 if i in H else -1-i]))
            for i,b in zip(events,flags):f.append([i if b else -i])
            return f,card
        saved=D.copy();D.update(mapped);wt.build=pinned
    else:wt.build=custom
    out=run((0,d,False))
    if job[1]:
        D.update(saved);assert out['status']=='True'
    out['job']=job
    if out['status']=='True':
        bit=iter(out['key'][2]);tape={}
        for row in (mapped if job[1] else D).values():
            g=next(bit)
            for i in range(1,len(row)):
                v=next(bit);assert tape.setdefault((g,tuple(row[1:i+1])),v)==v
        out['prefixes']=len(tape)
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pool:
        out=list(pool.map(test,[(d,p) for p in (True,False) for d in range(2,10)]))
    files=[C,source,P,Path(wt.__file__)]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},coordinates='all nine raw start 0 to end',results=out))+'\n')

