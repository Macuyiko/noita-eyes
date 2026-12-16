from pathlib import Path
from collections import Counter
import sys,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus

def read(path):
    return [tuple(map(int,l.split())) for l in path.read_text().splitlines()]

def linked(first,second,k,s,G):
    # Python reference applies literal origin-position arrays and applies
    # singleton ownership on just the observed labels.
    pool=tuple(range(83))
    universe=(1<<83)-1
    R=tuple((p+s)%83 for p in pool)
    rows=(first,second)
    def matching(dom):
        slots={}
        for c in sorted(dom,key=lambda x:dom[x].bit_count()):
            seen=set()
            def insert(x):
                mask=dom[x]
                while mask:
                    bit=mask&-mask;mask-=bit
                    if bit in seen:continue
                    seen.add(bit)
                    if bit not in slots or insert(slots[bit]):
                        slots[bit]=x
                        return True
                return False
            if not insert(c):return False
        return True
    def search(panel,t,orig,dom):
        if t==len(rows[panel]):
            if not matching(dom):return False
            if panel:return True
            return search(1,0,pool,dom)
        c=rows[panel][t]
        for space,slots in [(False,orig[1:k]),(True,orig[:1])]:
            mask=dom.get(c,universe) & sum(1<<p for p in slots)
            if not mask:continue
            new=dict(dom);new[c]=mask
            fixed=0;ok=True
            for m in new.values():
                if m&(m-1)==0:
                    if m&fixed:ok=False;break
                    fixed|=m
            if not ok:continue
            if any((m&(m-1)) and not m&~fixed for m in new.values()):continue
            new={a:(m&~fixed if m&(m-1) else m) for a,m in new.items()}
            if search(panel,t+1,tuple(orig[i] for i in (G if space else R)),new):return True
        return False
    return search(0,0,pool,{})

def run():
    raw=load_corpus()
    rows=[r[1:] for r in raw.values()]
    assert read(HERE/'eyes.in')==[(len(r),*r) for r in rows]
    combos={r[:3]:r[3:] for r in read(HERE/'eyes.jobs')}
    assert len(combos)==328
    old=ROOT/'experiments/r3_trigger_domains'
    original={r[:3] for f in ('eyes.out','two.out') for r in read(old/f) if not r[3] and r[0]}
    full=set()
    for f in ['eyes.out','rev.out','pair.out']:
        scans=read(HERE/f)
        assert len(scans)==328 and {r[:3] for r in scans}==set(combos)
        if f!='pair.out':full.update(r[:3] for r in scans if not r[3])
    proof={}
    for width in (8,12,16):
        for r in read(HERE/f'fork{width}.out'):
            i,s,k,a,b,t,h,code,nodes=r
            assert (i,s,k) in combos and a<b and h==width
            assert rows[a][:t]==rows[b][:t] and rows[a][t]!=rows[b][t]
            if not code and (r[:3] not in proof or proof[r[:3]][-1]>nodes):
                proof[r[:3]]=r
    assert not read(HERE/'fork_plants.out')
    assert all(r[-1] for r in read(HERE/'plants.out')) and len(read(HERE/'plants.out'))==20
    independent=[]
    for key,r in sorted(proof.items()):
        if key in full:continue
        i,s,k,a,b,t,h,_,_=r
        assert not linked(rows[a][t:t+h],rows[b][t:t+h],k,s,combos[key])
        independent.append(r)
    fs=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.in','.out','.py','.cpp','.jobs')]+[ROOT/'data/corpus.json',old/'eyes.out',old/'two.out',old/'sweep.cpp',ROOT/'experiments/r3_front_probe/probe.cpp']
    result=dict(prior_exclusions=len(original),shared_state_exclusions=len(full),local_exclusions=len(proof),
        total_exclusions=len(original|full|proof.keys()),new=sorted((full|proof.keys())-original),
        independent_local=independent,coordinates='zero-based header-inclusive half-open',
        sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in fs})
    (HERE/'result.json').write_text(json.dumps(result,indent=2))
    print({k:v for k,v in result.items() if k!='sha256'})

if __name__=='__main__':run()

