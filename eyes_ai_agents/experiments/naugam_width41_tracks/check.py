"""Independently enumerate physical moves and check the exact added DIMACS bytes."""
import hashlib
import json
from functools import cache
from pathlib import Path
from run import HERE, BASE, PREV, ROOT, load, sha

@cache
def moves(p, hit, heads):
    dest = {}
    for h in heads:
        if (p == h) != hit:
            continue
        j = (h + 33) % 83
        u = ((j if p == h else h if p == j else p) + 8) % 83
        dest.setdefault(u, set()).add(h)
    return dest

def starts(q):
    deck = list(range(83))
    # A raw-zero swap leaves the root card 5 untouched on at least eight panels.
    deck = deck[-8:] + deck[:-8]
    seen = deck[q]
    j = (q + 33) % 83
    deck[q], deck[j] = deck[j], deck[q]
    deck = deck[-8:] + deck[:-8]
    return set(deck[:41]) - {seen}

def check(q, meta):
    prefix = (PREV/f'q{q}.units').read_bytes()
    digest = hashlib.sha256(prefix)
    serial = meta['variables']
    count = 0
    def add(*lits):
        nonlocal count
        digest.update((' '.join(map(str,lits))+' 0\n').encode())
        count += 1
    for row,path in zip(meta['rows'],meta['paths']):
        domain = [tuple(range(41))]*len(row)
        domain[1] = (q,)
        for c,initial in [(66,{(q-8)%83}),(5,starts(q))]:
            levels = [initial]
            for t,s in enumerate(row):
                levels.append({u for p in levels[-1] for u in moves(p,s==c,domain[t])})
            for t in reversed(range(len(row))):
                levels[t] = {p for p in levels[t] if levels[t+1].intersection(moves(p,row[t]==c,domain[t]))}
            ids = []
            for t,valid in enumerate(levels):
                ptr = {}
                state = meta['edges'][path[t-1]][2] if t else 0
                for p,bits in enumerate(meta['states'][state]):
                    miss = [(-v if c & (1<<i) else v) for i,v in enumerate(bits)]
                    if p in valid:
                        serial += 1
                        ptr[p] = serial
                        for lit in miss:
                            add(-serial,-lit)
                        add(serial,*miss)
                    else:
                        add(*miss)
                add(*ptr.values())
                ids.append(ptr)
            for t,(s,e) in enumerate(zip(row,path)):
                heads = meta['heads'][e]
                for p,x in ids[t].items():
                    ms = moves(p,s==c,domain[t])
                    if s==c:
                        add(-x,heads[p])
                        add(-heads[p],x)
                    elif p in domain[t]:
                        add(-x,-heads[p])
                    for u,allowed in sorted(ms.items(),key=lambda item:item[0]==(p+8)%83):
                        guard = []
                        if s!=c:
                            h = (p-33)%83
                            if h in allowed:
                                guard = [-heads[h]]
                            elif h in domain[t]:
                                guard = [heads[h]]
                        add(-x,*guard,*([ids[t+1][u]] if u in ids[t+1] else []))
    assert digest.hexdigest() == sha(HERE/f'q{q}.units')
    assert (HERE/f'q{q}.header').read_text().split()[2:] == [str(serial),str(count+3372054)]
    return count

if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    meta=load(BASE/'actual_schema.json')
    qs=load(PREV/'final.json')['widths']['41']
    with ProcessPoolExecutor(max_workers=3) as pool:
        counts=list(pool.map(check,qs,[meta]*len(qs)))
    (HERE/'clause_counts.json').write_text(json.dumps(dict(zip(qs,counts)),indent=2))
