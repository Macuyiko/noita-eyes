"""Independent position codec, cut reconstruction and every-clause checks."""
import gzip
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sat(c,v):return any(v[abs(x)]==(x>0) for x in c)


def codec(rows,q,n):
    pairs=list(itertools.combinations(range(n),2));words=[];states=[];fails=[]
    assert sorted(q)==list(range(len(q)))
    for p,row in enumerate(rows):
        pos=list(range(n));word=[];history=[pos[:]];failed=None
        for t,c in enumerate(row):
            s=q[c]
            if s>=len(pairs):word.append(['aux',c]);history.append(pos[:]);continue
            x,y=pairs[s]
            if pos[x]>pos[y]:x,y=y,x
            i,j=pos[x],pos[y]
            if i==0:failed=t;break
            old=pos[:];pivot=pos.index(0);pos[x],pos[y],pos[pivot]=0,i,j
            assert sorted(pos)==list(range(n))
            # Forward output recovered by inverse positions at the read sites.
            recovered=tuple(sorted((old.index(i),old.index(j))))
            assert recovered==pairs[s]
            reverse=[i if z==0 else j if z==i else 0 if z==j else z for z in pos]
            assert reverse==old
            word.append([i,j]);history.append(pos[:])
        words.append(word);states.append(history);fails.append(failed)
    return words,states,fails


def feasible(rows,q,windows,n):
    w,_,fails=codec(rows,q,n)
    return all(t is None for t in fails) and all(w[a][s:s+l]==w[b][t:t+l] for a,s,b,t,l in windows)


def values_for_chart(n,total,q,k):
    # Formula-indexed primary variables, independent of producer allocation.
    bits=total*total;normal=bits+total*n;gstart=normal+total;top=gstart+k*n*n+2*total*(total-1)+2*k*n*(n-1)
    v=[False]*(top+1);pairs=list(itertools.combinations(range(n),2))
    for c,s in enumerate(q):
        v[1+c*total+s]=True;v[1+normal+c]=s<len(pairs)
        if s<len(pairs):
            for x in pairs[s]:v[1+bits+c*n+x]=True
    return v


def truth_values(n,total,q,rows,windows):
    v=values_for_chart(n,total,q,len(windows));words,hist,fails=codec(rows,q,n);assert all(t is None for t in fails)
    start=total*total+total*n+total
    for j,(a,s,b,t,l) in enumerate(windows):
        left,right=hist[a][s],hist[b][t]
        for x in range(n):
            y=right.index(left[x]);v[1+start+j*n*n+x*n+y]=True
    cursor=start+len(windows)*n*n
    def counters(row):
        nonlocal cursor
        cumulative=False
        for x in row[:-1]:cursor+=1;cumulative|=v[x];v[cursor]=cumulative
    for c in range(total):counters([1+c*total+s for s in range(total)])
    for s in range(total):counters([1+c*total+s for c in range(total)])
    for j in range(len(windows)):
        for x in range(n):counters([1+start+j*n*n+x*n+y for y in range(n)])
        for y in range(n):counters([1+start+j*n*n+x*n+y for x in range(n)])
    assert cursor==len(v)-1
    return v


def read_cnf(path):
    blob=gzip.open(path,'rb').read();lines=blob.decode().splitlines();header=lines[0].split()
    clauses=[list(map(int,line.split()))[:-1] for line in lines[1:]]
    assert header[:2]==['p','cnf'] and len(clauses)==int(header[3])
    return blob,int(header[2]),clauses


def proof_clause(proof,q,rows,windows,n):
    total=len(q);pairs=list(itertools.combinations(range(n),2));kind=proof['kind']
    if kind in ('prefix','word'):
        words,_,fails=codec(rows,q,n)
        if kind=='prefix':
            p=proof['panel'];t=proof['end'];assert fails[p]==t
            labels=sorted(set(rows[p][:t+1]))
        else:
            a,s,b,t,l=windows[proof['window']];off=proof['offset'];assert off<l
            assert fails[a] is None and fails[b] is None
            assert words[a][s+off]!=words[b][t+off]
            assert words[a][s:s+off]==words[b][t:t+off]
            labels=sorted(set(rows[a][:s+off+1])|set(rows[b][:t+off+1]))
        assert labels==proof['labels']
        return [-1-c*total-q[c] for c in labels]
    p,s,t=proof['panel'],proof['start'],proof['end'];segment=rows[p][s:t+1]
    events=[c for c in segment if q[c]<len(pairs)];aux=sorted(set(segment)-set(events))
    assert aux==proof['auxiliary']
    normal_start=total*total+total*n
    if kind=='double':
        assert events==[proof['eye'],proof['eye']]
        return [-1-normal_start-proof['eye']]+[1+normal_start+c for c in aux]
    assert kind=='star' and len(events)>=3 and events[0]==events[-2]
    x=proof['card'];assert all(x in pairs[q[c]] for c in events)
    labels=sorted(set(events));assert labels==proof['normal']
    return [-1-total*total-c*n-x for c in labels]+[1+normal_start+c for c in aux]


def closure_check(rows,windows,receipt,n):
    maps=[];normal=set()
    for a,s,b,t,l in windows:
        mapping={x:y for x,y in zip(rows[a][s:s+l],rows[b][t:t+l])};maps.append(mapping)
        for x,y in mapping.items():
            if x!=y:normal.update((x,y))
    seeds=set()
    for row in rows:
        for j in range(len(row)-1):
            previous=[i for i in range(j) if row[i]==row[j]]
            if previous:
                labels=frozenset(row[previous[-1]:j+2])
                if len(labels)<=12 and labels<=normal:seeds.add(labels)
    closed=set(seeds);changed=True
    maps += [{y:x for x,y in m.items()} for m in maps]
    while changed:
        added={frozenset(m[x] for x in s) for s in closed for m in maps if all(x in m for x in s)}
        changed=not added<=closed;closed|=added
    assert sorted(map(sorted,seeds))==receipt['star_seeds']
    assert sorted(map(sorted,closed))==receipt['star_closure']
    minimal=[s for s in closed if not any(t<s for t in closed)]
    assert sorted(map(sorted,minimal))==receipt['star_minimal']


def phase_audit(receipt,rows,windows,n,truths):
    blob,top,clauses=read_cnf(HERE/(receipt['name']+'.cnf.gz'))
    assert hashlib.sha256(blob).hexdigest()==receipt['cnf_sha256'] and top==receipt['variables']
    closure_check(rows,windows,receipt,n)
    base_truth=[truth_values(n,len(q),q,rows,windows) for q in truths]
    for v in base_truth:assert all(sat(c,v) for c in clauses)
    path=HERE/(receipt['name']+'.candidates.jsonl');assert sha(path)==receipt['candidate_file_sha256']
    candidates=[json.loads(line) for line in path.read_text().splitlines()];count=0;types={}
    for candidate in candidates:
        i=candidate['iteration'];entry=receipt['trace'][i];q=candidate['chart']
        modelpath=HERE/f'{receipt["name"]}_{i:05}.model.json.gz'
        assert sha(modelpath)==candidate['model_sha256']==entry['model_sha256']
        values=json.loads(gzip.open(modelpath,'rt').read());assert len(values)==top+1
        assert all(sat(c,values) for c in clauses)
        assert q==[next(s for s in range(len(q)) if values[1+c*len(q)+s]) for c in range(len(q))]
        assert digest(q)==entry['chart_sha256']
        pairs=list(itertools.combinations(range(n),2));total=len(q);gstart=total*total+total*n+total
        for j,(a,s,b,t,l) in enumerate(windows):
            action=[next(y for y in range(n) if values[1+gstart+j*n*n+x*n+y]) for x in range(n)]
            assert sorted(action)==list(range(n))
            for c,d in zip(rows[a][s:s+l],rows[b][t:t+l]):
                if q[c]>=len(pairs):assert c==d and q[d]>=len(pairs)
                else:assert q[d]<len(pairs) and sorted(action[x] for x in pairs[q[c]])==list(pairs[q[d]])
        for item in candidate['proofs']:
            clause=proof_clause(item['proof'],q,rows,windows,n);assert clause==item['clause']
            assert not sat(clause,values)
            for v in base_truth:assert sat(clause,v)
            clauses.append(clause);count+=1;kind=item['proof']['kind'];types[kind]=types.get(kind,0)+1
        if not candidate['proofs']:assert feasible(rows,q,windows,n)
    assert count==receipt['cuts']
    if receipt['status']=='FULL_PHYSICAL_KEY':assert feasible(rows,receipt['chart'],windows,n)
    return dict(name=receipt['name'],candidate_count=len(candidates),cuts=count,cut_types=types,base_supplied_assignments=len(truths))


def main():
    r=json.loads((HERE/'result.json').read_bytes());p=json.loads((HERE/'preflight.json').read_bytes());assert r['complete']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    assert r['hashes']==p['hashes'];assert sha(HERE/'sources.json')==p['sources_sha256']
    small=[]
    for item in p['tiny']:
        truths=[q for q in itertools.permutations(range(7)) if feasible(item['rows'],q,item['windows'],4)]
        assert len(truths)==item['feasible_charts']
        assert bool(truths)==(item['receipt']['status']=='FULL_PHYSICAL_KEY')
        small.append(phase_audit(item['receipt'],item['rows'],item['windows'],4,truths))
    sources=json.loads((HERE/'sources.json').read_bytes())
    for s,known in zip(sources,p['supplied']):
        assert sum(map(len,s['rows']))==1036 and set(c for row in s['rows'] for c in row)==set(range(83))
        assert all(row[1:3]==[66,5] for row in s['rows'])
        assert all(a!=b for row in s['rows'] for a,b in zip(row,row[1:]))
        assert feasible(s['rows'],s['chart'],WINDOWS,13)
        heads=list(itertools.combinations(range(1,13),2));words,_,_=codec(s['rows'],s['chart'],13)
        auxlabels=[s['chart'].index(slot) for slot in range(78,83)]
        assert [[heads.index(tuple(op)) if op[0]!='aux' else 66+auxlabels.index(op[1]) for op in word] for word in words]==s['inputs']
        assert digest(s['chart'])==known['key_sha256']
    phases=[]
    for receipt in r['phases']:
        assert receipt['threads']==16 and receipt['budget']==180
        if receipt['name'].startswith('source'):
            s=sources[int(receipt['name'][-1])];rows=s['rows'];truth=[s['chart']]
        else:
            full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[full[x] for x in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];truth=[]
        assert digest(rows)==receipt['input_sha256'] and digest(WINDOWS)==receipt['windows_sha256']
        phases.append(phase_audit(receipt,rows,WINDOWS,13,truth))
    if r['stop']=='unknown source recovery gate failed':assert r['actual_unrun'] and not (HERE/'actual.json').exists()
    out=dict(status='PASS',tiny=small,phases=phases,source_codec_cells=2072,
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             scope='Independent codec/cut formulas/closure, every saved model against all prior clauses, supplied base assignments; no large independent UNSAT proof')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
