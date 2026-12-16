import itertools
import json
from collections import Counter
from pathlib import Path

from run import CORPUS, HERE, N, OLD, SHARED, SIGNED, sha, solve_case
from simple import generate, mirror
from alternating import control, literal, patterns, replay


UNIVERSE=frozenset(range(N))


def crosswalk(domains):
    assignment={}
    def assign(card,seen):
        for r in sorted(domains[card]-seen):
            if r in seen:
                continue
            seen.add(r)
            if r not in assignment or assign(assignment[r],seen):
                assignment[r]=card
                return True
        return False
    for c in range(N):
        if not assign(c,set()):
            return None
    graph=[{assignment[x] for x in domain} for domain in domains]
    reach=[]
    for node in range(N):
        found=set()
        queue=[node]
        while queue:
            here=queue.pop()
            if here in found:
                continue
            found.add(here)
            queue.extend(graph[here]-found)
        reach.append(found)
    return [frozenset(r for r in dom if c in reach[assignment[r]]) for c,dom in enumerate(domains)]


def literal_filter(rows,k,s,initial,limit,at_start=None):
    labels,branches=[None],[{}]
    for row in rows:
        at=0
        for c in row:
            if c not in branches[at]:
                branches[at][c]=len(labels)
                labels.append(c)
                branches.append({})
            at=branches[at][c]
    chart=[UNIVERSE]*N if at_start is None else list(at_start)
    known=list(initial)
    for _ in range(limit):
        last=known[:]
        by_direction=[set(h for h in range(k) if known[h] in (-1,d)) for d in (0,1)]
        shift=(-s,s)
        geometry={}
        def readable(card,d):
            domain=chart[card]
            t=d,domain
            if t not in geometry:
                heads=by_direction[d]
                geometry[t]=frozenset((h-r)%N for r in domain for h in heads)
            return geometry[t]
        future=[None]*len(labels)
        pairs=[None]*len(labels)
        for i in range(len(labels)-1,0,-1):
            post=UNIVERSE.intersection(*(future[v] for v in branches[i].values()))
            sides=[readable(labels[i],d).intersection((x-shift[d])%N for x in post) for d in (0,1)]
            pairs[i]=sides
            future[i]=sides[0]|sides[1]
        starts=list(branches[0].values())
        if any(0 not in future[i] for i in starts):
            return 'path',chart,known
        seen=[None]*len(labels)
        for i in starts:
            seen[i]={0}
        update=chart[:]
        ranks={}
        for i in range(1,len(labels)):
            c=labels[i]
            phases=[frozenset(seen[i]&pairs[i][d]) for d in (0,1)]
            options=set()
            post=set()
            for d,ps in enumerate(phases):
                if not ps:
                    continue
                key=d,ps
                if key not in ranks:
                    ranks[key]={ (h-p)%N for p in ps for h in by_direction[d] }
                options.update(ranks[key])
                post.update((p+shift[d])%N for p in ps)
                if not phases[1-d]:
                    heads={h for h in by_direction[d] if any((h-p)%N in chart[c] for p in ps)}
                    if len(heads)==1:
                        h=next(iter(heads))
                        if known[h]==1-d:
                            return 'direction',chart,known
                        known[h]=d
            update[c]=update[c]&options
            if not update[c]:
                return 'symbol',chart,known
            for child in branches[i].values():
                seen[child]=post
        refined=crosswalk(update)
        if refined is None:
            return 'matching',chart,known
        if refined==chart and known==last:
            return 'stable',chart,known
        chart=refined
    return 'cap',chart,known


def masks(domains):
    return [sum(1<<r for r in choices) for choices in domains]


def local_audit(raw,names,full,templates):
    aw=(HERE/'alternating.json').read_bytes()
    pw=(HERE/'periodic.json').read_bytes()
    sw=(HERE/'short.json').read_bytes()
    alternate,periodic=json.loads(aw),json.loads(pw)
    assert alternate['code_sha256']==periodic['local_sha256']==sha((HERE/'alternating.py').read_bytes())
    assert periodic['code_sha256']==sha((HERE/'periodic.py').read_bytes())
    assert alternate['corpus_sha256']==periodic['corpus_sha256']==sha(raw)
    cover=Counter()
    failed=[]
    for item in alternate['cases']:
        k,f,bits=item['s'],item['raw'],item['bits']
        rows=[r[f:] for r in full]
        if item['kind']=='plant':
            rows,q,u=control(rows,k,1197500+k*2+f)
            assert item['plant_chart']==q and bits==list(u) and not item['failed']
        assert item['data_sha256']==sha(json.dumps(rows).encode())
        inventory=patterns(rows,names,f)
        found=set()
        for group in ('passed','failed'):
            for event in item[group]:
                word=tuple(event['word'])
                assert word not in found and inventory[word]==(event['panel'],event['start'])
                found.add(word)
                if group=='failed':
                    assert not literal(word,bits,k)
                else:
                    replay(word,bits,k,event['chart'])
                cover['alt_windows']+=1
        assert found==set(inventory)
        if item['failed']:
            failed.append([f,k,bits[0],len(item['failed'])])
    for item in periodic['cases']:
        k,f=item['k'],item['raw']
        rows=[r[f:] for r in full]
        if item['kind']=='plant':
            rows,_,u=generate(rows,k,k,'periodic',119700+10*f+k)
            assert item['truth']==list(u)
        assert item['data_sha256']==sha(json.dumps(rows).encode())
        inventory=list(patterns(rows,names,f).items())
        assert len(inventory)==item['total_windows']
        old=templates['periodic' if item['kind']=='plant' else 'eyes',f,k]
        selected={x['bits']:x['status'] for x in old['scan']
                  if any(x['bits'][p:]==x['bits'][:-p] for p in range(1,7))}
        assert set(selected)=={''.join(map(str,x['bits'])) for x in item['scan']}
        for case in item['scan']:
            bits=case['bits']
            cover['period_windows']+=case['checked']
            status=selected[''.join(map(str,bits))]
            if case['failed']:
                event=case['failed']
                if item['kind']=='eyes':
                    cover['period_rejects']+=1
                    cover['period_new_rejects']+=status in ('stable','cap')
                word,where=inventory[case['checked']-1]
                assert list(word)==event['word'] and where==(event['panel'],event['start'])
                assert not literal(word,bits,k)
            else:
                assert case['checked']==len(inventory)
            if case['sample']:
                witness=case['sample']
                assert tuple(witness['word'])==inventory[0][0]
                replay(witness['word'],bits,k,witness['chart'])
            if item['truth']==bits:
                assert case['failed'] is None
    assert len(alternate['cases'])==64 and len(periodic['cases'])==44
    short=json.loads(sw)
    assert short['corpus_sha256']==sha(raw) and short['k']==short['s']==28
    panel=full[names.index(short['panel'])]
    observed=panel[short['start']:short['stop']]
    assert observed==short['word']
    for case in short['directions']:
        u=[(h+case['first_positive'])%2 for h in range(28)]
        assert literal(short['pattern'],u,28)==(case['key'] is not None)
        compatible=0
        for signs in itertools.product((0,1),repeat=len(observed)):
            domains={c:set(range(83)) for c in observed}
            phase=0
            for c,d in zip(observed,signs):
                domains[c]&={(h-phase)%83 for h,v in enumerate(u) if v==d}
                phase=(phase+28*(2*d-1))%83
            compatible+=all(domains.values())
        assert compatible==case['nonempty_rank_domains']
        for trim in case['trims']:
            word=panel[trim['start']:trim['stop']]
            chart={c:i for i,c in enumerate(dict.fromkeys(word))}
            replay([chart[c] for c in word],u,28,trim['key'])
    return dict(alternating_sha256=sha(aw),periodic_sha256=sha(pw),short_sha256=sha(sw),
                inventory=dict(cover),alt_failed=failed)


def main():
    corpus_bytes=CORPUS.read_bytes()
    ct=json.loads(corpus_bytes)
    full=[ct['full'][name] for name in ct['names']]
    assert sum(map(len,full))==1036
    target=sha(corpus_bytes)
    ordinary=(HERE/'result.json').read_bytes()
    second=(HERE/'simple.json').read_bytes()
    a,b=json.loads(ordinary),json.loads(second)
    assert a['corpus_sha256']==b['corpus_sha256']==target
    assert a['code_sha256']==b['support_sha256']==sha((HERE/'run.py').read_bytes())
    assert a['matching_code_sha256']==sha((SHARED/'run.py').read_bytes())
    assert b['code_sha256']==sha((HERE/'simple.py').read_bytes())
    inputs=json.loads((SIGNED/'result.json').read_bytes())
    assert a['signed_sha256']==sha((SIGNED/'result.json').read_bytes())
    assert a['prior_sha256']==sha((SHARED/'result.json').read_bytes())
    assert a['older_proofs_sha256']==sha((HERE.parent/'two_step_balance_grid/proofs.json').read_bytes())
    assert len(a['cases'])==52
    extras=[]
    num_probes=0
    for case in a['cases']:
        k,s,raw,kind=(case[key] for key in ('k','s','raw','kind'))
        assert case['base_status']=='stable' and case['base_bits']==[-1]*k
        assert len(case['probe'])==k
        assert sorted(r['head'] for r in case['probe'])==list(range(k))
        assert not case['new_forced'] and 'binary_obstruction' not in case
        assert all([p['status'] for p in r['outcomes']]==['stable','stable'] for r in case['probe'])
        num_probes+=2*k
        rows=[r[raw:] for r in full]
        if kind=='eyes':
            state,q,u=literal_filter(rows,k,s,[-1]*k,16)
            assert state==case['base_status'] and masks(q)==case['base_ranks'] and u==case['base_bits']
            if s in (27,36,37,39):
                bits=u.copy()
                bits[k//2]=raw
                verdict,*_=literal_filter(rows,k,s,bits,8,q)
                assert verdict=='stable'
                extras.append([k,s,raw,k//2,raw])
        else:
            inp=next(c for c in inputs['cases'] if (c['k'],c['s'],c['raw'],c['stage'])==(k,s,raw,'plant'))
            root,table=inp['known']['chart'],inp['known']['selector']
            assert all((domain>>r)&1 for domain,r in zip(case['base_ranks'],root))

    totals={}
    sampled=0
    closed=[]
    for c in b['cases']:
        k,f,kind=[c[key] for key in ('k','raw','kind')]
        rows=[r[f:] for r in full]
        if kind!='eyes':
            rows,chart,bits=generate(rows,k,k,kind,119700+10*f+k)
            assert c['known']==dict(chart=chart,bits=list(bits))
        assert c['ciphertext_sha256']==sha(json.dumps(rows).encode())
        counted=Counter()
        distinct=set()
        for item in c['scan']:
            bits=tuple(map(int,item['bits']))
            assert len(bits)==k and bits<=mirror(bits) and bits not in distinct
            distinct.add(bits)
            turning=sum(x!=y for x,y in zip(bits,bits[1:]))
            periodic=any(bits[p:]==bits[:-p] for p in range(1,7))
            assert turning<=2 or periodic
            if turning<=2:
                counted['few_changes',item['status']]+=1
            if periodic:
                counted['periodic',item['status']]+=1
        for shape,values in c['counts'].items():
            assert values=={status:v for (style,status),v in counted.items() if style==shape}
            if kind=='eyes' and not (values.get('stable',0)+values.get('cap',0)):
                closed.append([f,k,shape])
        few=set()
        for a,z in itertools.combinations_with_replacement(range(k+1),2):
            for first in (0,1):
                key=tuple(first^(a<=p<z) for p in range(k))
                few.add(min(key,mirror(key)))
        periods=set()
        for d in range(1,7):
            for value in range(1<<d):
                key=tuple((value>>(p%d))&1 for p in range(k))
                periods.add(min(key,mirror(key)))
        assert distinct==few|periods
        for good in (False,True):
            sample=next((item for item in c['scan'] if (item['status'] in ('stable','cap'))==good),None)
            if sample is not None:
                verdict,*_=literal_filter(rows,k,k,[int(x) for x in sample['bits']],16)
                assert verdict==sample['status']
                sampled+=1
        if c['known']:
            truth=c['known']
            verdict,q,_=literal_filter(rows,k,k,truth['bits'],16)
            assert verdict in ('stable','cap') and all(r in d for r,d in zip(truth['chart'],q))
        totals[f'{kind}:{f}:{k}']=len(distinct)
    assert len(b['cases'])==48
    local=local_audit(corpus_bytes,ct['names'],full,{(o['kind'],o['raw'],o['k']):o for o in b['cases']})
    hist=Counter(x['status'] for r in b['cases'] if r['kind']=='eyes' for x in r['scan'])
    receipt=dict(status='PASS',code_sha256=sha(Path(__file__).read_bytes()),corpus_sha256=target,
                 sources={'result':sha(ordinary),'simple':sha(second)},num_unary_probes=num_probes,
                 sampled_templates=sampled,sampled_unary=extras,tested_tables=totals,closed=closed,
                 target_template_status=dict(hist),local=local)
    (HERE/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print('PASS',num_probes,sampled,closed)


if __name__=='__main__':
    main()
