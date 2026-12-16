"""Generate and blindly refit a physical nine-panel positive for the opening search."""
import json
import random
import hashlib
from pivot_seven_extension import HERE,START,action,check


def source(n):
    rng=random.Random(143100+n)
    edges=[(1,2),(2,3),(3,4),(5,6),(7,8),(9,10),(11,12)]
    header_choices=[None]*(9-n)+edges[-n:]
    rng.shuffle(header_choices)
    states=[action(START,e)[1] if e else START for e in header_choices]
    headerpairs={tuple(sorted(e)) for e in header_choices if e}
    rows=[[i+20] for i in range(9)]
    labels={}
    names=[i for i in range(83) if i not in {66,5} and not 20<=i<29]
    schedule=[]
    for t in range(1,10):
        groups=[list(range(9))] if t<3 else [list(range(3)),list(range(3,9))] if t<6 else [[0,1,2],[3],[5],[4,6,7,8]]
        schedule.extend((t,group) for group in groups)
    def generate(i,st):
        if i==len(schedule):return True
        t,group=schedule[i]
        if t<=min(2,n-4):
            for j in group:rows[j].append(66 if t==1 else 5)
            ok=generate(i+1,st)
            if not ok:
                for j in group:rows[j].pop()
            return ok
        menus=[dict(action(st[j],e) for e in edges) for j in group]
        options=sorted(set.intersection(*(set(m) for m in menus))-headerpairs)
        rng.shuffle(options)
        options.sort(key=lambda v:v in labels)
        for pair in options:
            made=pair not in labels
            if t<=2 and not made:continue
            if made:labels[pair]=66 if t==1 else 5 if t==2 else names[len(labels)]
            for j in group:rows[j].append(labels[pair])
            ns=st[:]
            for j,m in zip(group,menus):ns[j]=m[pair]
            if generate(i+1,ns):return True
            for j in group:rows[j].pop()
            if made:del labels[pair]
        if t>2 and n>=5:
            for j in group:rows[j].append(66)
            ok=generate(i+1,st)
            if not ok:
                for j in group:rows[j].pop()
            return ok
        return False
    assert generate(0,states)
    receipt=check((edges,n,rows,1000000))
    print('initial control',receipt['status'],receipt['nodes'],flush=True)
    if receipt['status']=='capped':receipt=check((edges,n,rows,30000000))
    assert receipt['status']=='physical replay'
    return dict(n=n,rows=rows,planted_headers=header_choices,edges=edges,planted_pairs=list(labels.items()),recovered=receipt)

if __name__=='__main__':
    a=[source(n) for n in (4,5,6,7)]
    print('physical source recovery',[c['recovered']['nodes'] for c in a])
    (HERE/'pivot_seven_control.json').write_text(json.dumps(dict(source=a,code=hashlib.sha256((HERE/'pivot_seven_control.py').read_bytes()).hexdigest())))
