import hashlib
import itertools
import json
from pathlib import Path
import random
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
W=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
OPS=[('pair',i,j) for i,j in itertools.permutations(range(1,9),2)]+[('diag',i) for i in range(1,9)]+[('aux',i) for i in range(2)]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def parity(p):return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2


def step(head,code,labels):
    op=OPS[code];h=head[:]
    if op[0]=='aux':return labels[81+op[1]],h
    i=op[1]
    if op[0]=='pair':
        j=op[2];a,b=head[i],head[j]
        if parity(head):a,b=b,a
        eye=labels[a*9+b];h[0],h[i],h[j]=head[i],head[j],head[0]
    else:eye=labels[head[i]*10];h[0],h[i]=head[i],head[0]
    h[1],h[2]=h[2],h[1];return eye,h


def decode(head,eye,labels):
    s=labels.index(eye)
    if s>=81:return 64+s-81
    a,b=divmod(s,9)
    if a==b:
        i=head.index(a)
        return OPS.index(('diag',i)) if i else None
    if parity(head):a,b=b,a
    i,j=head.index(a),head.index(b)
    return OPS.index(('pair',i,j)) if i and j else None


def maps(rows):return [dict(zip(rows[a][s:s+l],rows[b][t:t+l])) for a,s,b,t,l in W]


def census(rows):
    graph={c:set() for c in range(83)}
    for m in maps(rows):
        for c,d in m.items():graph[c].add(d);graph[d].add(c)
    comps=[];todo=set(graph)
    while todo:
        c={min(todo)};queue=list(c)
        for x in queue:
            for y in graph[x]-c:c.add(y);queue.append(y)
        todo-=c;comps.append(sorted(c))
    masks=[0]*83
    for j,(a,s,b,t,l) in enumerate(W):
        for x in rows[a][:s]+rows[b][:t]:masks[x]^=1<<j
    dp={(0,0):1};component_masks=[]
    for c in comps:
        mask=0
        for x in c:mask^=masks[x]
        component_masks.append(mask);nxt=dict(dp)
        for (weight,bits),count in dp.items():
            if weight+len(c)<=72:nxt[weight+len(c),bits^mask]=nxt.get((weight+len(c),bits^mask),0)+count
        dp=nxt
    counts={str(bits):count for (weight,bits),count in dp.items() if weight==72}
    return dict(components=comps,component_masks=component_masks,label_masks=masks,counts=counts,
                classifiers=sum(counts.values()),stutter_even=sum(v for k,v in counts.items() if not int(k)&8),
                actual_after_N739=sum(v for k,v in counts.items() if not int(k)&8 and int(k)&7))


def source(seed,lengths,template):
    for attempt in range(1000):
        rng=random.Random(seed*1000+attempt);headers=rng.sample(list(itertools.permutations(range(3,8),2)),9)
        fixed={11:66,17:5};fixed.update({9*i+j:c for (i,j),c in zip(headers,[50,80,36,76,63,34,27,77,33])})
        rest=rng.sample([x for x in range(83) if x not in fixed.values()],83-len(fixed));labels=[fixed[s] if s in fixed else rest.pop() for s in range(83)]
        points=[(p,t) for p,n in enumerate(lengths) for t in range(n)];parent={x:x for x in points}
        def root(x):
            while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
            return x
        for a,s,b,t,l in W:
            for k in range(l):parent[root((a,s+k))]=root((b,t+k))
        codes={root(x):rng.randrange(66) for x in points}
        def setop(p,t,op):codes[root((p,t))]=OPS.index(op)
        for p,header in enumerate(headers):
            initial=[('pair',*header),('pair',1,2),('pair',2,8)]
            word=initial[:]
            for op in reversed(initial):
                h=list(range(9));order=0
                while True:
                    _,h=step(h,OPS.index(op),labels);order+=1
                    if h==list(range(9)):break
                word += [op]*(order-1)
            assert len(word)==12
            remaining=33-len(word)
            while remaining:
                size=rng.choice([s for s in (2,3) if s<=remaining and remaining-s!=1])
                choices=[('pair',1,2),('pair',2,1)]+[('diag',i) for i in range(3,9)] if size==2 else [('diag',1),('diag',2)]
                word += [rng.choice(choices)]*size;remaining-=size
            h=list(range(9))
            for t,op in enumerate(word):setop(p,t,op);_,h=step(h,OPS.index(op),labels)
            assert h==list(range(9))
        setop(0,33,('aux',0));setop(1,33,('diag',1))
        # Other panels' cell33 remains an unconstrained random command.
        tau=[1,2,0,3,4,5,6,7,8]
        transform=lambda s:9*tau[s//9]+tau[s%9]
        normalfixed=[9*a+b for a,b in itertools.permutations(range(3,9),2)]
        moved=[9*a+b for a,b in itertools.permutations(range(9),2) if transform(9*a+b)!=9*a+b]
        planted=False
        for trial in range(1000):
            a=rng.choice(moved);orbit={a,transform(a),transform(transform(a))};d=rng.choice([x for x in moved if x not in orbit])
            role={51:labels[a],26:labels[transform(a)],65:labels[d],14:labels[81],48:labels[82]}
            for old,s in zip([21,70,47,44,42,19,13,49],rng.sample(normalfixed,8)):role[old]=labels[s]
            h=list(range(9));chosen=[]
            for c in template:
                code=decode(h,role[c],labels)
                if code is None:break
                chosen.append(code);eye,h=step(h,code,labels);assert eye==role[c]
            else:
                for k,code in enumerate(chosen):codes[root((0,34+k))]=code
                planted=True;break
        if not planted:continue
        rows=[];inputs=[];histories=[]
        for p,n in enumerate(lengths):
            h=list(range(9));row=[];word=[];hist=[h[:]]
            for t in range(n):
                code=codes[root((p,t))];eye,h=step(h,code,labels);row.append(eye);word.append(code);hist.append(h[:])
            rows.append(row);inputs.append(word);histories.append(hist)
        if set(x for row in rows for x in row)!=set(range(83)):continue
        if any(x==y for row in rows for x,y in zip(row,row[1:])):continue
        assert all(row[1:3]==[66,5] for row in rows)
        assert all(inputs[a][s:s+l]==inputs[b][t:t+l] for a,s,b,t,l in W)
        m=maps(rows)[-1];assert len(m)==13 and sum(x==y for x,y in m.items())==10
        normal={labels[s] for s in range(81) if s//9!=s%9};bits=0
        for j,(a,s,b,t,l) in enumerate(W):
            p=[histories[b][t][histories[a][s].index(x)] for x in range(9)]
            value=sum(c in normal for c in rows[a][:s]+rows[b][:t])%2;assert value==parity(p);bits|=value<<j
        c=census(rows);assert c['counts'].get(str(bits),0)>0 and not bits&8
        return dict(seed=seed,attempt=attempt,stutter_trials=trial+1,labels=labels,rows=rows,inputs=inputs,
                    true_normal=sorted(normal),relative_parities=bits,census=c,key_sha256=digest(labels),input_sha256=digest(inputs))
    raise RuntimeError('frozen generator cap exhausted')


def main():
    assert not (HERE/'result.json').exists();start=time.monotonic();full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[x] for x in NAMES];assert sum(map(len,rows))==1036
    actual=census(rows);sources=[source(741000+i,list(map(len,rows)),rows[0][34:50]) for i in range(2)]
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__),ROOT/'experiments/ordered_rup_repair/audit.json']
    out=dict(hashes={str(p.relative_to(ROOT)):sha(p) for p in paths},actual=actual,sources=sources,seconds=time.monotonic()-start,
             coordinates='zero-based header-inclusive half-open',scope='Necessary branch classifiers and full physical prototype examples, not actual keys')
    save('result.json',out);print('actual',actual['counts'],'classifiers',actual['classifiers'],'stutter_even',actual['stutter_even'],'afterN739',actual['actual_after_N739'])
    for s in sources:print('source',s['seed'],'attempt',s['attempt'],'stutter_trials',s['stutter_trials'],'bits',s['relative_parities'],'components',list(map(len,s['census']['components'])))
    print('seconds',out['seconds'])


if __name__=='__main__':main()
