import itertools
import random

WINDOWS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']


def forward(state,op,labels,n=13):
    pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
    after=state[:]
    if op>=len(heads):return labels[len(pairs)+op-len(heads)],after
    i,j=heads[op];eye=labels[pairs.index(tuple(sorted((state[i],state[j]))))]
    after[0],after[i],after[j]=state[i],state[j],state[0]
    return eye,after


def decode(rows,chart,n=13,auxiliaries=5):
    pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
    m=len(pairs)+auxiliaries
    if sorted(chart)!=list(range(m)):return None
    labels=[chart.index(s) for s in range(m)];allops=[]
    for row in rows:
        state=list(range(n));ops=[]
        for c in row:
            slot=chart[c]
            if slot>=len(pairs):op=len(heads)+slot-len(pairs)
            else:
                a,b=pairs[slot];i,j=sorted((state.index(a),state.index(b)))
                if i==0:return None
                op=heads.index((i,j))
            eye,after=forward(state,op,labels,n)
            assert eye==c
            before=after[:]
            if op<len(heads):
                i,j=heads[op];before[0],before[i],before[j]=after[j],after[0],after[i]
            assert before==state
            state=after;ops.append(op)
        allops.append(ops)
    return allops


def valid(rows,chart,windows,n=13,auxiliaries=5):
    ops=decode(rows,chart,n,auxiliaries)
    return ops is not None and all(ops[a][s:s+l]==ops[b][t:t+l] for a,s,b,t,l in windows)


def source(seed,lengths):
    n=13;pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
    points=[(p,t) for p,l in enumerate(lengths) for t in range(l)]
    for attempt in range(1000):
        rng=random.Random(seed*1000+attempt);parent={x:x for x in points}
        def root(x):
            while parent[x]!=x:
                parent[x]=parent[parent[x]];x=parent[x]
            return x
        for a,s,b,t,l in WINDOWS:
            for k in range(l):parent[root((a,s+k))]=root((b,t+k))
        for p in range(1,9):
            for t in (1,2):parent[root((p,t))]=root((0,t))
        codes={root(x):rng.randrange(71) for x in points}
        headers=rng.sample(list(itertools.combinations(range(3,12),2)),9)
        for p,ij in enumerate(headers):codes[root((p,0))]=heads.index(ij)
        codes[root((0,1))]=heads.index((1,2));codes[root((0,2))]=heads.index((1,12))
        fixed={pairs.index((1,2)):66,pairs.index((2,12)):5}
        headerlabels=[50,80,36,76,63,34,27,77,33]
        fixed.update({pairs.index(ij):c for ij,c in zip(headers,headerlabels)})
        labels=[None]*83
        remaining=rng.sample([c for c in range(83) if c not in fixed.values()],83-len(fixed))
        for s in range(83):labels[s]=fixed[s] if s in fixed else remaining.pop()
        # Static auxiliary names have no physical effect; canonicalize by eye.
        labels[78:]=sorted(labels[78:]);rows=[];inputs=[]
        for p,l in enumerate(lengths):
            state=list(range(13));row=[];ops=[]
            for t in range(l):
                op=codes[root((p,t))];c,state=forward(state,op,labels);row.append(c);ops.append(op)
            rows.append(row);inputs.append(ops)
        if any(a==b for row in rows for a,b in zip(row,row[1:])):continue
        if set(c for row in rows for c in row)!=set(range(83)):continue
        assert all(row[1:3]==[66,5] for row in rows)
        chart=[labels.index(c) for c in range(83)]
        assert valid(rows,chart,WINDOWS) and decode(rows,chart)==inputs
        return dict(seed=seed,attempt=attempt,rows=rows,inputs=inputs,chart=chart)
    raise RuntimeError('source generation cap; do not change criteria after fitting')
