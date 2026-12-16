from peel import *
def surviving(rows,gs):
    possible,steps=peel(rows,gs);G=gaps(rows)
    result=[]
    for bits in range(1,1<<len(possible)):
        bank={c for i,c in enumerate(possible) if bits>>i&1}
        if any(bank.intersection(g) and not bank.issuperset(g) for g in gs) or failures(G,bank):continue
        h=first_hit(rows,bank)
        if all(h):result.append((sorted(bank),h))
    return result
if __name__=='__main__':
    rows=list(load_corpus().values());gs=groups(rows,7,1)
    for off in (0,1):
        r=surviving([v[off:] for v in rows],gs);print(off,len(r),[b for b,h in r])
