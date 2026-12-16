"""Independent entry valuation with frozen N738 prefix/codec auditor."""
import itertools
import json
from pathlib import Path
import base
from circuit import Circuit
import validator as V

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ORIGINAL=V.R.truth_values

def layout(n,total,rows,windows):
    # Independently count geometry primaries and sequential one-hot auxiliaries.
    old=total*total+total*n+total+len(windows)*n*n+2*total*(total-1)+2*len(windows)*n*(n-1)
    top=old+1;constant=top;events=[];maximum={}
    for a,s,b,t,l in windows:
        maximum[a]=max(maximum.get(a,0),s);maximum[b]=max(maximum.get(b,0),t)
    for p in sorted(maximum):
        for t in range(maximum[p]):
            vs=list(range(top+1,top+n+1));top+=n;events.append((p,t,rows[p][t],vs))
    pivots=[]
    for j,(a,s,b,t,l) in enumerate(windows):
        left=list(range(top+1,top+n+1));right=list(range(top+n+1,top+2*n+1));top+=2*n
        pivots.append((j,a,s,b,t,left,right))
    return old,top,constant,events,pivots

def truth(n,total,q,rows,windows):
    v=ORIGINAL(n,total,q,rows,windows);old,top,constant,events,pivots=layout(n,total,rows,windows)
    assert len(v)==old+1;v.extend([False]*(top-old));v[constant]=True
    pairs=list(itertools.combinations(range(n),2));last={}
    for p,t,c,zs in events:
        last.setdefault(p,{0})
        if q[c]<len(pairs):last[p]=set(pairs[q[c]])
        for x,z in enumerate(zs):v[z]=x in last[p]
    _,history,fail=V.R.codec(rows,q,n);assert all(x is None for x in fail)
    for j,a,s,b,t,left,right in pivots:
        for x in range(n):v[left[x]]=history[a][s][x]==0;v[right[x]]=history[b][t][x]==0
    return v

def validate_entry(v,q,rows,windows,n):
    old,top,constant,events,pivots=layout(n,len(q),rows,windows)
    assert v[constant];pairs=list(itertools.combinations(range(n),2));last={};at={}
    for p,t,c,zs in events:
        last.setdefault(p,{0});at.setdefault(p,{0:{0}})
        if q[c]<len(pairs):last[p]=set(pairs[q[c]])
        for x,z in enumerate(zs):assert v[z]==(x in last[p])
        at[p][t+1]=set(last[p])
    gstart=len(q)*len(q)+len(q)*n+len(q)
    for j,a,s,b,t,left,right in pivots:
        aa=[x for x,z in enumerate(left) if v[z]];bb=[x for x,z in enumerate(right) if v[z]]
        assert len(aa)==len(bb)==1;x,y=aa[0],bb[0]
        assert x in at.get(a,{0:{0}})[s] and y in at.get(b,{0:{0}})[t]
        if q[rows[a][s]]<len(pairs):assert x not in pairs[q[rows[a][s]]]
        if q[rows[b][t]]<len(pairs):assert y not in pairs[q[rows[b][t]]]
        assert v[1+gstart+j*n*n+x*n+y]

def main():
    result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    assert result['complete']
    for name,h in result['hashes'].items():assert V.sha(ROOT/name)==h
    for new,old in [('geometry.py','base.py'),('replay.py','replay.py'),('circuit.py','circuit.py'),('engine.py','run.py'),('validator.py','audit.py')]:
        assert V.sha(HERE/new)==V.sha(ROOT/'experiments/pivot_prefix_circuits'/old)
    V.R.truth_values=truth
    original_validate=V.validate_geometry
    def checked(v,q,rows,windows,n):original_validate(v,q,rows,windows,n);validate_entry(v,q,rows,windows,n)
    V.validate_geometry=checked
    sources=json.loads((ROOT/'experiments/pivot_matched_stutter/sources.json').read_bytes())
    known=[];entry_clauses=0
    for s,expected in zip(sources,pre['known'],strict=True):
        m=base.build(s['rows'],V.WINDOWS);c=Circuit(m,s['rows'],V.WINDOWS)
        c.extend(list(map(len,s['rows'])))
        v=truth(13,83,s['chart'],s['rows'],V.WINDOWS)
        assert len(v)==m['top']+1;validate_entry(v,s['chart'],s['rows'],V.WINDOWS,13)
        actual,depths,_,links=V.extension(v,s['chart'],s['rows'],13,c.true,c.events,c.top)
        assert all(V.sat(clause,actual) for clause in m['clauses']+c.clauses)
        assert expected['clauses']==len(m['clauses'])+len(c.clauses) and expected['variables']==c.top
        entry_clauses+=m['entry']['clauses'];known.append(expected)
    tinydata=json.loads((ROOT/'experiments/pair_lazy_physics/preflight.json').read_bytes())['tiny'];tiny=[]
    for i,f in enumerate(tinydata):
        truths=[q for q in itertools.permutations(range(7)) if V.R.feasible(f['rows'],q,f['windows'],4)]
        r=pre['tiny'][i]['receipt'];assert len(truths)==pre['tiny'][i]['oracle_count']
        tiny.append(V.phase_audit(r,f['rows'],f['windows'],truths))
    phases=[]
    for i,r in enumerate(result['phases']):
        if r['name'].startswith('matched_source'):
            s=sources[int(r['name'][-1])];phases.append(V.phase_audit(r,s['rows'],V.WINDOWS,[s['chart']]))
        else:
            rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
            phases.append(V.phase_audit(r,[rows[x] for x in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']],V.WINDOWS,[]))
    failed=any(r['status']!='FULL_PHYSICAL_KEY' for r in result['phases'] if r['name'].startswith('matched_source'))
    if failed:assert result['actual_unrun']
    out=dict(status='PASS',known_full_clause_checks=sum(r['clauses'] for r in known),
             known_entry_clause_checks=entry_clauses,tiny=tiny,phases=phases,
             unknown_source_gate_passed=not failed,actual_unrun=result['actual_unrun'],
             source_result_sha256=V.sha(HERE/'result.json'),auditor_sha256=V.sha(Path(__file__)),
             helper_hashes={str(p.relative_to(ROOT)):V.sha(p) for p in [HERE/'validator.py',V.REFERENCE]},
             scope='Independent entry semantics/full known valuation/native models/chunks/codec; no large UNSAT certificate or independent full-CNF regeneration')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('tiny','helper_hashes')}))

if __name__=='__main__':main()
