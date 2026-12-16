from pathlib import Path
from itertools import product
from functools import lru_cache
import sys,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus

def possible(rows,w,s,G,forced):
    R=tuple((p+s)%83 for p in range(83))
    @lru_cache(None)
    def local(shape):
        keep=set()
        for pattern in product((0,1),repeat=7):
            chart=list(range(83));choices={}
            for c,z in zip(shape,pattern):
                allowed=set(chart[:1] if z else chart[1:w])
                choices[c]=choices.get(c,allowed)&allowed
                if not choices[c]:break
                chart=[chart[i] for i in (G if z else R)]
            else:
                vals=sorted(choices.values(),key=len)
                def inject(i,used):
                    if i==len(vals):return True
                    return any(inject(i+1,used|{p}) for p in vals[i]-used)
                if inject(0,set()):keep.add(pattern)
        return keep
    def canonical(seq):
        m={}
        return tuple(m.setdefault(c,len(m)) for c in seq)
    trie={}
    for row,flags in zip(rows,forced):
        for i in range(len(row)):
            stem=tuple(row[:i]);child=trie.setdefault(stem,{})
            child[row[i]]=child.get(row[i],3)&int(flags[i])
    @lru_cache(None)
    def fit(stem,history):
        for c,m in trie.get(stem,{}).items():
            fate=stem+(c,)
            if not any((m>>z)&1 and (len(fate)<7 or history+(z,) in local(canonical(fate[-7:])))
                       and fit(fate,(history+(z,))[-6:]) for z in (0,1)):return False
        return True
    singles=[fit((),())] # whole trie
    return singles[0]

def run():
    raw=load_corpus();rows=[r[1:] for r in raw.values()]
    configs={tuple(map(int,l.split()[:3])):tuple(map(int,l.split()[3:])) for l in (HERE/'eyes.jobs').read_text().splitlines()}
    data=[l.split() for l in (HERE/'fused.out').read_text().splitlines() if l.split()[3]=='0']
    for r in data:
        k=tuple(map(int,r[:3]));old=[l.split() for l in (HERE/'first.mask').read_text().splitlines() if tuple(map(int,l.split()[:3]))==k][0]
        assert possible(rows,k[2],k[1],configs[k],['3'*len(r) for r in rows])
        assert not possible(rows,k[2],k[1],configs[k],old[3:])
        names=list(raw)
        active=list(range(9))
        for p in range(9):
            shorter=[j for j in active if j!=p]
            if not possible([rows[j] for j in shorter],k[2],k[1],configs[k],[old[j+3] for j in shorter]):active=shorter
        print(k,[names[i] for i in active])
if __name__=='__main__':run()
