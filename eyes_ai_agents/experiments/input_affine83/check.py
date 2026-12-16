import hashlib
from prepare import *
from itertools import combinations
from collections import Counter
def decode(rows,key):
    a,b,c,d=key
    out=[]
    for row in rows:
        u,v=1,0;w=[]
        for x in row:
            p=(x-v)*pow(u,-1,83)%83
            w.append(p)
            u,v=u*(a*p+b)%83,(v+u*(c*p+d))%83
            if u==0:return None
        out.append(w)
    return out
def ratios(row,h,g,u,v):
    e=[u,(row[0]+v)%83]
    for x,y in zip(row,row[1:]):
        e.append((y-x+(1-h)*e[-1]-g*e[-2])%83)
    if 0 in e:return None
    return [b*pow(a,-1,83)%83 for a,b in zip(e,e[1:])]
def main():
    allrows=load_corpus()
    summary={}
    for tag in ['eyes','plant','constant']:
        rowdata=[list(map(int,l.split())) for l in (HERE/(tag+'.in')).read_text().splitlines()]
        rows=[r[1:] for r in rowdata];assert all(r[0]==len(r)-1 for r in rowdata)
        assert sum(map(len,rows))==1036
        if tag=='eyes':
            chart=list(map(int,(ROOT/'experiments/open_semilinear/window_15_24.83').read_text().splitlines()[4].split()))
            assert rows==[[chart[c] for c in allrows[n]] for n in NAMES]
        lines=(HERE/(tag+'.out')).read_text().splitlines()
        branches=[]
        for i in [0,1]:
            valid,n,a,b,c,d,h3,pair,triple,train=map(int,lines[2*i].split())
            hist=dict(tuple(map(int,t.split(':'))) for t in lines[2*i+1].split())
            assert sum(hist.values())==valid and min(hist)==n
            words=decode(rows,(a,b,c,d))
            assert words and encrypt(words,(a,b,c,d))==rows and len(set(sum(words,[])))==n
            branches.append(dict(valid=valid,minimum=n,h3=h3,pair=pair,triple=triple,hist=hist))
        summary[tag]=branches
        if tag!='eyes':
            plant=json.loads((HERE/(tag+'.json')).read_text());key=plant['key']
            trained=list(map(int,(HERE/(tag+'.train')).read_text().split()))
            assert trained==key+[37] and decode(rows,key)==plant['words']
            assert set(sum(plant['words'][2:],[]))<=set(sum(plant['words'][:2],[]))
    eyes=[[chart[x] for x in allrows[n]] for n in NAMES]
    rng=random.Random(1030)
    for trial in range(1000):
        a,b,c,d=[rng.randrange(83) for _ in range(4)]
        if not a:continue
        h=(c-b)%83;g=((1-c)*b+a*d)%83;u=pow(a,-1,83);v=b*u%83
        row=rng.choice(eyes)
        xs=decode([row],(a,b,c,d));s=ratios(row,h,g,u,v)
        assert ((xs is None and s is None) or (xs and [(a*p+b)%83 for p in xs[0]]==s))
    states=[l.split() for l in (HERE/'panel.out').read_text().splitlines()]
    minima=list(map(int,states[-1][1:3]));assert minima==[54,52]
    for branch in ['constant','variable']:
        nums=list(map(int,[s for s in states if s[0]==branch][-1][1:]))
        if branch=='variable':
            n,h,g,u,v=nums;slopes=ratios(eyes[4],h,g,u,v);assert len(set(slopes))==n
        else:
            n,b,c,d=nums;assert len(set(decode([eyes[4]],(0,b,c,d))[0]))==n
    prefixes={}
    assert len({row[0] for row in allrows.values()})==9
    for n,k in combinations(NAMES,2):
        a,b=allrows[n],allrows[k];length=0
        while length+1<min(len(a),len(b)) and a[length+1]==b[length+1]:length+=1
        prefixes[n+'-'+k]=length
    x=allrows['E4'];y=allrows['W4'];assert x[67]==y[70]==x[90]==26 and y[93]==21
    A=dict(zip(x[68:102],y[71:105]));B=dict(zip(allrows['W1'][29:57],allrows['E2'][34:62]))
    assert B[A[77]]==77 and B[A[33]]==45 and A[33]==77
    # Controlled identical-output prefix from distinct first inputs. Choose only
    # common outputs that keep every path reversible, as the theorem assumes.
    rows=[[i] for i in range(9)]
    key=[5,7,13,21]
    equal=[]
    for t in range(24):
        candidates=list(range(83));rng.shuffle(candidates)
        for c in candidates:
            if t and c==rows[0][-1]:continue
            trial=[r+[c] for r in rows];w=decode(trial,key)
            if w:
                distinct=len({x[-1] for x in w})
                assert distinct in (1,9) and not(distinct==1 and equal and equal[-1])
                rows=trial;equal.append(distinct==1);break
        else:raise AssertionError('synthetic prefix ended')
    assert len(equal)==24
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    out=dict(branches=summary,E3_minima=minima,common_body_prefix_lengths=prefixes,
             coordinates='zero-based, header-inclusive, half-open',corpus_sha256=sha(ROOT/'data/corpus.json'),
             chart_sha256=sha(ROOT/'experiments/open_semilinear/window_15_24.83'),
             hashes={p.name:sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.suffix!='.md' and p.name not in ['result.json','registration.json','ledger_before.bin','manifest_before.bin']})
    (HERE/'result.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()

