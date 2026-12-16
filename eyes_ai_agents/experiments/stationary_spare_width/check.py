from pathlib import Path
import sys,random,hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from eyes import load_corpus
from experiments.reserve_permutation.engine import tokens,physical_support,encode

def match(dom,n):
    owner=[-1]*n
    def augment(c):
        nonlocal seen
        options=dom[c]&~seen
        while options:
            b=options&-options;options-=b
            if seen&b:continue
            seen|=b;slot=b.bit_length()-1
            if owner[slot]<0 or augment(owner[slot]):
                owner[slot]=c
                return True
        return False
    for c in sorted(range(n),key=lambda v:dom[v].bit_count()):
        seen=0
        if not augment(c):
            cards={c}|{owner[j] for j in range(n) if seen>>j&1}
            union=0
            for i in cards:union|=dom[i]
            assert union.bit_count()<len(cards)
            return None
    return owner

def solve(raw,n):
    best=n;winner=None;cases={};period={}
    patterns=[('H3','E4',68,'W4',71,34),('H5','W1',29,'E2',34,28),('H1','E2',39,'E2',74,32)]
    for H in range(n+1):
        info=tokens(raw,H,n+1)
        if info['status']!='TOKENS':continue
        times=[set() for i in range(n)]
        for t,b in info['observations']:times[b].add(t)
        for s in range(n):
            phases=[{(-t*s)%n for t in T} for T in times]
            def at(k):
                bits=(1<<k)-1;full=(1<<n)-1
                domain=[]
                for offsets in phases:
                    mask=full
                    for a in offsets:
                        mask&=((bits<<a)|(bits>>(n-a)))&full
                        if not mask:break
                    domain.append(mask)
                return match(domain,n)
            lo,hi=1,best
            if winner is not None and at(best-1) is None:
                cases[H,s]=best-1
                continue
            while lo<hi:
                mid=(lo+hi)//2
                if at(mid) is None:lo=mid+1
                else:hi=mid
            perm=at(lo);assert perm is not None
            best=lo;cases[H,s]=lo-1
            initial=[H]+[info['labels'][b] for b in perm]
            shuffle=[0]+[1+(i+s)%n for i in range(n)]
            support,words=physical_support(raw,initial,shuffle)
            assert max(support)==best
            assert all(encode(words[k],initial,shuffle)==r for k,r in raw.items())
            winner=dict(H=H,stride=s,initial=initial,used=support,words=words)
    assert all(k>=best-1 for k in cases.values())
    return dict(best=best,witness=winner,checked=len(cases))

def run():
    rng=random.Random(1038)
    raw={k:[z for z in r] for k,r in load_corpus().items()}
    # Exhaustively compare tiny thresholds against physical decryption.
    import itertools
    for n in (4,5):
        for trial in range(8):
            key=list(range(n+1));rng.shuffle(key);s=rng.randrange(n)
            shuffle=[0]+[1+(i+s)%n for i in range(n)]
            rows={str(i):encode([rng.randrange(1,n+1) for _ in range(8)],key,shuffle) for i in range(2)}
            best=n
            for p in itertools.permutations(range(n+1)):
                for st in range(n):
                    G=[0]+[1+(i+st)%n for i in range(n)]
                    support,_=physical_support(rows,p,G)
                    if support:best=min(best,max(support))
            assert solve(rows,n)['best']==best
    report={}
    for begin in (0,1):
        rows={k:v[begin:] for k,v in raw.items()}
        r=solve(rows,82);report[str(begin)]=r
        print(begin,r['best'],r['witness']['H'],r['witness']['stride'],flush=True)
    (HERE/'width.json').write_text(json.dumps(report))
if __name__=='__main__':run()
