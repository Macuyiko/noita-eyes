"""Independent exhaustive residual group and lex predicate calibration."""
import itertools

def image(mask,p):return sum(1<<p[c] for c in range(9) if mask>>c&1)
def accepted(chart,p):
    fixed=[c for c in range(9) if p[c]==c];moving=[c for c in range(9) if p[c]!=c]
    columns=[tuple((m>>c)&1 for m in chart) for c in range(9)]
    for root in (True,False):
        group=[c for c in fixed if (c<3)==root]
        if any(columns[a]>columns[b] for a,b in zip(group,group[1:])):return False
    if set(moving)<={0,1,2} or not set(moving)&{0,1,2}:
        if columns[min(moving)]!=min(columns[c] for c in moving):return False
    return True
def run(cases):
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)]
    chart=[7]+list(reversed(masks[1:]));records=[]
    for case,p in cases.items():
        count=survivors=0
        for left in itertools.permutations(range(3)):
            for right in itertools.permutations(range(3,9)):
                h=left+right
                if any(h[p[c]]!=p[h[c]] for c in range(9)):continue
                count+=1;survivors+=accepted([image(m,h) for m in chart],p)
        assert count=={0:108,2:48,4:120,7:2160}[int(case)] and survivors==1
        records.append(dict(case=case,group=count,representatives=survivors))
    # Direct existential prefix-equivalence predicate against lex order.
    checked=0
    for a in itertools.product((0,1),repeat=4):
        for b in itertools.product((0,1),repeat=4):
            equal=True;ok=True
            for x,y in zip(a,b):
                ok&=not(equal and x and not y);equal&=x==y
            assert ok==(a<=b);checked+=1
    return dict(groups=records,lex_truth_cases=checked)
