import json
import math
import re
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'three_slot_common_opening'
SITES=BASE/'three_slot_gap_disagreements'
sys.path.insert(0,str(PRIOR))
from audit import digest, encode, load, read, transports


def replay(rows,root,moves,opening,site):
    assert sorted(root)==list(range(83))
    words=[read(row,root,moves)[0] for row in rows]
    assert all(w[:24]==opening for w in words)
    assert all(len(w)>=49 for w in words[:2])
    assert [p for p in range(29,50) if words[0][p-1]!=words[1][p-1]]==[site]
    return list(map(len,words))


def walk(records,rows,root,moves,opening,site):
    first=rows[0][:24]
    movable=set(range(83))-set(first)
    n=len(movable)
    expected=math.comb(n,2)+6*math.comb(n,3)+3*math.comb(n,4)
    starter=replay(rows,root,moves,opening,site)
    progress=[starter]
    for entry in records:
        assert entry['movable']==n and entry['tested']==expected
        assert 0<=entry['valid']<=entry['tested']
        _,state=read(first,root,moves)
        for a,b in entry['pivot_swaps']:
            assert state[a] in movable and state[b] in movable
            state[a],state[b]=state[b],state[a]
        proof=entry['deck']
        assert digest(bytes(proof))==entry['deck_sha256']
        assert read(first,proof,moves)[1]==state
        got=replay(rows,proof,moves,opening,site)
        assert got==entry['lengths']
        if entry['pivot_swaps']:
            # This is the lexicographic objective in the producer.
            assert (min(got),sum(got))>(min(progress[-1]),sum(progress[-1]))
        else:
            assert got==progress[-1]
        progress.append(got)
        root=proof
    return progress


def main():
    corpus,corpus_hash=load(HERE.parents[1]/'data/corpus.json')
    base,base_hash=load(HERE/'result.json')
    prior,prior_hash=load(PRIOR/'result.json')
    sites,sites_hash=load(SITES/'sites.json')
    gap,gap_hash=load(SITES/'result.json')
    assert base['corpus_sha256']==sites['corpus_sha256']==corpus_hash
    assert (base['sites_sha256'],base['gap_sha256'],base['model_sha256'])==(sites_hash,gap_hash,prior_hash)
    assert base['source_sha256']==digest((HERE/'repair.py').read_bytes())
    assert base['chart_sha256']==digest(bytes(prior['chart']))
    assert sum(map(len,corpus['full'].values()))==1036
    rows=[corpus['full'][k][1:] for k in ('E1','W1','E2')]
    moves=transports(prior['chart'])
    opening=gap['opening']
    phases={}
    for site in (33,36):
        c=base['controls'][str(site)]
        assert replay(c['rows'],c['root'],moves,opening,site)==list(map(len,c['rows']))
        assert list(map(len,c['rows']))==list(map(len,rows))
        assert len({r[24] for r in c['rows']})==3
        assert [a==b for a,b in zip(c['rows'][0][:56],c['rows'][1][:56])]==[
            a==b for a,b in zip(rows[0][:56],rows[1][:56])]
        damaged=c['root'].copy()
        touched={v for pair in c['swapped_labels'] for v in pair}
        assert len(touched)==4
        assert not touched & {v for row in c['rows'] for v in row[:52]}
        for a,b in c['swapped_labels']:
            i,j=damaged.index(a),damaged.index(b)
            damaged[i],damaged[j]=damaged[j],damaged[i]
        assert damaged==c['damaged']
        control=walk(c['repair'],c['rows'],damaged,moves,opening,site)
        assert control[0]==c['damaged_lengths']
        assert c['repair'][-1]['deck']==c['root']
        root=next(c['deck'] for c in sites['cases'] if c['raw_difference']==site)
        target=walk(base['targets'][str(site)],rows,root,moves,opening,site)
        phases[site]=dict(plant=control,eyes=target)
    exact,exact_hash=load(HERE/'exact.json')
    assert exact['base_sha256']==base_hash and exact['corpus_sha256']==corpus_hash
    assert exact['prior_sha256']==prior_hash
    assert exact['code_sha256']==digest((HERE/'finish.py').read_bytes())
    assert exact['solver_sha256']==digest((SITES/'exact_sites.py').read_bytes())
    results={}
    for case in exact['cases']:
        label=case['label']
        site=case['raw_difference']
        dataset=rows if case['kind']=='eyes' else base['controls'][str(site)]['rows']
        assert digest(json.dumps([r[:case['depth']] for r in dataset]).encode())==case['prefix_sha256']
        raw=(HERE/(label+'.log')).read_bytes()
        assert digest(raw)==case['log_sha256']
        log=raw.decode().replace('\r\n','\n')
        for field in ('status','branches','conflicts'):
            assert re.search(rf'(?m)^{field}: {case[field]}$',log)
        match=re.search(r'Starting search at ([\d.]+)s with 16 workers',log)
        results[label]=dict(status=case['status'],search_start=float(match[1]) if match else None)
        if 'deck' in case:
            deck, words=case['deck'],case['heads']
            assert digest(bytes(deck))==case['deck_sha256']
            assert [encode(w,deck,moves) for w in words]==[r[:case['depth']] for r in dataset]
            lengths=replay(dataset,deck,moves,opening,site)
            assert lengths==case['body_lengths']
            results[label]['lengths']=lengths
    out=dict(corpus_sha256=corpus_hash,result_sha256=base_hash,exact_sha256=exact_hash,
             trajectories=phases,exact=results)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out))


if __name__=='__main__':
    main()
