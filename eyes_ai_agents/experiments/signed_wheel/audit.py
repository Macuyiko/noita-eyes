import json
import itertools
import re
from collections import Counter
from pathlib import Path

from run import CORPUS, HERE, plant, sha


def distance(r):
    return min(r%83,(-r)%83)


def exact_replay(rows,key,k,s):
    q,u = key['chart'],key['selector']
    assert sorted(q)==list(range(83)) and len(u)==k and set(u)<={0,1}
    for row in rows:
        offset = 0
        for c in row:
            index = (q[c]+offset)%83
            assert index < k
            offset = (offset+s*(1 if u[index] else -1))%83


def check_supplements(data,rows,names):
    sources = {}
    for stem in ('two_step','uniform','private_tail','quota'):
        raw = (HERE/(stem+'.json')).read_bytes()
        obj = json.loads(raw)
        assert obj['code_sha256']==sha((HERE/(stem+'.py')).read_bytes())
        assert obj['corpus_sha256']==sha(data)
        sources[stem] = (sha(raw),obj)

    census = sources['two_step'][1]
    assert len(census['records'])==len(list(itertools.combinations(range(1,83),2)))
    bounds = Counter()
    for entry,(a,b) in zip(census['records'],itertools.combinations(range(1,83),2)):
        assert entry['steps']==[a,b] and entry['max_width']==min(a,83-b)
        for frame in entry['frames']:
            panel,i,j,c = frame['witness']
            assert i>=frame['raw'] and rows[names.index(panel)][i]==rows[names.index(panel)][j]==c
            assert j-i==frame['limiting_gap']
            d = min(distance(a*(j-i)+q*(b-a)) for q in range(j-i+1))
            assert frame['min_width']==d+1
            for k in range(1,entry['max_width']+1):
                bounds[frame['raw'],k,d<k]+=1
    for f,values in census['widths'].items():
        for k,t in values.items():
            assert t=={'excluded':bounds[int(f),int(k),False],'survive':bounds[int(f),int(k),True]}

    private = sources['private_tail'][1]
    assert private['formula_code_sha256']==sources['uniform'][1]['code_sha256']
    starts = private['private_raw_start']
    bins = [[0,0] for _ in range(3)]
    for i,row in enumerate(rows):
        cut = starts[i]
        assert any(other[1:cut-1]==row[1:cut-1] for j,other in enumerate(rows) if j!=i)
        assert all(other[1:cut]!=row[1:cut] for j,other in enumerate(rows) if j!=i)
        for t in range(cut,len(row)-2):
            bins[t%3][0]+=1
            bins[t%3][1]+=row[t]==row[t+2]
    assert bins==private['bins']
    for case in private['cases']:
        k,s = case['width'],case['stride']
        p = case['p_min']
        assert p==max(0,k-distance(2*s))/k**2
        vals = []
        for n,count in bins:
            term = (1-p)**n
            accum = term
            for x in range(count):
                term *= ((n-x)/(x+1))*(p/(1-p))
                accum += term
            vals.append(accum)
        assert all(abs(a-b)<1e-12 for a,b in zip(vals,case['tails']))
        assert abs(case['adjusted']-min(1,3*min(vals)))<1e-12
    quota = sources['quota'][1]
    assert quota['tiny']==200 and len(quota['summaries'])==26
    for case in quota['summaries']:
        k,s,raw = (case[field] for field in ('k','s','raw'))
        for summary,row in zip(case['panels'],rows):
            bits,turns = summary['quota_points_raw'],summary['turn_points_raw']
            assert len(bits)==summary['min_per_direction'] and len(turns)==summary['min_turns']
            assert sorted(set(bits))==bits and sorted(set(turns))==turns
            required = []
            for a,x in enumerate(row[raw:],raw):
                for b in range(a+1,len(row)):
                    if row[b]!=x:
                        continue
                    lag = b-a
                    low = next(j for j in range(lag+1) if distance(s*(2*j-lag))<k)
                    if low:
                        required.append((a,b))
                    assert sum(a<=h<b for h in bits)>=low
                    assert not low or any(a<h<b for h in turns)
            # Max disjoint turn intervals independently, keeping the leftmost starts backwards.
            count,cut=0,len(row)
            for a,b in sorted(required,reverse=True):
                if b-1<cut:
                    count,cut=count+1,a+1
            assert count==len(turns)
    return {name:val[0] for name,val in sources.items()}


def main():
    data = CORPUS.read_bytes()
    payload = json.loads(data)
    names = payload['names']
    all_rows = [payload['full'][n] for n in names]
    assert sum(map(len,all_rows))==1036
    source = (HERE/'result.json').read_bytes()
    receipt = json.loads(source)
    assert receipt['corpus_sha256']==sha(data) and receipt['code_sha256']==sha((HERE/'run.py').read_bytes())

    indexed = {(item['k'],item['s'],item['raw'],item['stage']):item for item in receipt['cases']}
    assert len(indexed)==len(receipt['cases'])
    bounds = {}
    receipt_status = Counter()
    times = {}
    gaps = {}
    all_width_counts = Counter()
    for raw in (0,1):
        rows = [row[raw:] for row in all_rows]
        pairs = sorted((b-a,i,a+raw,b+raw,val) for i,row in enumerate(rows)
                       for a,val in enumerate(row) for b in range(a+1,len(row)) if row[b]==val)
        assert min(d for d,*_ in pairs if d%2)==3
        for s in range(1,42):
            reachable = {0}
            span = [0]
            for _ in range(1+max(d for d,*_ in pairs)):
                reachable = {(r+shift)%83 for r in reachable for shift in (s,-s)}
                span.append(min(distance(r) for r in reachable))
            lowest = 1+max(span[d] for d,*_ in pairs)
            assert lowest==1+min(distance(s),distance(3*s))
            bounds[f'{raw}:{s}'] = lowest
            for k in range(1,s+1):
                all_width_counts[(raw,k>=lowest)] += 1
            for k in (27,37):
                if s<k:
                    continue
                gap_case = indexed.get((k,s,raw,'gap'))
                projection = indexed.get((k,s,raw,'project'))
                failures = [pair for pair in pairs if span[pair[0]]>=k]
                if failures:
                    assert projection is None and gap_case['status']=='EXCLUDED_GAP'
                    assert gap_case['violations']==len(failures) and gap_case['first']==list(failures[0])
                    gaps[f'{k}:{s}:{raw}'] = failures[0]
                    receipt_status['gap'] += 1
                    continue
                assert gap_case is None and projection
                if 'plus_counts' in projection:
                    traces = [[0]+t for t in projection['plus_counts']]
                    trie = {}
                    for row,trace in zip(rows,traces):
                        assert len(trace)==len(row)+1
                        for i in range(1,len(trace)):
                            assert trace[i]-trace[i-1] in (0,1)
                            assert trie.setdefault(tuple(row[:i]),trace[i])==trace[i]
                    for d,i,a,b,_ in pairs:
                        n_plus = traces[i][b-raw]-traces[i][a-raw]
                        assert distance(s*(2*n_plus-d))<k
                control = indexed.get((k,s,raw,'plant'))
                target = indexed.get((k,s,raw,'eyes'))
                if projection['status']=='INFEASIBLE':
                    assert control is None and target is None
                    continue
                assert control
                generated,known = plant(rows,83,k,s,control['seed'])
                assert known==control['known']
                assert control['data_sha256']==sha(json.dumps(generated).encode())
                exact_replay(generated,known,k,s)
                if 'key' in control:
                    exact_replay(generated,control['key'],k,s)
                    assert target and target['data_sha256']==sha(json.dumps(rows).encode())
                else:
                    assert target is None
                if target and 'key' in target:
                    exact_replay(rows,target['key'],k,s)
    for item in receipt['cases']:
        if 'label' not in item:
            continue
        log = (HERE/(item['label']+'.log')).read_bytes()
        assert item['log_sha256']==sha(log)
        text = log.decode()
        assert re.search(r'^status: '+item['status']+r'\s*$',text,re.M)
        started = re.search(r'Starting search at ([\d.]+)s with 16 workers',text)
        times[item['label']] = float(started.group(1)) if started else None
        receipt_status[item['stage']+'_'+item['status']] += 1
    result = dict(status='PASS',source_sha256=sha(source),code_sha256=sha(Path(__file__).read_bytes()),
                  min_width_by_framing_stride=bounds,gap_witnesses=gaps,counts=dict(receipt_status),
                  all_positive_widths={f'{i}:{yes}':n for (i,yes),n in all_width_counts.items()},
                  search_start_seconds=times,names=names,supplements=check_supplements(data,all_rows,names))
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(result['counts'],result['all_positive_widths'])


if __name__=='__main__':
    main()
