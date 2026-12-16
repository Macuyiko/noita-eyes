from branch_phase import *
import random,subprocess
file=Path(__file__)
lo,hi=1514764800,1640995200
assert list(D)[0]=='E1'
def deal(seed,inverse):
    r=[seed]
    for _ in range(30):r.append((r[-1]*16807)%2147483647)
    r.extend(r[:3])
    while len(r)<426:r.append((r[-31]+r[-3])%2**32)
    if seed==1:assert [x>>1 for x in r[344:349]]==[1804289383,846930886,1681692777,1714636915,1957747793]
    d=list(range(83))
    for j,x in zip(range(82,0,-1),r[344:]):
        z=(x//2)%(j+1);d[j],d[z]=d[z],d[j]
    return [d.index(i)for i in range(83)]if inverse else d
def encode(d,S,seq):
    p=None;ct=[]
    for h in seq:
        ct.append(d[h])
        if p!=None:d[h],d[p]=d[p],d[h]
        d=d[-S:]+d[:-S];p=h
    return ct
def depth(d,S,row,heads):
    tape=[]
    for c in row:
        h=d.index(c)
        if (h+S)%83 in heads or (h-S)%83 in heads:return len(tape)
        if tape:
            p=tape[-1];d[p],d[h]=d[h],d[p]
        tape.append(h);heads.add(h)
        d=d[-S:]+d[:-S]
    return len(tape)
def make_input(d,start,end):
    return '\n'.join([f'{start} {end}']+[' '.join(map(str,[len(r)]+r))for r in d.values()])+'\n'
def scan(d,start,end):
    return subprocess.check_output(['tmp/lag_seed.exe'],input=make_input(d,start,end),text=True)
def plant(seed,mode,frame,S):
    rng=random.Random(seed)
    H=[(2*i*S+3)%83 for i in range(37)]
    deck=deal(seed,mode);tree={};out={}
    for k,r in D.items():
        pt=[];path=()
        for c in r[frame:]:
            if path not in tree:tree[path]=rng.sample(H,len(H)),{}
            pool,child=tree[path]
            if c not in child:child[c]=pool.pop()
            pt.append(child[c]);path+=(c,)
        ct=encode(deck[:],S,pt)
        out[k]=r[:frame]+ct
    return out
def controls():
    assert deal(1,False)!=deal(1,True)
    cases=[]
    for i,(mode,frame)in enumerate(itertools.product(range(2),repeat=2)):
        seed=[lo,1569024119,1602460837,hi-1][i]
        S=[1,38,64,82][i]
        d=plant(seed,mode,frame,S)
        start=min(hi-1024,max(lo,seed-493))
        output=scan(d,start,start+1024)
        assert f'hit {seed} {mode} {frame} {S}' in output.splitlines()
        cases.append(output)
    for i in [lo,hi-1]:
        res=scan(D,i,i+1)
        for line in res.splitlines():
            _,mode,frame,n,seed,S,hits,full=line.split()
            assert max(depth(deal(i,int(mode)),s,D['E1'][int(frame):],set())for s in range(1,83))==int(n)
    return cases
if __name__=='__main__':
    cases=controls();print('passed',len(cases))
    for i in [0,1]:
        assert len({line.split()[2] for line in cases[i].splitlines() if line.startswith('best')})==2
    text=Path('tmp/lag_seed.txt').read_text()
    assert Path('tmp/lag_seed1640995200.in').read_text()==make_input(D,lo,hi)
    assert len(text.splitlines())==4
    for line in text.splitlines():
        _,mode,frame,n,seed,S,hits,full=line.split()
        assert hits==full=='0'
        assert depth(deal(int(seed),int(mode)),int(S),D['E1'][int(frame):],set())==int(n)
    files=[file,C,file.with_suffix('.cpp'),Path('tmp/lag_seed1640995200.in'),Path('tmp/lag_seed.exe')]+[file.with_name(x)for x in ['lag_slot.py','lag_slot.json','branch_phase.py','branch_min.py']]
    file.with_suffix('.json').write_text(json.dumps(dict(coordinates='raw zero-based header-inclusive [frame,end)',interval=[lo,hi],configurations=(hi-lo)*328,controls=cases,results=text,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files}),indent=1))
