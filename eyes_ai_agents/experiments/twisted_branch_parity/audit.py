import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sign(p):
    seen=set();cycles=0
    for a in range(len(p)):
        if a in seen:continue
        cycles+=1;x=a
        while x not in seen:seen.add(x);x=p[x]
    return (len(p)-cycles)%2


def brute(rows,record):
    components=record['components'];alllabels=[x for c in components for x in c];assert sorted(alllabels)==list(range(83))
    result=Counter();allowed=[]
    # Enumerate normal72 via its complement11; skip the forced large component.
    forced=[c for c in components if len(c)>11];small=[c for c in components if len(c)<=11]
    for bits in range(1<<len(small)):
        excluded={x for j,c in enumerate(small) if bits>>j&1 for x in c}
        if len(excluded)!=11:continue
        normal=set(range(83))-excluded;mask=0
        for j,(a,s,b,t,l) in enumerate(W):
            bit=sum(c in normal for c in rows[a][:s]+rows[b][:t])%2;mask|=bit<<j
        result[str(mask)]+=1
        if not mask&8 and mask&7:allowed.append(sorted(normal))
    assert dict(result)==record['counts']
    assert sum(result.values())==record['classifiers'] and len(allowed)==record['actual_after_N739']
    return allowed


def source_check(s):
    labels=s['labels'];assert sorted(labels)==list(range(83));normal={labels[9*a+b] for a,b in itertools.permutations(range(9),2)}
    assert sorted(normal)==s['true_normal'];rows=s['rows'];ops=s['inputs'];assert sum(map(len,rows))==1036
    assert set(c for row in rows for c in row)==set(range(83))
    assert len({row[0] for row in rows})==9 and all(row[1:3]==[66,5] for row in rows)
    assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
    commands=[('pair',i,j) for i,j in itertools.permutations(range(1,9),2)]+[('diag',i) for i in range(1,9)]+[('aux',i) for i in range(2)]
    histories=[];decoded=[]
    for row,word in zip(rows,ops):
        pos=list(range(9));hist=[pos[:]];plain=[]
        for c,code in zip(row,word):
            slot=labels.index(c);old=pos[:]
            if slot>=81:op=('aux',slot-81)
            else:
                a,b=divmod(slot,9)
                if a==b:
                    i=pos[a];assert i>0;op=('diag',i);pivot=pos.index(0);pos[a],pos[pivot]=0,i
                else:
                    if sign(pos):a,b=b,a
                    i,j=pos[a],pos[b];assert i and j;op=('pair',i,j);pivot=pos.index(0);pos[a],pos[b],pos[pivot]=0,i,j
                pos=[2 if x==1 else 1 if x==2 else x for x in pos]
            assert commands.index(op)==code;plain.append(op)
            rev=[2 if x==1 else 1 if x==2 else x for x in pos] if op[0]!='aux' else pos[:]
            if op[0]=='pair':
                _,i,j=op;rev=[i if x==0 else j if x==i else 0 if x==j else x for x in rev]
            elif op[0]=='diag':
                i=op[1];rev=[i if x==0 else 0 if x==i else x for x in rev]
            assert rev==old and sorted(pos)==list(range(9));hist.append(pos[:])
        histories.append(hist);decoded.append(plain)
        assert hist[33]==list(range(9))
    mask=0
    for j,(a,s0,b,t,l) in enumerate(W):
        assert decoded[a][s0:s0+l]==decoded[b][t:t+l]
        left,right=histories[a][s0],histories[b][t]
        p=[right.index(left[x]) for x in range(9)]
        bit=sign(p);mask|=bit<<j
        assert bit==sum(c in normal for c in rows[a][:s0]+rows[b][:t])%2
        for x,y in zip(rows[a][s0:s0+l],rows[b][t:t+l]):
            slot=labels.index(x)
            if slot>=81:assert x==y
            else:
                u,v=divmod(slot,9);target=(p[v],p[u]) if bit else (p[u],p[v])
                assert labels[9*target[0]+target[1]]==y
    assert mask==s['relative_parities'] and s['census']['counts'].get(str(mask),0)>0
    m=dict(zip(rows[0][34:50],rows[1][34:50]));assert len(m)==13 and sum(x==y for x,y in m.items())==10
    changed={x:y for x,y in m.items() if x!=y};assert len(changed)==3
    degrees=Counter()
    for x,y in changed.items():degrees[x]+=1;degrees[y]+=1
    assert sorted(degrees.values())==[1,1,1,1,2]
    return dict(seed=s['seed'],cells=1036,branch_bits=mask,stutter_fixed=10,stutter_domains=13,known_classifier_retained=True)


def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[raw[x] for x in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']]
    allowed=brute(rows,r['actual']);assert len(allowed)==386
    mainset=set(max(r['actual']['components'],key=len));gap=rows[2][40:75]
    assert len(gap)==35 and set(gap)<=mainset
    assert all(int(k)&1 for k in r['actual']['counts'])
    prior=json.loads((ROOT/'experiments/ordered_rup_repair/audit.json').read_bytes());assert prior['certified']
    controls=[source_check(s) for s in r['sources']]
    # Independent direct component enumeration on the generated examples too.
    for s in r['sources']:brute(s['rows'],s['census'])
    rng=random.Random(741);small_oracles=0
    for _ in range(256):
        sizes=[rng.randrange(1,4) for j in range(rng.randrange(1,9))];masks=[rng.randrange(16) for size in sizes];target=rng.randrange(sum(sizes)+1)
        dp={(0,0):1}
        for size,mask in zip(sizes,masks):
            nxt=dict(dp)
            for (weight,bits),count in dp.items():
                if weight+size<=target:nxt[weight+size,bits^mask]=nxt.get((weight+size,bits^mask),0)+count
            dp=nxt
        expected=Counter()
        for flags in itertools.product((0,1),repeat=len(sizes)):
            if sum(f*s for f,s in zip(flags,sizes))!=target:continue
            mask=0
            for f,bits in zip(flags,masks):
                if f:mask^=bits
            expected[mask]+=1
        assert dict(expected)=={bits:count for (weight,bits),count in dp.items() if weight==target};small_oracles+=1
    mutation=json.loads(json.dumps(r['sources'][0]));mutation['inputs'][0][0]=56
    try:source_check(mutation)
    except AssertionError:pass
    else:raise AssertionError('Wrong branch command was not rejected against unchanged CT/key')
    out=dict(status='PASS',actual_classifiers=793,admissible_branch_classifiers=386,
             admissible_masks={k:v for k,v in r['actual']['counts'].items() if not int(k)&8},
             gap_certificate=dict(panel='E2',interval=[40,75],normal_cells=35,conditional_relative_parity='odd'),
             controls=controls,tiny_component_oracles=small_oracles,wrong_branch_mutation_rejected=True,
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             scope='Exact prototype parity census and full generated physical codec histories; not actual keys/feasible-chart volume/meaning')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
