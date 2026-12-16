import itertools
import json
import re
from pathlib import Path

from residue import CORPUS, HERE, PREVIOUS, plant, sha


def read(rows,root,selector,n,k,s):
    base = [None]*n
    for label,position in enumerate(root):
        base[position] = label
    turns,heads = [],[]
    for row in rows:
        deck = base.copy()
        signs,slots = [],[]
        for c in row:
            h = deck.index(c)
            if h>=k:
                break
            move = selector[h]
            slots.append(h)
            signs.append(move)
            q=(s if move else -s)%n
            deck=deck[-q:]+deck[:-q]
        turns.append(signs)
        heads.append(slots)
    return turns,heads


def positions(rows,turns,raw,k,s):
    entries = {}
    for p,(row,signs) in enumerate(zip(rows,turns)):
        # Keep the original identity at each physical slot through the signed turns.
        deck=list(range(83))
        for t,(label,bit) in enumerate(zip(row,signs),raw):
            entries.setdefault(label,[]).append((p,t,deck[:k],bit))
            d=s if bit else 83-s
            deck=deck[-d:]+deck[:-d]
    return entries


def check_fixed(receipt,inputs,full):
    controls,targets = [],[]
    counts = {'geometry_only':0,'direction_only':0}
    for case in receipt['cases']:
        k,s,raw,kind = (case[v] for v in ['k','s','raw','kind'])
        rows = [r[raw:] for r in full]
        if kind=='plant':
            rows,known = plant(rows,83,k,s,inputs[k,s,raw,'plant']['seed'])
            truth,true_heads = read(rows,known['chart'],known['selector'],83,k,s)
        else:
            truth = [[b-a for a,b in zip([0]+t,t)] for t in inputs[k,s,raw,'project']['plus_counts']]
        cuts = case['cuts']
        prefix = [r[:c] for r,c in zip(rows,cuts)]
        bits = [r[:c] for r,c in zip(truth,cuts)]
        assert case['prefix_sha256']==sha(json.dumps(prefix).encode())
        assert case['trace_sha256']==sha(json.dumps(bits).encode())
        entries = positions(prefix,bits,raw,k,s)
        failures = []
        for label,events in entries.items():
            sets = [set(e[2]) for e in events]
            domain = set.intersection(*sets)
            required = 0
            for slot in domain:
                key = {}
                for _,_,ranks,bit in events:
                    h = ranks.index(slot)
                    if key.setdefault(h,bit)!=bit:
                        break
                else:
                    required+=1
            assert len(domain)==case['geometry_sizes'][str(label)]
            assert required==case['domains_sizes'][str(label)]
            if not domain:
                mid = next((indices for d in (2,3) for indices in itertools.combinations(range(len(events)),d)
                            if not set.intersection(*(sets[i] for i in indices))),None)
                assert mid is not None
                failures.append(dict(card=label,events=[list(events[i][:2]) for i in mid]))
                counts['geometry_only']+=1
            if domain and required==0:
                counts['direction_only']+=1
        if kind=='eyes':
            assert case['status']=='EMPTY_DOMAIN' and failures
            targets.append(dict(k=k,s=s,raw=raw,geometry_conflicts=len(failures),proofs=failures))
        else:
            assert case['status']=='OPTIMAL' and not failures
            assert sorted(case['chart'])==list(range(83)) and len(case['selector'])==k
            turns,heads = read(rows,case['chart'],case['selector'],83,k,s)
            assert all(t[:c]==b for t,c,b in zip(turns,cuts,bits))
            matches = sum(a==b for x,y,c in zip(heads,true_heads,cuts) for a,b in zip(x[c:],y[c:]))
            assert sum(len(t)-c for t,c in zip(turns,cuts))==case['readable_reserve']
            assert matches==case['correct_reserve_heads']
            assert len(entries)==len(case['domains_sizes'])
            assert case['true_seen_ranks']==sum(known['chart'][c]==case['chart'][c] for c in entries)
            controls.append(dict(k=k,s=s,raw=raw,seen=len(entries),true_seen=case['true_seen_ranks'],
                                 correct=matches,reserve=case['total_reserve'],
                                 unique=case['alternate_seen_chart']=='INFEASIBLE'))
    assert len(controls)==len(targets)==26
    return controls,targets,counts


def check_joint(receipt,inputs,full):
    joined = []
    for row in receipt['cases']:
        k,s,raw = (row[v] for v in ('k','s','raw'))
        data = [r[raw:] for r in full]
        if row['kind']=='plant':
            data,truth = plant(data,83,k,s,inputs[k,s,raw,'plant']['seed'])
        prefix = [v[:row['depth']] for v in data]
        assert row['prefix_sha256']==sha(json.dumps(prefix).encode())
        log = (HERE/(row['label']+'.log')).read_bytes()
        assert row['log_sha256']==sha(log)
        text = log.decode()
        assert re.search(r'^status: '+row['status']+r'\s*$',text,re.M)
        start = re.search(r'Starting search at ([\d.]+)s with 16 workers',text)
        if 'chart' in row:
            turns,heads = read(data,row['chart'],row['selector'],83,k,s)
            assert turns[0][0]==1 and all(len(v)>=len(p) for v,p in zip(turns,prefix))
            stops = [len(v)+raw if len(v)<len(d) else None for v,d in zip(turns,data)]
            assert stops==row['first_unreadable_raw']
        joined.append(dict(label=row['label'],status=row['status'],search_start=float(start.group(1)) if start else None,
                           first_unreadable_raw=row.get('first_unreadable_raw')))
    return joined


def weighted_score(rows,root,selector,previous):
    total = 0
    for row in rows:
        cost = [6]*83
        cost[0] = 0
        for t,c in enumerate(row):
            nxt = [6]*83
            for phase,charge in enumerate(cost):
                if charge==6:
                    continue
                h=(phase+root[c])%83
                if h<37:
                    moves=(37 if selector[h] else -37,)
                else:
                    moves=(-37,37)
                    charge+=3 if t<previous else 1
                for step in moves:
                    ix=(phase+step)%83
                    nxt[ix]=min(nxt[ix],charge)
            cost=nxt
        total += min(cost)
    return total


def check_path(source,old,inputs,full):
    path=json.loads(source)
    assert path['code_sha256']==sha((HERE/'path_search.py').read_bytes())
    assert path['previous_sha256']==sha(old) and path['differential']==96
    eyes=[r[1:] for r in full]
    control,_=plant(eyes,83,37,37,inputs[37,37,1,'plant']['seed'])
    first=json.loads(old)['cases']
    seeds={c['kind']:(c['chart'],c['selector']) for c in first if c['label'].endswith('37_37_1_24')}
    passes={'plant':24,'eyes':24}
    entries=[]
    for result in path['cases']:
        kind=result['kind']
        depth,previous=result['depth'],result['previous']
        assert previous==passes[kind] and depth==previous+4
        assert kind=='plant' or depth<=passes['plant']
        rows=control if kind=='plant' else eyes
        prefix=[list(r[:depth]) for r in rows]
        assert result['prefix_sha256']==sha(json.dumps(prefix).encode())
        assert result['initial']==weighted_score(prefix,*seeds[kind],previous)
        candidates=result['restarts']
        assert len(candidates)==8
        for v in candidates:
            assert sorted(v['chart'])==list(range(83)) and len(v['selector'])==37
            assert set(v['selector'])<={0,1} and 0<=v['proposals']<=80000
            assert weighted_score(prefix,v['chart'],v['selector'],previous)==v['cost']
        best=min(range(8),key=lambda j:(candidates[j]['cost'],j))
        assert best==result['index'] and result['best']==candidates[best]['cost']
        if not result['best']:
            root,selector=candidates[best]['chart'],candidates[best]['selector']
            _,heads=read(rows,root,selector,83,37,37)
            assert all(len(v)>=depth for v in heads)
            assert [len(v)+1 if len(v)<len(w) else None for v,w in zip(heads,rows)]==result['first_unreadable_raw']
            passes[kind]=depth
            seeds[kind]=root,selector
        entries.append(dict(kind=kind,depth=depth,initial=result['initial'],best=result['best'],
                            proposals=sum(v['proposals'] for v in candidates)))
    return dict(sha256=sha(source),passes=passes,cases=entries)


def main():
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    full=[ct['full'][name] for name in ct['names']]
    assert sum(map(len,full))==1036
    source = (PREVIOUS/'result.json').read_bytes()
    cases = json.loads(source)['cases']
    inputs={(r['k'],r['s'],r['raw'],r['stage']):r for r in cases}
    fixed=(HERE/'result.json').read_bytes()
    joint=(HERE/'residue.json').read_bytes()
    path=(HERE/'path.json').read_bytes()
    a,b=json.loads(fixed),json.loads(joint)
    assert a['corpus_sha256']==b['corpus_sha256']==sha(data)
    assert a['previous_result_sha256']==b['source_sha256']==sha(source)
    assert a['code_sha256']==sha((HERE/'run.py').read_bytes())
    assert b['code_sha256']==sha((HERE/'residue.py').read_bytes())
    controls,targets,counts=check_fixed(a,inputs,full)
    result = dict(status='PASS',fixed_sha256=sha(fixed),joint_sha256=sha(joint),
                  code_sha256=sha(Path(__file__).read_bytes()),controls=controls,
                  targets=targets,counts=counts,joint=check_joint(b,inputs,full),
                  path=check_path(path,joint,inputs,full))
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('PASS',len(controls),len(targets),counts,
          'exact conditions',sum(c['unique'] for c in controls),len(result['joint']))


if __name__=='__main__':
    main()
