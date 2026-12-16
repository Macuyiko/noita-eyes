"""Independent inverse-position valuation of every encoded prefix variable."""
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import pycryptosat

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
REFERENCE=ROOT/'experiments/pair_lazy_physics/audit.py'
spec=importlib.util.spec_from_file_location('independent_prior_audit',REFERENCE);R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sat(c,v):return any(v[abs(x)]==(x>0) for x in c)


def cnf(path):
    blob=gzip.open(path,'rb').read();lines=blob.decode().splitlines();h=lines[0].split()
    clauses=[list(map(int,line.split()))[:-1] for line in lines[1:]]
    assert h[:2]==['p','cnf'] and len(clauses)==int(h[3])
    return hashlib.sha256(blob).hexdigest(),int(h[2]),clauses


def extension(values,chart,rows,n,constant,events,top):
    values=list(values)+[False]*(top+1-len(values));values[constant]=True
    pos=[list(range(n)) for row in rows];counts=[0]*len(rows);links=set();pairs=list(itertools.combinations(range(n),2))
    steps=[[] for row in rows]
    for event in events:
        if event['kind']=='link':
            key=(event['window'],event['offset']);assert key not in links;links.add(key);continue
        assert event['kind']=='step';s=event['spec'];p,t=s['panel'],s['time'];assert t==counts[p]
        assert s['eye']==rows[p][t];counts[p]+=1;slot=chart[s['eye']]
        if slot<len(pairs):
            a,b=pairs[slot];low,high=sorted((pos[p][a],pos[p][b]));assert low>0
            x,y=pos[p].index(low),pos[p].index(high);pivot=pos[p].index(0)
        else:low=high=None;x=y=None;pivot=pos[p].index(0)
        for i,v in enumerate(s['selected']):values[v]=i in (low,high)
        for i in range(1,n):
            values[s['lows'][i-1]]=i==low;values[s['highs'][i-1]]=i==high
            values[s['prefixes'][i-1]]=low is not None and low<=i
        for c in range(n):values[s['lowcard'][c]]=c==x;values[s['highcard'][c]]=c==y
        if low is not None:pos[p][x],pos[p][y],pos[p][pivot]=0,low,high
        assert sorted(pos[p])==list(range(n))
        for i,row in enumerate(s['head']):
            for c,v in enumerate(row):values[v]=pos[p][c]==i
        steps[p].append(s)
    return values,counts,steps,links


def validate_geometry(values,q,rows,windows,n):
    pairs=list(itertools.combinations(range(n),2));m=len(q);primary=R.values_for_chart(n,m,q,len(windows))
    end=m*m+m*n+m
    assert values[1:end+1]==primary[1:end+1]
    for j,(a,s,b,t,l) in enumerate(windows):
        action=[next(y for y in range(n) if values[1+end+j*n*n+x*n+y]) for x in range(n)]
        assert sorted(action)==list(range(n))
        for c,d in zip(rows[a][s:s+l],rows[b][t:t+l]):
            if q[c]>=len(pairs):assert c==d
            else:assert q[d]<len(pairs) and sorted(action[x] for x in pairs[q[c]])==list(pairs[q[d]])


def phase_audit(receipt,rows,windows,truths):
    n=receipt['n'];m=n*(n-1)//2+receipt['aux'];h,top,clauses=cnf(HERE/(receipt['name']+'.base.cnf.gz'))
    assert h==receipt['base_cnf_sha256'] and top==receipt['base_variables']
    assert receipt['constant']==top
    path=HERE/(receipt['name']+'.candidates.jsonl');assert sha(path)==receipt['candidate_file_sha256']
    records=[json.loads(line) for line in path.read_text().splitlines()];events=[];chunks=[];totalvars=top
    basetop=top-1;checkedtruth=0
    for record in records:
        i=record['iteration'];entry=receipt['trace'][i];q=record['chart'];assert digest(q)==entry['chart_sha256']
        mp=HERE/f'{receipt["name"]}_{i:04}.model.json.gz';assert sha(mp)==record['model_sha256']==entry['model_sha256']
        values=json.loads(gzip.open(mp,'rt').read());assert len(values)==totalvars+1
        assert all(sat(c,values) for c in clauses)
        validate_geometry(values,q,rows,windows,n)
        expected,depths,steps,links=extension(values[:basetop+1],q,rows,n,top,events,totalvars)
        assert values[basetop+1:]==expected[basetop+1:]
        assert depths==entry['depths'] and len(links)==entry['linked_cells']
        w,_,fails=R.codec(rows,q,n)
        errors=[]
        for p,t in enumerate(fails):
            if t is not None:errors.append(dict(kind='prefix',panel=p,end=t,labels=sorted(set(rows[p][:t+1]))))
        for j,(a,s,b,t,l) in enumerate(windows):
            if fails[a] is not None or fails[b] is not None:continue
            for k in range(l):
                if w[a][s+k]!=w[b][t+k]:
                    errors.append(dict(kind='word',window=j,offset=k,labels=sorted(set(rows[a][:s+k+1])|set(rows[b][:t+k+1]))));break
        assert errors==record['errors']
        if not errors:assert R.feasible(rows,q,windows,n);continue
        request=list(depths)
        for error in errors:
            if error['kind']=='prefix':request[error['panel']]=max(request[error['panel']],error['end']+1)
            else:
                a,s,b,t,l=windows[error['window']];k=error['offset'];request[a]=max(request[a],s+k+1);request[b]=max(request[b],t+k+1)
        assert request==record['requested_depths']
        ch=receipt['chunks'][record['chunk']];assert record['chunk']==len(chunks);chunks.append(ch)
        hh,newtop,extra=cnf(HERE/ch['name']);assert hh==ch['cnf_sha256'] and newtop==ch['variables']
        events.extend(ch['events']);totalvars=newtop;clauses.extend(extra)
        for qtrue in truths:
            base=R.truth_values(n,m,qtrue,rows,windows)
            v,depths2,_,links2=extension(base,qtrue,rows,n,top,events,totalvars)
            assert depths2==ch['depths']==request and len(links2)==ch['linked_cells']
            assert all(sat(c,v) for c in clauses);checkedtruth+=1
        # Available links must be complete, not merely the recorded subset.
        available={(j,k) for j,(a,s,b,t,l) in enumerate(windows) for k in range(l) if request[a]>s+k and request[b]>t+k}
        actual={(e['window'],e['offset']) for e in events if e['kind']=='link'};assert available==actual
    assert len(chunks)==len(receipt['chunks']) and totalvars==receipt['final_variables'] and len(clauses)==receipt['final_clauses']
    if receipt['status']=='FULL_PHYSICAL_KEY':assert R.feasible(rows,receipt['chart'],windows,n)
    return dict(name=receipt['name'],candidates=len(records),chunks=len(chunks),truth_assignment_checks=checkedtruth,
                final_depths=receipt['final_depths'],linked_cells=receipt['linked_cells'])


def extra_transition_oracle():
    # Independent literal oracle; exercise the frozen circuit via another set
    # of assumptions covering EVERY wrong next-head bit, not just its pivot.
    from circuit import Circuit
    n=4;pairs=list(itertools.combinations(range(n),2));bits=[[1+c*n+x for x in range(n)] for c in range(7)]
    normal=[29+c for c in range(7)];m=dict(n=n,top=35,bits=bits,normal=normal);units=[]
    for c in range(7):
        units.append([normal[c] if c<6 else -normal[c]])
        for x in range(n):units.append([bits[c][x] if c<6 and x in pairs[c] else -bits[c][x]])
    wrong=0;legal=0;illegal=0
    for head in itertools.permutations(range(n)):
        for c in range(7):
            cc=Circuit(m,[[c]],[],initial=list(head));cc.extend([1]);solver=pycryptosat.Solver(threads=1)
            for cl in units+cc.clauses:solver.add_clause(cl)
            valid=c==6 or head[0] not in pairs[c];assert solver.solve(time_limit=2)[0] is valid
            if not valid:illegal+=1;continue
            legal+=1;pos=[head.index(x) for x in range(n)]
            if c<6:
                x,y=pairs[c]
                if pos[x]>pos[y]:x,y=y,x
                i,j=pos[x],pos[y];pivot=pos.index(0);pos[x],pos[y],pos[pivot]=0,i,j
            for i,row in enumerate(cc.heads[0][-1]):
                for x,v in enumerate(row):
                    if pos[x]!=i:assert solver.solve(assumptions=[v],time_limit=2)[0] is False;wrong+=1
    return dict(legal=legal,illegal=illegal,every_wrong_next_bit_unsat=wrong)


def main():
    r=json.loads((HERE/'result.json').read_bytes());p=json.loads((HERE/'preflight.json').read_bytes());assert r['complete']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    assert p['hashes']==r['hashes'] and sha(HERE/'sources.json')==p['sources_sha256']
    oldaudit=json.loads((ROOT/'experiments/pair_lazy_physics/audit.json').read_bytes());assert sha(REFERENCE)==oldaudit['auditor_sha256']
    small=[]
    for item in p['tiny']:
        truths=[q for q in itertools.permutations(range(7)) if R.feasible(item['rows'],q,item['windows'],4)]
        assert len(truths)==item['feasible_charts']
        assert bool(truths)==(item['receipt']['status']=='FULL_PHYSICAL_KEY')
        small.append(phase_audit(item['receipt'],item['rows'],item['windows'],truths))
    sources=json.loads((HERE/'sources.json').read_bytes());known=[]
    for i,(s,k) in enumerate(zip(sources,p['known'])):
        h,top,clauses=cnf(HERE/f'known{i}.cnf.gz');assert h==k['cnf_sha256'] and top==k['variables']
        assert digest(s['chart'])==k['key_sha256'] and R.feasible(s['rows'],s['chart'],WINDOWS,13)
        assert sum(map(len,s['rows']))==1036
        values=R.truth_values(13,83,s['chart'],s['rows'],WINDOWS)
        v,depths,steps,links=extension(values,s['chart'],s['rows'],13,k['constant'],k['events'],top)
        assert depths==list(map(len,s['rows'])) and len(links)==112
        assert all(sat(c,v) for c in clauses)
        known.append(dict(source=i,clauses_checked=len(clauses),variables_checked=top,all_full_keys_pass=True))
    phases=[]
    for receipt in r['phases']:
        assert receipt['threads']==16 and receipt['budget']==180
        if receipt['name']=='paired':s=sources[0];rows=s['rows'];truth=[s['chart']]
        elif receipt['name']=='fresh':s=sources[2];rows=s['rows'];truth=[s['chart']]
        else:
            full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[full[x] for x in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];truth=[]
        assert digest(rows)==receipt['input_sha256'] and digest(WINDOWS)==receipt['windows_sha256']
        phases.append(phase_audit(receipt,rows,WINDOWS,truth))
    if r['stop']=='unknown source recovery gate failed':assert r['actual_unrun'] and not (HERE/'actual.json').exists()
    out=dict(status='PASS',tiny=small,full_known=known,phases=phases,extra_transition_oracle=extra_transition_oracle(),
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),reference_auditor_sha256=sha(REFERENCE),
             scope='Independent inverse-position valuations/every clause/model/refinement/oracles; local native tests use frozen circuit; no full independent UNSAT certificate')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
