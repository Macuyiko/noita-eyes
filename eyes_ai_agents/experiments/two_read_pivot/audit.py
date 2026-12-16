"""Independent inverse-position replay and exhaustive chart oracle."""
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def replay(rows,q,n=13,aux=5):
    pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
    assert sorted(q)==list(range(len(pairs)+aux))
    result=[]
    for row in rows:
        pos=list(range(n));word=[]
        for c in row:
            slot=q[c]
            if slot>=len(pairs):word.append(len(heads)+slot-len(pairs));continue
            x,y=pairs[slot]
            if pos[x]>pos[y]:x,y=y,x
            i,j=pos[x],pos[y]
            if i==0:return None
            old=pos[:];pivot=pos.index(0)
            pos[x],pos[y],pos[pivot]=0,i,j
            assert sorted(pos)==list(range(n))
            word.append(heads.index((i,j)))
            # Independent backward transport of positions, using only operation.
            rev=[(i if z==0 else j if z==i else 0 if z==j else z) for z in pos]
            assert rev==old
        result.append(word)
    return result


def satisfies(rows,q,windows,n=13,aux=5):
    words=replay(rows,q,n,aux)
    return words is not None and all(words[a][s:s+l]==words[b][t:t+l] for a,s,b,t,l in windows)


def local():
    count=0
    for n in range(3,7):
        for state in itertools.permutations(range(n)):
            pos=[state.index(x) for x in range(n)]
            for i,j in itertools.combinations(range(1,n),2):
                x,y=state[i],state[j];pivot=state[0];new=pos[:]
                # Formula used by the position model: low -> 0, high -> lo,
                # previous pivot -> hi; all other identities unchanged.
                new[x],new[y],new[pivot]=0,i,j
                direct=list(state);direct[0],direct[i],direct[j]=state[i],state[j],state[0]
                assert new==[direct.index(c) for c in range(n)]
                assert pivot not in {x,y} and (direct[0] in {x,y})
                count+=1
    return count


def main():
    p=json.loads((HERE/'preflight.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes())
    sources=json.loads((HERE/'sources.json').read_bytes());assert r['complete']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    assert p['hashes']==r['hashes'] and sha(HERE/'sources.json')==p['sources_sha256']
    small=[]
    for item in p['fixtures']:
        count=sum(satisfies(item['rows'],q,item['windows'],4,1) for q in itertools.permutations(range(7)))
        assert count==item['oracle_valid_charts']
        receipt=item['receipt'];assert (count>0)==(receipt['status']=='OPTIMAL')
        assert receipt['num_workers']==1
        assert sha(HERE/(receipt['name']+'.log'))==receipt['log_sha256']
        if count:assert replay(item['rows'],receipt['chart'],4,1)==receipt['inputs']
        small.append(count)
    for i,s in enumerate(sources):
        assert sum(map(len,s['rows']))==1036 and len(s['rows'])==9
        assert set(c for row in s['rows'] for c in row)==set(range(83))
        assert all(row[1:3]==[66,5] for row in s['rows'])
        assert len({row[0] for row in s['rows']})==9
        assert all(a!=b for row in s['rows'] for a,b in zip(row,row[1:]))
        assert replay(s['rows'],s['chart'])==s['inputs']
        assert satisfies(s['rows'],s['chart'],WINDOWS)
        receipt=p['supplied'][i];assert receipt['inputs']==s['inputs']
        assert receipt['supplied_sha256']==digest(s['chart'])
        assert sha(HERE/(receipt['name']+'.log'))==receipt['log_sha256']
    phases=[]
    for receipt in r['phases']:
        assert receipt['num_workers']==16 and receipt['limit']==180 and receipt['supplied_sha256'] is None
        log=(HERE/(receipt['name']+'.log')).read_text()
        assert sha(HERE/(receipt['name']+'.log'))==receipt['log_sha256']
        assert receipt['search_started']==('Starting search at' in log)
        if receipt['name'].startswith('unknown_source'):
            i=int(receipt['name'][-1]);rows=sources[i]['rows']
        else:
            full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
            rows=[full[x] for x in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']]
        assert digest(rows)==receipt['input_sha256'] and digest(WINDOWS)==receipt['windows_sha256']
        if 'chart' in receipt:
            assert satisfies(rows,receipt['chart'],WINDOWS)
            assert replay(rows,receipt['chart'])==receipt['inputs']
        phases.append({k:receipt[k] for k in ['name','status','native_seconds','build_seconds','branches','conflicts','search_started','search_start_lines']})
    if r['stop']=='unknown positive recovery gate failed':
        assert r['actual_unrun'] and r['phases'][-1]['status'] not in ('OPTIMAL','FEASIBLE')
        assert not (HERE/'actual.json').exists()
    out=dict(status='PASS',local_position_cases=local(),small_oracle_chart_counts=small,
             source_replayed_cells=2072,phases=phases,actual_unrun=r['actual_unrun'],
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             scope='Independent full codec and exhaustive small chart oracles; no independent large CP-SAT proof certificate')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
