from phrase_fold import *
import subprocess,math,collections
P=Path(__file__)
W={k:w[24:] for k,w in words().items()}
R={k:D[k][25:] for k in W}
def check(rows,masks=(),wds=W,guard=False):
    s=''.join(str(len(w))+' '+' '.join(f'{h} {c}' for h,c in zip(w,rows[k]))+'\n' for k,w in wds.items())
    o=subprocess.check_output([P.parents[1]/'tmp/phrase_sparse.exe']+(['guard'] if guard else []),input=(s+' '.join(map(str,masks))).encode())
    num,*sol=map(int,o.split())
    assert num==(len(masks) or sum(math.comb(63,i) for i in range(5)))
    return sol
def act(m):return [0]*24+[m>>i&1 for i in range(63)]
def ref(rows,m,w=W):
    a=act(m)
    o=fold(w,rows,classes=a)
    if o['collision']:return False
    seen={}
    return all(seen.setdefault(x,a[h])==a[h] for h,x in o['labels'].items())
rng=random.Random(2215)
masks=[sum(1<<h for h in rng.sample(range(63),i%5))for i in range(30)]
for m in masks:
    a=act(m);moves=[rng.sample(range(83),83) for _ in range(2)]
    rows={}
    for k,w in W.items():
        state=list(range(83));rows[k]=[]
        for h in w:
            rows[k].append(state[h-24]);state=[state[i] for i in moves[a[h]]]
    assert check(rows,[m])==[m] and ref(rows,m)
assert check(R,masks)==[m for m in masks if ref(R,m)]
for m in masks:
    a=act(m)
    heads=[2*rng.randrange(18)+v for v in a]
    moves=[]
    for _ in range(2):
        z=list(range(36,83));rng.shuffle(z)
        rest=list(range(36))+z[36:];rng.shuffle(rest)
        moves.append(z[:36]+rest)
    rows={}
    for k,w in words().items():
        state=list(range(83));rows[k]=[]
        for h in w:
            rows[k].append(state[heads[h]]);state=[state[i] for i in moves[a[h]]]
    assert check(rows,[m],words(),True)==[m]
sol=check(R)
print(len(sol),collections.Counter(m.bit_count() for m in sol),sol[:10],flush=True)
full={k:D[k][1:] for k in W}
survive=check(full,sol,words())
guarded=check(full,survive,words(),True) if survive else []
for m in rng.sample(sol,30):
    assert ref(R,m) and ref(full,m,words())==(m in survive)
for m in sol:assert (m>>34^m>>62)&1
suffix_guard=check(R,sol,W,True)
for m in rng.sample(survive,20)+rng.sample(guarded,min(20,len(guarded))):
    o=fold(words(),full,classes=act(m))
    H=set(o['labels'].values())
    assert (m in guarded)==all(o['positions'][k,i+1][c] not in H for k,row in full.items() for i,c in enumerate(row[:-1]))
for bag in (survive,guarded,suffix_guard):
    print(len(bag),collections.Counter(m.bit_count() for m in bag))
    print([[i for i,x in enumerate(act(m)) if x] for m in bag if m.bit_count()==3][:5])
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:digest(p) for p in (C,P,P.with_suffix('.cpp'),P.with_name('phrase_fold.py'))},raw='zero based [25,end) common deck',tested=sum(math.comb(63,i)for i in range(5)),masks_bit0_token24=sol,full_raw1_prefix_ordinary=survive,guard_filter=guarded,suffix_guard=suffix_guard)))
