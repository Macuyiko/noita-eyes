import hashlib, json, random
from pathlib import Path

D=Path(__file__).resolve().parent
FILE=D.parents[1]/'data/corpus.json'
N=83
G=list(range(82,-1,-2))+list(range(1,82,2))
A=[(i+37)%N for i in range(N)]
ALL=(1<<N)-1


def emit(deck,hs):
    out=[]
    for h in hs:
        out.append(deck[h]); deck=[deck[i] for i in (G if h==0 else A)]
    return out


def census(row):
    accepted=[]
    def dfs(t,frame,dom,mask):
        if t==len(row):
            slots={}
            def place(c,used):
                opts=dom[c]
                while opts:
                    b=opts&-opts;opts^=b;s=b.bit_length()-1
                    if s in used:continue
                    used.add(s)
                    if s not in slots or place(slots[s],used):slots[s]=c;return True
                return False
            if not all(place(c,set()) for c in sorted(dom,key=lambda c:dom[c].bit_count())):return
            rest=iter(sorted(set(range(N))-set(slots.values())));deck=[slots[i] if i in slots else next(rest) for i in range(N)];physical=deck[:];heads=[]
            for i,c in enumerate(row):
                h=physical.index(c);assert h<37 and (h==0)==bool(mask>>i&1);heads.append(h);physical=[physical[j] for j in (G if h==0 else A)]
            assert emit(deck,heads)==row;accepted.append(mask);return
        c=row[t]
        for trig,allowed,move in [(0,sum(1<<s for s in frame[1:37]),A),(1,1<<frame[0],G)]:
            v=dom.get(c,ALL)&allowed
            if v:dfs(t+1,[frame[j] for j in move],{**dom,c:v},mask|trig<<t)
    dfs(0,list(range(N)),{},0);return sorted(accepted)


def main():
    raw=FILE.read_bytes();data=json.loads(raw)['full'];assert sum(map(len,data.values()))==1036 and data['W4'][1:21]==data['E5'][1:21]
    rows=[data['W4'][21:34],data['E5'][21:33]];rng=random.Random(118890);rho=rng.sample(range(N),N);datasets=[('Eyes',rows,None),('rename',[[rho[c] for c in r] for r in rows],None)];keys=[]
    for j in range(2):
        deck=rng.sample(range(N),N);hs=[[0 if rng.random()<.2 else rng.randrange(1,37) for _ in r] for r in rows];datasets.append((f'plant{j}',[emit(deck,h) for h in hs],[sum((v==0)<<i for i,v in enumerate(h)) for h in hs]));keys.append(hashlib.sha256(bytes(deck+sum(hs,[]))).hexdigest())
    res={}
    for name,target,truth in datasets:
        a,b=map(census,target);assert truth is None or truth[0] in a and truth[1] in b
        # Same root, differing first labels imply not both trigger; if both
        # ordinary then the second state coincides, hence flag equality iff
        # the shared second card triggers (only impose equality for same card).
        def ok(x,y):
            return not (target[0][0]!=target[1][0] and x&y&1) and not ((x|y)&1==0 and target[0][1]==target[1][1] and (x^y)&2)
        from collections import Counter
        aa,bb=Counter(x&3 for x in a),Counter(y&3 for y in b);pairs=sum(v*w for x,v in aa.items() for y,w in bb.items() if ok(x,y));assert truth is None or ok(*truth)
        res[name]=dict(arms=[len(a),len(b)],cartesian=len(a)*len(b),after_two_columns=pairs,mask_hashes=[hashlib.sha256(b''.join(x.to_bytes(2,'little') for x in seq)).hexdigest() for seq in (a,b)]);print(name,res[name]['arms'],res[name]['cartesian'],pairs)
    assert res['Eyes']==res['rename'];(D/'result.json').write_text(json.dumps(dict(cases=res,keys=keys,coordinates='zero-based raw header-inclusive half-open',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (FILE,Path(__file__),D/'PLAN.md')}),indent=2))


if __name__=='__main__':main()
