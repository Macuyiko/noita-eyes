"""Fold equations on six free permutations. Materialize alternate keys for individual cells."""
from phrase_trio import gen,replay,D,C,F,P,Q,Path,json,random,hashlib
import collections,itertools
from concurrent.futures import ProcessPoolExecutor
A=Path(__file__);J=Q.with_suffix('.json');M=json.loads(F.read_bytes())['maps']
R=json.loads(J.read_bytes())['results'][0];L=R['key']['lengths']
pr=Q.with_name('phrase_predict.json')
called=json.loads(pr.read_bytes())['results'][1]['pred']
base='UGSNIA'
def inv(w):return w.swapcase()[::-1]
def simplify(w):
    s=''
    for x in w:s=s[:-1] if s and s[-1]==x.swapcase() else s+x
    return s
W={x:x for x in base}
for k,a,b,c in [('V','U','G',''),('H','G','V','U'),('T','S','H','G'),('K','H','T','S'),('J','I','N','S'),('L','J','N','S'),('B','A','N','S')]:
    W[k]=simplify(inv(W.get(c,''))+W[a]+W[b])
def extend(M):
    maps={**M,**{k.lower():[r.index(i) for i in range(83)] for k,r in M.items()}}
    out={}
    for k,w in W.items():
        v=list(range(83))
        for x in w:v=[maps[x][i] for i in v]
        out[k]=v
    return out
assert extend({k:M[k] for k in base})==M
def constraints():
    w,e,z=D['W1'],D['E2'],D['E1']
    return {'N':(z[34:59],z[62:87]),'I':(w[29:50],z[29:50]),'J':(w[61:80],z[59:78]),'L':(w[91:],z[87:]),'A':(w[51:57],z[51:57]),'B':(w[81:87],z[79:85]),'U':(w[25:29],w[57:61]),'V':(e[25:34],e[62:71]),'G':(w[29:57],e[34:62]),'H':(w[61:87],e[71:97]),'S':(w[34:61],w[64:91]),'T':(e[39:71],e[74:106]),'K':(w[91:],e[106:])}
class Graph:
    def __init__(self):
        self.adj=[{} for _ in range(83)];self.parent=list(range(83));self.log=[]
    def find(self,i):
        while i!=self.parent[i]:i=self.parent[i]
        return i
    def merge(self,u,v):
        q=[(u,v)]
        while q:
            a,b=q.pop();a=self.find(a);b=self.find(b)
            if a==b:continue
            if a>b:a,b=b,a
            if b<83:return False
            self.parent[b]=a;self.log.append((b,None))
            for x,j in self.adj[b].items():
                if x in self.adj[a]:q.append((j,self.adj[a][x]))
                else:self.adj[a][x]=j;self.log.append((a,x))
        return True
    def undo(self,p):
        while len(self.log)>p:
            i,x=self.log.pop()
            if x is None:self.parent[i]=i
            else:del self.adj[i][x]
    def require(self,u,v,w):
        for x in w:
            u=self.find(u)
            if x not in self.adj[u]:
                j=len(self.adj);self.adj.append({x.swapcase():u});self.adj[u][x]=j;self.parent.append(j)
            u=self.adj[u][x]
        return self.merge(u,v)
    def finish(self,rng,old):
        recolor={}
        for a,(x,y) in old.items():
            for i,(u,v) in enumerate(zip(x,y)):
                z=constraints_now[a][0][i]
                for c in W[a]:
                    u=M[c][u] if c.isupper() else M[c.upper()].index(u)
                    z=self.find(self.adj[z][c])
                    if z>=83:recolor[z]=u
        for z in sorted(recolor,key=lambda j:-len(self.adj[j])):
            if self.find(z)!=z:continue
            p=len(self.log)
            if not self.merge(z,recolor[z]):self.undo(p)
        order=list(range(83,len(self.adj)));rng.shuffle(order)
        order.sort(key=lambda i:-len(self.adj[i]))
        for i in order:
            if self.parent[i]!=i:continue
            opts=list(range(83));rng.shuffle(opts)
            opts.sort(key=lambda j:len(self.adj[j].keys() & self.adj[i].keys()))
            for j in opts:
                p=len(self.log)
                if self.merge(i,j):break
                self.undo(p)
            else:return
        m={}
        for x in base:
            free=[i for i in range(83)if x.lower() not in self.adj[i]];rng.shuffle(free)
            m[x]=[self.find(a[x]) if x in a else free.pop() for a in self.adj[:83]]
            assert sorted(m[x])==list(range(83))
        return extend(m)
def alt(site):
    global constraints_now
    prev=constraints()
    k,i=site;old=D[k][i];rng=random.Random(2214+1000*list(D).index(k)+i)
    options=list(range(83));rng.shuffle(options)
    try:
        for j,c in enumerate(options):
            if c==old:continue
            D[k][i]=c
            g=Graph()
            if not all(g.require(u,v,W[a])for a,(x,y)in constraints().items()for u,v in zip(x,y)):continue
            constraints_now=constraints()
            m=g.finish(rng,prev)
            if not m:continue
            assert all(m[a][u]==v for a,(x,y)in constraints().items() for u,v in zip(x,y))
            key=gen(m,random.Random(2213),L)
            if key:
                assert replay(key)==R['tape']
                return dict(site=site,old=old,new=c,index=j,key=key,sha=hashlib.sha256(json.dumps(key).encode()).hexdigest())
        return dict(site=site)
    finally:D[k][i]=old
if __name__=='__main__':
    jobs=[(k,i)for k in R['tape']for i in range(1,len(D[k])) if str((k,i)) not in called]
    with ProcessPoolExecutor(10) as pool:out=list(pool.map(alt,jobs))
    print(len(out),[e['site']for e in out if 'key' not in e])
    A.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in [A,C,P,Q,J,F,pr]},coordinates='raw body 1..end, W1 E2 E1',results=out))+'\n')
