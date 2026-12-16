import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sign(p):
    seen=set();count=0
    for x in range(9):
        if x in seen:continue
        count+=1;y=x
        while y not in seen:seen.add(y);y=p[y]
    return (9-count)%2
def action(p,s):
    if s>=81:return s
    a,b=divmod(s,9);a,b=p[a],p[b]
    if sign(p):a,b=b,a
    return 9*a+b


def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[raw[p] for p in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']]
    labels=set(r['labels']);assert len(labels)==68 and len(rows[2][40:75])==35 and set(rows[2][40:75])<=labels
    groups=[{x} for x in range(83)]
    for a,s,b,t,l in W:
        for c,d in zip(rows[a][s:s+l],rows[b][t:t+l]):
            x=next(g for g in groups if c in g);y=next(g for g in groups if d in g)
            if x is not y:x|=y;groups.remove(y)
    assert max(groups,key=len)==labels
    assert any(c!=d for c,d in zip(rows[6][58:90],rows[8][59:91]) if c in labels)
    outside=[[[x,y] for x,y in dict(zip(rows[a][s:s+l],rows[b][t:t+l])).items() if x not in labels] for a,s,b,t,l in W]
    assert outside==r['outside']==[[],[[50,71]],[],[[14,14],[48,48]]]
    counts=Counter()
    for flags in itertools.product((0,1),repeat=11):
        if sum(flags)!=4:continue
        normal=labels|{c for c,flag in zip(r['free_labels'],flags) if flag};mask=0
        for j,(a,s,b,t,l) in enumerate(W):mask|=(sum(c in normal for c in rows[a][:s]+rows[b][:t])%2)<<j
        counts[mask]+=1
    assert dict(counts)=={int(k):v for k,v in r['classifier_counts'].items()}
    assert set(counts)=={1,3,5,7,9,11,13,15} and all(k&1 for k in counts)
    assert all(k in counts for k in (1,3,5,7))
    for f in r['fixtures']:
        q=f['full_chart'];ps=f['actions'];assert sorted(q)==list(range(83)) and digest(q)==f['chart_sha256']
        assert sum(q[c]<81 and q[c]//9!=q[c]%9 for c in range(83))==72
        assert all(q[int(c)]==s for c,s in f['main'].items())
        assert q[14]==81 and q[48]==82 and q[50]<81 and q[50]%10==0 and q[71]<81 and q[71]%10==0
        assert list(map(sign,ps))==[(f['mask']>>j)&1 for j in range(4)]
        normal={c for c,s in enumerate(q) if s<81 and s//9!=s%9};mask=0
        for j,(a,s,b,t,l) in enumerate(W):mask|=(sum(c in normal for c in rows[a][:s]+rows[b][:t])%2)<<j
        assert mask==f['mask']
        for j,m in enumerate(f['synthetic_maps']):
            full={int(c):d for c,d in m.items()};full.update(dict(outside[j]))
            assert all(action(ps[j],q[c])==q[d] for c,d in full.items())
    out=dict(status='PASS',classification_cases=330,abstract_extensions=len(r['fixtures']),
             masks=list(sorted(counts)),odd_E2_necessary=True,all_four_required_profiles_extend=True,
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             scope='Independent finite table/raw certificate/constructive extension checks; general equivalence uses the stated algebraic proof, not a universal key enumeration')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
