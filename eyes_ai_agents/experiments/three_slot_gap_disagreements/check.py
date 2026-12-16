import json
import re
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'three_slot_common_opening'
sys.path.insert(0,str(PRIOR))
from audit import digest, encode, load, read, transports


def shared(raw_operators):
    return [i for i in range(33,37) if raw_operators[0][i-1]==raw_operators[1][i-1]]


def physical(rows,deck,words,moves,opening):
    assert sorted(deck)==list(range(83))
    assert all(w[:24]==opening for w in words)
    assert [encode(w,deck,moves) for w in words]==[r[:52] for r in rows]
    assert words[0][28:32]==words[1][28:32] and words[0][36:49]==words[1][36:49]
    breaks=[i for i in range(33,37) if i not in shared(words)]
    boundaries=zip([29,*[i+1 for i in breaks]],[*breaks,50])
    report=[]
    for lo,hi in boundaries:
        if lo==hi:
            continue
        first,last=[],[]
        for r in rows[:2]:
            first.append(read(r[:lo-1],deck,moves)[1])
            last.append(read(r[:hi-1],deck,moves)[1])
        pairs=dict(zip(*first))
        assert pairs==dict(zip(*last))
        assert all(pairs[a]==b for a,b in zip(rows[0][lo-1:hi-1],rows[1][lo-1:hi-1]))
        report.append(dict(raw=[lo,hi],agreeing_slots=sum(a==b for a,b in pairs.items())))
    return report


def main():
    result,result_hash=load(HERE/'result.json')
    corpus,corpus_hash=load(HERE.parents[1]/'data/corpus.json')
    prior,_=load(PRIOR/'result.json')
    prior_fit,_=load(BASE/'three_slot_shared_reads'/'result.json')
    plant_fit,_=load(BASE/'three_slot_continuous_reads'/'result.json')
    assert result['corpus_sha256']==corpus_hash
    assert sum(map(len,corpus['full'].values()))==1036
    for p,expected in result['source'].items():
        assert digest((HERE/p).read_bytes())==expected
    for p,expected in result['inputs'].items():
        assert digest((BASE/p).read_bytes())==expected
    chart=prior['chart']
    assert digest(bytes(chart))==result['chart_sha256']
    moves=transports(chart)
    rows=dict(eyes=[corpus['full'][n][1:] for n in ('E1','W1','E2')],
              plant=plant_fit['plant']['rows'])
    opening=result['opening']
    knowns=dict(eyes=prior_fit,plant=plant_fit)
    starts={}
    solutions={}
    for c in result['cases']:
        kind=c['kind']
        known=next(x for x in knowns[kind]['cases'] if x['label']==kind+'_52')
        physical(rows[kind],known['deck'],known['heads'],moves,opening)
        assert shared(known['heads'])==c['initial_shared_raw']
        assert digest(json.dumps([r[:52] for r in rows[kind]]).encode())==c['prefix_sha256']
        log=(HERE/(kind+'.log')).read_bytes()
        assert digest(log)==c['log_sha256']
        log=log.decode().replace('\r\n','\n')
        for key in ('status','branches','conflicts'):
            assert re.search(rf'(?m)^{key}: {c[key]}$',log)
        bound=re.search(r'(?m)^best_bound: ([\d.]+)$',log)
        assert bound and float(bound[1])==c['objective_upper_bound']
        start=re.search(r'Starting search at ([\d.]+)s with 16 workers',log)
        starts[kind]=float(start[1]) if start else None
        if 'deck' in c:
            words=c['heads']
            assert shared(words)==c['shared_gap_raw'] and len(shared(words))==c['objective']
            deck=c['deck']
            assert digest(bytes(deck))==c['deck_sha256']
            segments=physical(rows[kind],deck,words,moves,opening)
            lengths=[len(read(row,deck,moves)[0]) for row in rows[kind]]
            assert lengths==c['body_replay_lengths']
            solutions[kind]=dict(shared=shared(words),segments=segments,lengths=lengths)
    sites,sites_hash=load(HERE/'sites.json')
    assert sites['base_sha256']==result_hash and sites['corpus_sha256']==corpus_hash
    assert sites['model_sha256']==digest((PRIOR/'result.json').read_bytes())
    assert sites['data_sha256']==digest(json.dumps([r[:52] for r in rows['eyes']]).encode())
    for file,expected in sites['source'].items():
        assert digest((HERE/file).read_bytes())==expected
    site_checks={}
    for c in sites['cases']:
        raw=c['raw_difference']
        log=(HERE/f'break_{raw}.log').read_bytes()
        assert digest(log)==c['log_sha256']
        log=log.decode().replace('\r\n','\n')
        for key in ('status','branches','conflicts'):
            assert re.search(rf'(?m)^{key}: {c[key]}$',log)
        start=re.search(r'Starting search at ([\d.]+)s with 16 workers',log)
        site_checks[raw]=dict(status=c['status'],search_start=float(start[1]) if start else None)
        if 'deck' in c:
            deck,words=c['deck'],c['heads']
            assert digest(bytes(deck))==c['deck_sha256']
            assert [i for i in range(33,37) if i not in shared(words)]==[raw]
            lengths=[len(read(row,deck,moves)[0]) for row in rows['eyes']]
            assert lengths==c['body_replay_lengths']
            site_checks[raw].update(segments=physical(rows['eyes'],deck,words,moves,opening),lengths=lengths)
    report=dict(corpus_sha256=corpus_hash,result_sha256=result_hash,sites_sha256=sites_hash,
                starts=starts,solutions=solutions,site_checks=site_checks)
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__':
    main()
