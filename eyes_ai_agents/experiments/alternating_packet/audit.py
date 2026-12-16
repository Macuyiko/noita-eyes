"""Independent standard-library early-violation certificate replay."""
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def deal(deck,h,mode):
    packet=deck[:h+1]
    if mode==0:
        return packet[::2][::-1]+packet[1::2]+deck[h+1:]
    return packet[1::2][::-1]+packet[::2]+deck[h+1:]

def replay(rows,key,mode,external,stop=False):
    seen=set()
    ranks={}
    t=0
    for p,row in rows.items():
        deck=[(key[0]*i+key[1])%83 for i in range(83)]
        ranks[p]=[]
        for i in range(external,len(row)):
            h=deck.index(row[i])
            ranks[p].append(h)
            if i<2*len(row)//3:
                seen.add(h)
                if stop and len(seen)==42:
                    return t
            deck=deal(deck,h,mode)
            t+=1
    return -1 if stop else ranks

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    corpus=ROOT/'data/corpus.json'
    controls=ROOT/'experiments/isomorph_redundancy/controls.json'
    rows=json.loads(corpus.read_bytes())['full']
    control=json.loads(controls.read_bytes())[0]['full']
    assert sum(map(len,rows.values()))==1036
    records=[]
    for r in result['results']:
        mode,external=r['mode'],r['external']
        assert r['gate'] and all(p['fit']['gate'] for p in r['plants'])
        for name,data in [('actual',rows),('control',control)]:
            expected=r[name]
            assert not expected['keys_at_41']
            violations=[replay(data,(a,b),mode,external,True)
                        for a in range(1,83) for b in range(83)]
            assert all(t>=0 for t in violations)
            assert sorted(Counter(violations).items())==[tuple(x) for x in expected['earliest_42_counts']]
            assert replay(data,expected['selected'],mode,external)==expected['decoded']
            records.append(dict(mode=mode,external=external,dataset=name,
                                excluded=len(violations),latest_violation=max(violations)))
    out=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in
                    [corpus,controls,HERE/'run.py',HERE/'PLAN.md',HERE/'result.json',Path(__file__)]},
             independent_slice_deal=True,records=records)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(records))

if __name__=='__main__':
    main()
