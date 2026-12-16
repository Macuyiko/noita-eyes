"""Independent bitset orbit invariant and inverse-position physical replay."""
import itertools
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def sha(p):return sha256(p.read_bytes()).hexdigest()
def digest(v):return sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def signature(chart):
    pairs=list(itertools.combinations(range(13),2));columns=[0]*13;aux=0
    for c,s in enumerate(chart):
        if s>=78:aux|=1<<c
        else:
            for v in pairs[s]:columns[v]|=1<<c
    assert len(set(columns))==13
    return tuple(sorted(columns)),aux,columns

def equivalent(left,right):
    lc,la,lv=signature(left);rc,ra,rv=signature(right)
    assert lc==rc and la==ra
    p=[rv.index(col) for col in lv];assert sorted(p)==list(range(13))
    pairs=list(itertools.combinations(range(13),2))
    for eye,s in enumerate(left):
        if s>=78:assert right[eye]>=78
        else:assert sorted(p[c] for c in pairs[s])==list(pairs[right[eye]])

def decode(rows,chart,deck,windows,n):
    pairs=list(itertools.combinations(range(n),2));words=[];cells=0
    assert sorted(deck)==list(range(n))
    for row in rows:
        pos=[deck.index(c) for c in range(n)];history=[pos[:]];word=[]
        for c in row:
            s=chart[c]
            if s>=len(pairs):word.append(['aux',c]);history.append(pos[:]);continue
            a,b=pairs[s]
            if pos[a]>pos[b]:a,b=b,a
            i,j=pos[a],pos[b]
            if i==0:return None
            word.append([i,j]);pivot=pos.index(0)
            pos[a]=0;pos[b]=i;pos[pivot]=j;history.append(pos[:])
        for t in range(len(word)-1,-1,-1):
            if word[t][0]!='aux':
                i,j=word[t];a=pos.index(0);b=pos.index(i);pivot=pos.index(j)
                pos[a]=i;pos[b]=j;pos[pivot]=0
            assert pos==history[t];cells+=1
        words.append(word)
    if any(words[a][s:s+l]!=words[b][t:t+l] for a,s,b,t,l in windows):return None
    return words,cells

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for name,h in result['hashes'].items():assert sha(ROOT/name)==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    sources=json.loads((ROOT/'experiments/pivot_matched_stutter/sources.json').read_bytes())
    oldsource=json.loads((ROOT/'experiments/pair_lazy_physics/sources.json').read_bytes())[0]
    duplicate_checks=0
    for report,source in zip(result['orbit_reports'],[oldsource,sources[0]],strict=True):
        records=[json.loads(line) for line in (ROOT/report['path']).open()];groups={}
        for r in records:
            assert sorted(r['chart'])==list(range(83))
            key=signature(r['chart'])[:2];groups.setdefault(key,[]).append(r)
        assert len(records)==report['candidates'] and len(groups)==report['orbits']
        assert sorted(map(len,groups.values()),reverse=True)==report['multiplicities']
        assert len(groups.get(signature(source['chart'])[:2],[]))==report['true_orbit_candidates']==0
        for group in groups.values():
            for r in group[1:]:equivalent(group[0]['chart'],r['chart']);duplicate_checks+=1
    for f in result['tiny']:
        good=[d for d in itertools.permutations(range(f['n']))
              if decode(f['rows'],f['chart'],d,f['windows'],f['n']) is not None]
        assert len(good)==f['oracle_decks']
        assert ('deck' in f['receipt'])==bool(good)
        if good:assert decode(f['rows'],f['chart'],f['receipt']['deck'],f['windows'],f['n']) is not None
    cells=0;known=[]
    windows=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
    for source,r in zip(sources,result['controls'],strict=True):
        assert r['chart_sha256']==digest(source['chart']) and r['rows_sha256']==digest(source['rows'])
        words,n=decode(source['rows'],source['chart'],r['deck'],windows,13)
        assert words==r['commands'] and digest(words)==r['commands_sha256'];cells+=n
        assert r['log_sha256']==sha(HERE/(r['name']+'.log'))
        known.append(dict(seed=source['seed'],seconds=r['seconds'],identity_recovered=r['deck']==list(range(13))))
    recent={r['iteration']:r for r in [json.loads(line) for line in (ROOT/'experiments/pivot_entry_recovery/matched_source0.candidates.jsonl').open()]}
    for r in result['candidates']:
        assert r['chart']==recent[r['iteration']]['chart']
        q=r['receipt'];assert q['status']=='INFEASIBLE' and 'deck' not in q
        assert q['chart_sha256']==digest(r['chart']) and q['rows_sha256']==digest(sources[0]['rows'])
        assert q['log_sha256']==sha(HERE/(q['name']+'.log'))
        assert q['branches']==q['conflicts']==0 and not q['search_start_lines']
    out=dict(status='PASS',orbit_groups=[r['orbits'] for r in result['orbit_reports']],
             duplicate_card_bijections_replayed=duplicate_checks,tiny_initial_order_oracles=32,
             full_control_cells_forward_backward=cells,known=known,
             four_large_order_rejections='NATIVE_INFEASIBLE_IN_PRESOLVE_NOT_INDEPENDENTLY_CERTIFIED',
             actual_fit=False,result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
