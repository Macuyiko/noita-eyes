"""Recheck local four-event fits against a common opening and tied reads separately."""
from collections import Counter
import hashlib
import json
import random
from pathlib import Path

from wheel_four_interrupts import wide, links, fit, rows
from wheel_shared_approach import test, extend, domains, match, rotate, allmask, chart_of


def independent(config, panel_rows, starts, local):
    q, w, right, origin = config
    b = q//2
    dom = domains(local[0], b, w)
    for c, mask in domains(local[1], b, right).items():
        dom[c] = dom.get(c, allmask) & rotate(mask,origin)
    assert match(dom)
    a,z=starts
    for root1, left in extend(panel_rows[0][:a],b,0,dom):
        for root2, both in extend(panel_rows[1][:z],b,origin,left):
            chart = chart_of(both)
            for seq,start,expected,body,st in zip(panel_rows,starts,[w,right],[0,origin],[root1,root2]):
                for i,c in enumerate(seq):
                    if i==start:
                        assert st==body
                    h=(chart[c]-st)%83
                    assert h<=41 and (i<start or ((h==0)==(i-start in expected)))
                    st=(st+(b if h==0 else 42))%83
            return dict(chart=chart,origins=[root1,root2])


def main():
    here = Path(__file__).parent
    src = here / 'wheel_four_interrupts.json'
    base = json.loads(src.read_bytes())
    within = links([0, 6])
    ties = within + links([2])
    ties = [tuple((j, i + 6*j) for j, i in pair) for pair in ties]
    assert len(ties) == 37
    prefix = rows['W1'][1:25]
    assert prefix == rows['E2'][1:25]
    arms = [rows['W1'][25:30], rows['E2'][25:29]]
    counts = Counter()
    witnesses = {}
    rng = random.Random(1718)
    deck = rng.sample(range(83), 83)
    heads = [[rng.randrange(1,42) for _ in window] for window in wide]
    tied = set(pos for pair in ties for pos in pair)
    for j,i in tied:
        heads[j][i] = 3
    for j in (0,1):
        for i in rng.sample([i for i in range(6*j,len(wide[j])) if (j,i) not in tied],2):
            heads[j][i] = 0
    events = {(j,i) for j,word in enumerate(heads) for i,h in enumerate(word) if h==0}
    plant = []
    for s,word in zip([0,15],heads):
        ct = []
        for h in word:
            ct.append(deck[(s+h)%83])
            s = (s + (12 if h==0 else 42))%83
        plant.append(ct)
    assert fit(plant,ties,12,events,[0,15]) is not None
    synthetic=[]
    for body,origin in zip(plant,[0,15]):
        st=(origin-42*3-12)%83
        lead=[]
        for h in [1,0,2,3]:
            lead.append(deck[(st+h)%83])
            st=(st+(12 if h==0 else 42))%83
        assert st==origin
        synthetic.append(lead+body)
    assert independent([24,*[sorted(i for j,i in events if j==n) for n in (0,1)],15],
                       synthetic,[4,4],plant)
    for q in range(2,83,2):
        for row in base[str(q)].values():
            assert len(row['configs']) == row['count'][0]
            counts['singleTie'] += row['count'][1]
            for w,e,pre,d,entry in row['configs']:
                counts['local'] += 1
                right = sorted(pre + [i+6 for i in e])
                origin = (entry+d)%83
                config = [q,w,right,origin]
                private = independent(config,[rows['W1'][1:90],rows['E2'][1:98]],[29,28],wide)
                if private:
                    counts['privateOpening'] += 1
                    witnesses.setdefault('privateOpening',dict(config=config,result=private))
                result = test(wide,prefix,*arms,config)
                counts[result['stage']] += 1
                if result['stage']=='replay':
                    witnesses.setdefault('common',dict(config=config,result=result))
                events = {(0,i) for i in w} | {(1,i) for i in right}
                for name,group in [('within',ties[:len(within)]),('all',ties)]:
                    key = fit(wide,group,q//2,events,[0,origin])
                    if key is None:
                        break
                    counts[name] += 1
                    witnesses.setdefault(name,dict(config=config,chart=key))
    out = dict(counts=counts,witnesses=witnesses,plantKeyHash=hashlib.sha256(bytes(deck)).hexdigest(),
               coordinates='W1 [30,90), E2 [29,98), four counted from W1 raw30 and E2 raw35; common start separately raw1',
               hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                       [src,Path(__file__),here/'wheel_shared_approach.py',here.parent/'data/corpus.json']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(counts)


if __name__ == '__main__':
    main()
