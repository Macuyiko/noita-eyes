"""Free unseen root assignments after a fitted seeded XGAK training passage."""
import itertools,json,random
from pathlib import Path
from hashlib import sha256
from pair_seed_calendar import rng,shuffled

HERE=Path(__file__).parent
SRC=HERE.parent/'data/corpus.json'
SYNC=HERE/'seeded_stutter_sync.json'
H5=HERE/'seeded_passage_pack.json'


def narrowed(dom,matching,label,mask):
    choices=dom[label]&mask
    if not choices:return None
    if choices==dom[label]:return dom,matching
    d=dom.copy();d[label]=choices
    if choices>>matching[label]&1:return d,matching
    m=matching.copy();owner={v:i for i,v in enumerate(m)}
    del owner[m[label]]
    seen=0
    def move(c):
        nonlocal seen
        opts=d[c]&~seen
        while opts:
            bit=opts&-opts;opts-=bit
            if bit&seen:continue
            seen|=bit;i=bit.bit_length()-1
            if i not in owner or move(owner[i]):
                owner[i]=c;m[c]=i;return True
        return False
    return (d,m) if move(label) else None


def replay(row,root,rows,cls):
    p=root.copy();out=[]
    for c in row:
        h=p[c];j=cls[h]
        if j<0:break
        out.append(h)
        p=[rows[j][v] for v in p]
    return out


def encrypt(heads,root,rows,cls):
    deck=sorted(range(len(root)),key=root.__getitem__)
    output=[]
    for head in heads:
        output.append(deck[head])
        updated=deck.copy()
        for source,destination in enumerate(rows[cls[head]]):
            updated[destination]=deck[source]
        deck=updated
    return output


def train(p,deck,ends,rows,cls,policy):
    n=len(cls);full=(1<<n)-1;dom=[full]*n
    pos=[deck.index(i) for i in range(n)]
    read={}
    for name,end in ends.items():
        state=list(range(n));read[name]=[]
        for c in p[name][1:end]:
            h=state[pos[c]];j=cls[h];assert j>=0
            read[name].append(h)
            mask=1<<pos[c] if policy=='heads' else sum(1<<i for i in range(n) if cls[state[i]]==j)
            dom[c]&=mask
            state=[rows[j][v] for v in state]
    assert all(mask>>pos[c]&1 for c,mask in enumerate(dom))
    return dom,pos,read


class Horizon:
    def __init__(self,rows,cls,cap):
        self.rows=rows;self.cls=cls;self.cap=cap;self.n=len(cls)
    def run(self,targets,dom,match):
        self.nodes=0
        # The same sequence of outputs and the same root have the same decoding.
        # Process each distinct observed next label once at a shared prefix.
        states=[(pos,tuple(range(self.n))) for pos in targets]
        def dfs(states,d,m):
            self.nodes+=1
            if self.nodes>self.cap:raise TimeoutError
            if not states:return m
            best=None
            for i,(seq,perm) in enumerate(states):
                c=seq[0];options={}
                bits=d[c]
                while bits:
                    b=bits&-bits;bits-=b;j=self.cls[perm[b.bit_length()-1]]
                    if j>=0:options[j]=options.get(j,0)|b
                if not options:return None
                metric=(len(options),len(seq)*-1)
                if best is None or metric<best[0]:best=(metric,i,options)
            _,i,options=best;seq,perm=states[i];c=seq[0]
            group=[s for s,q in states if q==perm and s[0]==c]
            other=[(s,q) for s,q in states if q!=perm or s[0]!=c]
            for j,mask in options.items():
                update=narrowed(d,m,c,mask)
                if update:
                    nxt=tuple(self.rows[j][v] for v in perm)
                    r=dfs(other+[(s[1:],nxt) for s in group if len(s)>1],*update)
                    if r is not None:return r
            return None
        try:
            root=dfs(states,dom,match);status='yes' if root is not None else 'no'
        except TimeoutError:
            root=None;status='unknown'
        if root:
            assert sorted(root)==list(range(self.n))
            for seq in targets:
                heads=replay(seq,root,self.rows,self.cls)
                assert encrypt(heads,root,self.rows,self.cls)==list(seq)
        return dict(status=status,nodes=self.nodes,positions=root)


def controls():
    pr=random.Random(2042);out=[]
    for _ in range(40):
        n=6;rows=[pr.sample(range(n),n) for j in range(2)]
        cls=pr.sample([-1,-1,0,0,1,1],n);root=pr.sample(range(n),n)
        targets=[tuple(pr.choices(range(n),k=4)) for i in range(2)]
        if _%2==0:
            targets=[]
            for j in range(2):
                pos=root.copy();seq=[]
                for t in range(4):
                    c=pr.choice([i for i,h in enumerate(pos) if cls[h]>=0])
                    seq.append(c);pos=[rows[cls[pos[c]]][v] for v in pos]
                targets.append(tuple(seq))
        domain=[pr.randrange(1<<n)|1<<slot for slot in root]
        truth=any(all(domain[c]>>v&1 for c,v in enumerate(m)) and
                  all(len(replay(s,list(m),rows,cls))==len(s) for s in targets)
                  for m in itertools.permutations(range(n)))
        r=Horizon(rows,cls,5000).run(targets,domain,root)
        assert r['status']==('yes' if truth else 'no');out.append(truth)
    return sum(out)


def main():
    oracle=controls()
    p=json.loads(SRC.read_bytes())['full']
    w=json.loads(SYNC.read_bytes())['witness'];strong=json.loads(H5.read_bytes())['results']['27']['full']
    stream=rng(int(w['seed']));rows=[shuffled(83,stream) for j in range(3)];cls=w['classes']
    setups=[('stutter_heads',w['deck'],{'E1':50,'W1':50},'heads'),
            ('stutter_classes',w['deck'],{'E1':50,'W1':50},'classes'),
            ('stutter_H5_heads',strong,{'E1':50,'W1':57,'E2':62},'heads')]
    results={}
    for name,deck,ends,policy in setups:
        d,m,read=train(p,deck,ends,rows,cls,policy)
        search=Horizon(rows,cls,50000)
        tests={}
        for width in range(1,31):
            seq=[tuple(r[1:width+1]) for k,r in p.items() if k not in ends]
            rr=search.run(seq,d,m);tests[width]=rr
            if rr['status']!='yes':break
            for k,hs in read.items():
                new=replay(p[k][1:ends[k]],rr['positions'],rows,cls)
                assert encrypt(new,rr['positions'],rows,cls)==p[k][1:ends[k]]
                assert hs==new if policy=='heads' else [cls[x] for x in new]==[cls[x] for x in hs]
        print(name,sum(v.bit_count()==1 for v in d),width,rr['status'],rr['nodes'],flush=True)
        results[name]=dict(ends=ends,singletons=sum(v.bit_count()==1 for v in d),tests=tests)
    out=dict(results=results,control_fits=oracle,control_total=40,scope='Raw0 header indexing. All ciphertext and prior fit exposed. Training starts raw1. Tests use other panels raw1 through width inclusive. Head schedules fixed where specified, or class-only for N1392; arbitrary completion of common root.',
             hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (SRC,SYNC,H5,HERE/'pair_seed_calendar.py',Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))

if __name__=='__main__':main()
