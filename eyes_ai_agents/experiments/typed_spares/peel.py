from unknown import *
def peel(rows,gs):
    bank=set(range(83))-set(max(gs,key=len));G=gaps(rows);steps=[]
    while True:
        kill={c for c,ys in G if c in bank and bank.isdisjoint(ys)}
        gone=sorted(set().union(*(set(group) for group in gs if kill.intersection(group))))
        if not gone:break
        bank.difference_update(gone);steps.append(gone)
    return sorted(bank),steps
if __name__=='__main__':
    raw=list(load_corpus().values())
    for begin in (0,1):
        for trim in (0,1):
            gs=groups(raw,7,trim);bank,steps=peel([r[begin:] for r in raw],gs);print(begin,trim,bank,list(map(len,steps)))
