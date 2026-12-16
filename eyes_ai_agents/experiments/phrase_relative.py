from phrase_fold import *
import collections
W=words()
def cycle(p):
    seen=set();c=[]
    for i in range(len(p)):
        if i not in seen:
            j=i;d=[]
            while j not in seen:
                seen.add(j);d.append(j);j=p[j]
            if len(d)>1:c.append(tuple(d))
    return sorted(c,key=len)
def shape(p):return tuple(map(len,cycle(p)))
def comp(p,q):return [p[x] for x in q]
def inv(p):return [p.index(x)for x in range(len(p))]
def extend(s,pins):
    if any((x in s)!=(y in s) or (x==y)==(x in s) for x,y in pins.items()):return
    l=sorted(s-set(pins))
    for r in itertools.permutations(sorted(s-set(pins.values()))):
        m=pins|dict(zip(l,r))
        if all(m[x]!=x for x in s):yield [m.get(x,x) for x in range(83)]
def candidates():
    a,b=[dict(zip(D['W1'][i:j],D['E1'][i:j]))for i,j in [(29,50),(51,57)]]
    moved=lambda m:{x for i,j in m.items() if i!=j for x in (i,j)}
    u=moved(a);v=moved(b)-u
    assert len(u)==7 and len(v)==8
    for extra in sorted(v):
        for p in extend(u|{extra},a):
            for delta in extend((v-{extra})|{51},{p[x]:y for x,y in b.items()}):
                yield p,delta
if __name__=='__main__':
    c=list(candidates())
    print(len(c),collections.Counter(shape(p)for p,d in c if shape(p)==shape(d)))
import subprocess
Z=Path(__file__)
S=Z.with_name('phrase_sparse.json')
M=json.loads(S.read_text())['guard_filter']
def act(m,h):return 0 if h<24 else m>>(h-24)&1
def times(m):return [i for i in range(56)if act(m,W['W1'][i])!=act(m,W['E1'][i])]
M=[m for m in M if len(times(m))==3]
assert len(M)==54
a,b=[dict(zip(D['W1'][i:j],D['E1'][i:j]))for i,j in [(29,50),(51,57)]]
blocks=[(20,26,51,31),(79,59,5),(25,40),(54,65),(77,24),(64,3)]
edges=[e for g in blocks for e in itertools.combinations(g,2)]
assert sum(len(g)-1 for g in blocks)==9 and all(x==y or any(x in g and y in g for g in blocks) for x,y in list(a.items())+list(b.items()))
def perms():
 for comb in itertools.combinations(edges,3):
  if len(set(sum(comb,())))!=6:continue
  p=list(range(83))
  for x,y in comb:p[x]=y;p[y]=x
  yield p
L=list(perms())
F=[(f,g,h)for f in L for g in L if all(g[f[x]]==y for x,y in a.items())for h in L if all(h[g[f[x]]]==y for x,y in b.items())]
assert len(F)==126 and not list(candidates())
def case(rows,ms,fs):
 return '\n'.join([str(len(w))+' '+' '.join(f'{h} {c}'for h,c in zip(w,rows[k]))for k,w in W.items()]+[f'{len(ms)} {len(fs)}',' '.join(map(str,ms))]+[' '.join(map(str,p))for f in fs for p in f])
rng=random.Random(2217)
cases=[]
for m in rng.sample(M,12):
 heads=[2*rng.randrange(18)+act(m,h) for h in range(87)]
 z=list(range(36,83));rng.shuffle(z);rest=list(range(36))+z[36:];rng.shuffle(rest)
 A=inv(z[:36]+rest);R=list(range(83));v=rng.sample(range(36),6)
 for x,y in zip(v[::2],v[1::2]):R[x]=y;R[y]=x
 moves=[A,comp(A,R)]
 rows={};fs=[]
 for k,w in W.items():
  loc=list(range(83));rows[k]=[]
  for i,h in enumerate(w):
   if k=='E1' and i in times(m):fs.append(comp(inv(loc),comp(R,loc)))
   rows[k].append(loc.index(heads[h]));loc=comp(moves[act(m,h)],loc)
 cases.append(case(rows,[m],[fs]))
allm=json.loads(S.read_text())['guard_filter']
flag=[0 if any(x in g for g in blocks) else -1 for x in range(83)]
cases.append(case({k:D[k][1:]for k in W},allm,[[flag]*3]))
cases.append(case({k:D[k][1:]for k in W},M,F))
raw=subprocess.check_output([Z.parents[1]/'tmp/phrase_relative.exe'],input=(str(len(cases))+'\n'+'\n'.join(cases)).encode()).decode().splitlines()
print(collections.Counter(raw[-2]),collections.Counter(raw[-1]))
assert raw[:-2]==['3']*12 and len(raw[-1])==len(M)*len(F)
print(len({i//len(F) for i,x in enumerate(raw[-1]) if x=='3'}))
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
Z.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:digest(p) for p in (C,S,Z,Z.with_suffix('.cpp'),Z.with_name('phrase_fold.py'),Z.with_name('phrase_finite.cpp'))},raw='zero based [1,end) common deck',masks=M,changes=[[cycle(p) for p in f] for f in F],status=raw)))
