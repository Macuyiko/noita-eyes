from phrase_ablate import *
Z=Path(__file__)
w=make('core');rows={k:D[k][1:]for k in w}
class Screen:
    def __init__(self,w,rows):
        self.p=subprocess.Popen([Z.parents[1]/'tmp/phrase_gap.exe'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.n=max(map(max,w.values()))+1
        self.p.stdin.write(str(len(w))+'\n')
        for k,r in w.items():
            assert len(r)==len(rows[k]) and all(x!=y for x,y in zip(rows[k],rows[k][1:]))
            self.p.stdin.write(str(len(r))+' '+' '.join(f'{h} {c}'for h,c in zip(r,rows[k]))+'\n')
        self.p.stdin.flush()
    def __call__(self,ordinary,guard=True):
        m=bytearray(b'0'*self.n)
        for h in ordinary:m[h]=49
        self.p.stdin.write(m.decode()+str(int(guard))+'\n');self.p.stdin.flush()
        v=self.p.stdout.readline().strip();assert v in ('0','1')
        return v=='1'
    def close(self):
        self.p.stdin.close();assert self.p.wait()==0
def shrink(s,a,guard,rng):
    order=sorted(a);rng.shuffle(order)
    for size in (32,8,2,1):
        for i in range(0,len(order),size):
            b=a.difference(order[i:i+size])
            if len(b)<len(a) and not s(b,guard):a=b
        order=[x for x in order if x in a]
    return a
def fit(w,s,guard,forbid,budget,seed,clauses=None):
    if clauses is None:clauses=[]
    rng=random.Random(seed)
    wt=collections.Counter(itertools.chain(*w.values()))
    def pick(left,picked):
        clause=None
        for c in clauses:
            if not picked.isdisjoint(c):continue
            av=[h for h in c if h not in forbid and wt[h]<=left]
            if not av:return None
            if clause is None or len(av)<len(clause):clause=av
        if clause is None:return picked
        for h in sorted(clause,key=lambda z:(wt[z],z)):
            res=pick(left-wt[h],picked|{h})
            if res is not None:return res
    for _ in range(500):
        p=pick(budget,set())
        if p is None:return None
        a=set(wt)-p
        if s(a,guard):return sorted(p)
        c=shrink(s,a,guard,rng)
        clauses.append(sorted(c))
    raise RuntimeError('clause cap')
if __name__=='__main__':
    s=Screen(w,rows)
    for guard in (True,False):
        cs=[]
        for forbid in (set(),set(w['W1'][59:63])):
            for b in range(6):
                r=fit(w,s,guard,forbid,b,2220,cs)
                print(guard,forbid,b,r,len(cs),flush=True)
                if r is not None:break
        print(cs[:6])
    s.close()
