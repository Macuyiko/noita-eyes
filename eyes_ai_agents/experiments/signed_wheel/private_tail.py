import json
from pathlib import Path

from run import CORPUS, HERE, sha
from uniform import lower_tail, minimum_count


def first_difference(a,b):
    return next((i for i,(x,y) in enumerate(zip(a[1:],b[1:]),1) if x!=y),min(len(a),len(b)))


def main():
    data = CORPUS.read_bytes()
    ct = json.loads(data)
    rows = [ct['full'][name] for name in ct['names']]
    assert sum(map(len,rows))==1036
    starts = [1+max(first_difference(a,b) for j,b in enumerate(rows) if i!=j) for i,a in enumerate(rows)]
    bins = []
    for residue in range(3):
        triples = [(row[i],row[i+2]) for row,start in zip(rows,starts)
                   for i in range(start,len(row)-2) if i%3==residue]
        bins.append((len(triples),sum(a==b for a,b in triples)))
    cases = []
    for k in (27,37):
        for s in range(k,42):
            if min((3*s)%83,(-3*s)%83)>=k:
                continue
            p = minimum_count(83,k,s)/k**3
            tails = [lower_tail(n,v,p) for n,v in bins]
            cases.append(dict(width=k,stride=s,p_min=p,tails=tails,adjusted=min(1,3*min(tails))))
    receipt = dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
                   formula_code_sha256=sha((HERE/'uniform.py').read_bytes()),private_raw_start=starts,
                   bins=bins,cases=cases)
    (HERE/'private_tail.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(starts,bins,[(c['stride'],round(c['adjusted'],6)) for c in cases if c['width']==37])


if __name__=='__main__':
    main()
