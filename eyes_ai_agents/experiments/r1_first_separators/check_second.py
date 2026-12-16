import gzip
import itertools
import json
import struct
from pathlib import Path

from check import CORPUS, HERE, CAP, sha


def bound(row,last):
    largest=0
    for n in (2,3):
        for k in range(1,len(row)+1):
            origins=list(range(1,n))+[0]
            residues=[0]+[origins[j%n] for j in range(k)]
            observed=[last]+row[:k]
            if len(set(zip(residues,observed)))!=len(set(residues)) or len(set(observed))!=len(set(residues)):
                break
            largest=max(largest,k)
    return largest


def fit(rows,last,ends,special,omit):
    assert all(next((i for i,c in enumerate(r) if c in special),len(r))==t for r,t in zip(rows,ends))
    def valid(alias):
        for row,t,prev in zip(rows,ends,last):
            if t<len(row):
                expected=alias[t%4]
                if t==0 and prev==expected:
                    expected=alias[1]
                if row[t]!=expected:
                    return False
        return True
    assert any(valid(p) for p in itertools.permutations(special))
    restrictions={}
    for row,last,t,skip in zip(rows,last,ends,omit):
        assert skip==bound(row,last)
        for pos in range(skip,t):
            restrictions.setdefault(row[pos],set()).add(pos)
    domains={}
    for card,positions in restrictions.items():
        groups=[]
        for n,base in ((2,0),(3,2)):
            candidates={pos%n for pos in positions}
            if len(candidates)==1:
                groups.append(base+next(iter(candidates)))
        domains[card]=groups
    seats=[i for i,cap in enumerate(CAP) for _ in range(cap)]
    owners={}
    def assign(card,seen):
        for j,p in enumerate(seats):
            if p not in domains[card] or j in seen:
                continue
            seen.add(j)
            if j not in owners or assign(owners[j],seen):
                owners[j]=card
                return True
        return False
    assert all(assign(c,set()) for c in domains)


def main():
    source=CORPUS.read_bytes()
    raw=json.loads(source)
    first=(HERE/'result.json').read_bytes()
    proof=json.loads(first)
    second=(HERE/'second.json').read_bytes()
    result=json.loads(second)
    assert proof['corpus_sha256']==result['corpus_sha256']==sha(source)
    assert result['prior_sha256']==sha(first)
    assert result['code_sha256']==sha((HERE/'second.py').read_bytes())
    assert result['engine_sha256']==sha((HERE/'run.py').read_bytes())
    full=[raw['full'][name] for name in raw['names']]
    assert sum(map(len,full))==1036
    rows={'eyes_raw0':full,'eyes_raw1':[r[1:] for r in full],
          'plant_raw0':proof['controls'][0]['rows'],'plant_raw1':proof['controls'][1]['rows']}
    audit={}
    for tag,panel in rows.items():
        case=result['cases'][tag]
        data=gzip.decompress((HERE/(tag+'.i16.gz')).read_bytes())
        assert sha(data)==proof['cases'][tag]['table_sha256']
        histories={r[4:] for r in struct.iter_unpack('<13h',data)}
        groups={}
        for c in case['cohorts']:
            group=tuple(map(tuple,c['group']))
            assert group not in groups
            previous=[panel[i][t] for i,t in group]
            tails=[panel[i][t+1:] for i,t in group]
            assert c['previous']==previous
            # Every cohort was accepted, so every saved witness can
            # be checked directly by matching and physical phase.
            assert c['pass_test']
            fit(tails,previous,c['second_body'],c['labels'],c['fallback_bounds'])
            groups[group]=True
        used={tuple((i,t) for i,t in enumerate(h) if t<len(panel[i]) and t%2==p)
              for h in histories for p in (0,1)}-{()}
        assert used==set(groups)
        assert len(histories)==case['histories']==case['surviving']
        assert histories=={tuple(x) for x in case['survivors']}
        assert case['longest_first']==max(map(min,histories))
        audit[tag]=dict(histories=len(histories),verified_cohorts=len(groups),max_min=case['longest_first'])
    saved=dict(corpus_sha256=sha(source),first_sha256=sha(first),second_sha256=sha(second),cases=audit)
    (HERE/'audit_second.json').write_text(json.dumps(saved,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(saved))


if __name__=='__main__':
    main()
