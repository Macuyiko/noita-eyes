"""Replay only the second emitted card, starting immediately after its known emission."""
from run import HERE, ROOT, shapes, rot
from collections import Counter
import json

def replay(row,H,q):
    c=row[1]
    p=1<<((q+41)%83)
    passive=rot(H,33)
    for t,g in enumerate(row[2:],2):
        if g==c:
            p=rot(p&H,41)
        else:
            p=rot(p,8)|rot(p&passive,8-33)
        if not p:return t
    return None

def main():
    data=json.loads((ROOT/'data/corpus.json').read_text());names=data['names'];rows=[data['full'][n] for n in names]
    from run import plant
    masks=dict(shapes())
    rec=json.loads((HERE/'plant.json').read_text())
    planted,_,_=plant(masks[tuple(rec['plant_shape'])],list(map(len,rows)))
    result={}
    for name,pages in [('actual',rows),('plant',planted)]:
        prior=json.loads((HERE/(name+'.json')).read_text())['results'];cases=[]
        for s in prior:
            H=masks[tuple(s['shape'])];passing=[]
            for q in range(83):
                if not H>>q&1:continue
                failures=[(t,n) for n,row in zip(names,pages) if (t:=replay(row,H,q)) is not None]
                if failures:
                    t,panel=min(failures)
                    cases.append(dict(shape=s['shape'],q=q,panel=panel,raw=t))
                else:passing.append(q)
            assert passing==s['surviving_second']
        result[name]=cases
        print(name,Counter((x['panel'],x['raw']) for x in cases).most_common(15))
    (HERE/'single_card.json').write_text(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
