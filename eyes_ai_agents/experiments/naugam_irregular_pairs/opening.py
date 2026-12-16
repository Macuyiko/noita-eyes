"""Independently enumerate literal swaps around the first return of the second card."""
from experiment import *
from collections import Counter
def explain(H,q,return_t):
    heads=[h for h in range(83) if H>>h&1]
    # Start after the raw1 emission; every intermediate emission differs from the card.
    tables=[]
    reach={ (q+41)%83 }
    for t in range(2,return_t):
        step={}
        for p in reach:
            dest={}
            for h in heads:
                if h==p:continue
                j=(h+33)%83
                dest[h]=((h if j==p else p)+8)%83
            step[p]=dest
        reach={v for dest in step.values() for v in dest.values()}
        tables.append(step)
    final=reach.intersection(heads)
    good=final
    choices={}
    for t,step in reversed(list(enumerate(tables,2))):
        options={(p,h) for p,dest in step.items() for h,v in dest.items() if v in good}
        choices[t]={h for p,h in options}
        good={p for p,h in options}
    return choices,final
def main():
    rows=source()[0][1]
    assert all(row[1:13]==rows[0][1:13] for row in rows[:3])
    assert rows[0][1]==rows[0][12]==66 and 66 not in rows[0][2:12]
    singleton=[];touch=[];impossible=[];extras=Counter()
    for s,H,q,ds in read_cases('actual'):
        choices,last=explain(H,q,12)
        if not last:impossible.append([s,q]);continue
        if choices[2]=={(q+8)%83}:touch.append([s,q])
        if ds[5].bit_count()==1:
            root5=ds[5].bit_length()-1
            assert root5==(q+25)%83
            singleton.append([s,q])
            for t,hs in choices.items():
                if len(hs)==1:extras[t]+=1
    assert len(impossible)==93 and len(singleton)==62
    print('forced raw2 passive',len(touch),'of which pair singletons',len([x for x in singleton if x in touch]),'other forced heads',extras)
    (HERE/'opening.json').write_text(json.dumps(dict(singleton=singleton,forced_by_return=touch,impossible=impossible,fixed_head_counts_in_singletons=dict(extras)),separators=(',',':')))
if __name__=='__main__':main()
