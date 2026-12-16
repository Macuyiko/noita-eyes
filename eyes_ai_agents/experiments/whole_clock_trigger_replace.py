"""Replace both private resets with one shared input-triggered second rotation."""
from hashlib import sha256
from pathlib import Path
import itertools,json
N=83
ALL=(1<<N)-1
def rot(x,k):
    k%=N
    return ((x<<k)&ALL)|(x>>(N-k))
def match(masks):
    owners={}
    def insert(c,seen):
        bits=masks[c]
        while bits:
            p=bits&-bits;bits-=p
            if p in seen:continue
            seen.add(p)
            if p not in owners or insert(owners[p],seen):
                owners[p]=c;return True
        return False
    if not all(insert(c,set()) for c in sorted(range(N),key=lambda c:masks[c].bit_count())):return None
    return [owners[1<<p] for p in range(N)]
def ordinary(row,H):
    m=[ALL]*N
    for t,c in enumerate(row):m[c]&=rot(H,-t)
    return match(m)
def cases(row,H,special,times):
    before=[ALL]*N;left=[]
    for t,c in enumerate(row):
        left.append(before.copy());before[c]&=rot(H,-t)
    after=[ALL]*N;right=[]
    for t in reversed(range(len(row))):
        right.append(after.copy());after[row[t]]&=rot(H,-t)
    right.reverse()
    total=H|1<<special
    results={}
    for stride in range(83):
        if stride==1 or total>>((special+stride)%N)&1:continue
        for t in times:
            c=row[t];p=(special-t)%N;candidate=1<<p
            if not (left[t][c]&candidate and rot(right[t][c],1-stride)&candidate):continue
            masks=[a&rot(b,1-stride) for a,b in zip(left[t],right[t])]
            if not all(masks):continue
            masks[c]=candidate
            root=match(masks)
            if root is not None:
                results[stride]=(t,root);break
    return results

def run(panels,roots,prefix_heads):
    base=set(prefix_heads['E5']+prefix_heads['W4'])
    available=[h for h in range(N) if h not in base and (h-1)%N not in base and (h+1)%N not in base]
    opts=[]
    for n in range(len(available)+1):
        for extra in itertools.combinations(available,n):
            hs=base|set(extra)
            if any((h+1)%N in hs for h in hs):continue
            opts.append(hs)
    report=[]
    for ordinary_heads in sorted(opts,key=len,reverse=True):
        H=sum(1<<p for p in ordinary_heads)
        rest={p:ordinary(w,H) for p,w in panels.items() if p not in ('E5','W4','E3','W3')}
        if not all(rest.values()):continue
        rest.update({p:roots[p] for p in ('W4','E5')})
        for special in range(N):
            if special in ordinary_heads or (special-1)%N in ordinary_heads:continue
            e=cases(panels['E3'],H,special,range(20,102))
            w=cases(panels['W3'],H,special,range(24,97)) if e else {}
            common=sorted(e.keys()&w.keys())
            report.append([sorted(ordinary_heads-base),special,len(e),len(w),common])
            if not common:continue
            stride=common[0];decks={**rest,'E3':e[stride][1],'W3':w[stride][1]};heads={};events=[]
            for p,row in panels.items():
                a=decks[p].copy();tape=[]
                for t,c in enumerate(row):
                    h=a.index(c);tape.append(h)
                    assert h in ordinary_heads or h==special
                    k=stride if h==special else 1
                    if h==special:events.append((p,t))
                    a=a[-k:]+a[:-k] if k else a
                heads[p]=tape
                a=decks[p].copy()
                for h,c in zip(tape,row):
                    assert a[h]==c
                    k=stride if h==special else 1
                    a=a[-k:]+a[:-k] if k else a
            assert sorted(events)==sorted([('E3',e[stride][0]),('W3',w[stride][0])])
            assert all(heads['E5'][t]==heads['W4'][t+1+(t>=66)] for t in range(33,99))
            return report,dict(ordinary=sorted(ordinary_heads),special=special,stride=stride,events=events,roots=decks,heads=heads)
    return report,None

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'whole_clock_two_resets.json',here/'west_clock_pack.json',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    out=[]
    for p in files[1:3]:
        fit=json.loads(p.read_bytes())['target']
        report,witness=run(panels,fit['roots'],fit['heads'])
        out.append(dict(base=p.name,tests=report,witness=witness))
        print(p.name,len(report),witness and (witness['special'],witness['stride'],witness['events']),flush=True)
        if witness:break
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Complete raw[0:end), E5/W4 66 aligned heads. Private initial permutations; ordinary heads all rotate +1 and one distinct head rotates by common stride. Both classes guarded against all possible adjacent input pairs. Scans E3 raw[20:102), W3 raw[24:97), necessitated by lag82/84. Frozen E5/W4 roots, existing read set plus nonadjacent extra slots. Other charts not excluded by failed search.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
