import hashlib
import json
from pathlib import Path

P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def fit(c):
    m=dict(zip(c['E4'][57:90],c['E5'][58:91]))
    n=dict(zip(c['E4'][68:102],c['W4'][71:105]))
    assert len(set(m.values()))==len(m) and len(set(n.values()))==len(n)
    assert all(m[c['E4'][i]]==c['E5'][i+1] for i in range(57,90))
    assert all(n[c['E4'][i]]==c['W4'][i+3] for i in range(68,102))
    comp={m[x]:n[x] for x in m.keys() & n.keys()};inverse={y:x for x,y in comp.items()}
    used={('E4',i) for i in range(57,102)}|{('E5',i) for i in range(58,91)}|{('W4',i) for i in range(71,105)}
    queries=[]
    for side,positions in [('LEFT',range(57,68)),('RIGHT',range(90,102))]:
        for i in positions:
            src,dst=(('E5',i+1),('W4',i+3)) if side=='LEFT' else (('W4',i+3),('E5',i+1))
            mapping=comp if side=='LEFT' else inverse
            assert src in used and dst not in used
            x=c[src[0]][src[1]]
            queries.append(dict(side=side,reference_position=i,input=list(src),target=list(dst),
                                input_raw=x,status='PREDICTED' if x in mapping else 'UNKNOWN',predicted=mapping.get(x)))
    return dict(M=sorted(m.items()),N=sorted(n.items()),composite=sorted(comp.items()),queries=queries,
                entailed_overlap_count=sum(comp[c['E5'][i+1]]==c['W4'][i+3] for i in range(68,90)))

def main():
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    plant={'E4':[(i-57)%27 for i in range(119)],
           'E5':[(17*((i-58)%27)+9)%83 for i in range(114)],
           'W4':[(23*((i-60)%27)+7)%83 for i in range(120)]}
    positive=fit(plant)
    assert all(q['predicted']==plant[q['target'][0]][q['target'][1]] for q in positive['queries'])
    damaged={n:a.copy() for n,a in plant.items()};damaged['W4'][60]=(damaged['W4'][60]+1)%83;damaged['E5'][91]=(damaged['E5'][91]+1)%83
    assert fit(damaged)==positive
    assert sum(q['predicted']!=damaged[q['target'][0]][q['target'][1]] for q in positive['queries'])==2
    actual=fit(c)
    renamed={n:[(17*x+9)%83 for x in a] for n,a in c.items()};control=fit(renamed)
    for x,y in zip(actual['queries'],control['queries']):
        assert x['status']==y['status']
        if x['status']=='PREDICTED':assert (17*x['predicted']+9)%83==y['predicted']
    out=dict(input_sha256=sha(cp),plan_sha256=sha(P/'PLAN.md'),code_sha256=sha(Path(__file__)),
             actual=actual,affine_control=control,recovery=dict(correct=23,damage_failures=2,freeze_unchanged=True))
    (P/'freeze.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(queries=len(actual['queries']),eligible=sum(q['status']=='PREDICTED' for q in actual['queries']),
                         entailed_overlap=actual['entailed_overlap_count'],freeze_sha256=sha(P/'freeze.json'))))
if __name__=='__main__':main()
