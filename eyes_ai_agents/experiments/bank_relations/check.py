"""Independent inverse ownership, graph components, dense rational ranks."""
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build(rows,n,H,links,allow=False):
    events=[];structural=[];graph={b:set() for b in range(n) if b!=H}
    for i,row in enumerate(rows):
        owners={b:b for b in graph};center=H;tokens=[];history=[]
        for j,c in enumerate(row):
            if c==center:
                b=None
                if not allow:structural.append(dict(kind='FORBIDDEN_IDENTITY',cell=[i,j]))
            else:
                b=next(t for t,v in owners.items() if v==c);owners[b]=center;center=c
            previous=[k for k,t in enumerate(tokens) if t==b] if b is not None else []
            start=previous[-1]+1 if previous else 0
            history.append((b,bool(previous),set(t for t in tokens[start:] if t is not None)));tokens.append(b)
        events.append(history)
    pairs=[]
    for i,s,j,t,length in links:
        for z in range(length):
            ca=[i,s+z];cb=[j,t+z];a=events[i][s+z][0];b=events[j][t+z][0];pairs.append((ca,cb))
            if (a is None)!=(b is None):structural.append(dict(kind='IDENTITY_MISMATCH',cells=[ca,cb]))
            elif a is not None:graph[a].add(b);graph[b].add(a)
    components=[];seen=set()
    for v in sorted(graph):
        if v in seen:continue
        pending=[v];g=set()
        while pending:
            x=pending.pop()
            if x in g:continue
            g.add(x);pending.extend(graph[x]-g)
        seen|=g;components.append(sorted(g))
    equations=[]
    for ca,cb in pairs:
        a,ar,A=events[ca[0]][ca[1]];b,br,B=events[cb[0]][cb[1]]
        if a is None or b is None or not ar or not br:continue
        d=len(A)-len(B)
        coeff=[len(A&set(g))-len(B&set(g))+(d if a in g else 0) for g in components]
        equations.append(dict(cells=[ca,cb],coefficients=coeff,rhs=d))
    return dict(H=H,components=components,equations=equations,structural=structural)

def dense_rank(equations,columns):
    a=[[Fraction(x) for x in e['coefficients']+[e['rhs']]] for e in equations];row=0
    for col in range(columns):
        pivot=next((i for i in range(row,len(a)) if a[i][col]),None)
        if pivot is None:continue
        a[row],a[pivot]=a[pivot],a[row];v=a[row][col];a[row]=[x/v for x in a[row]]
        for i in range(len(a)):
            if i!=row and a[i][col]:
                v=a[i][col];a[i]=[x-v*y for x,y in zip(a[i],a[row])]
        row+=1
    return row,any(not any(v[:-1]) and v[-1] for v in a)

def check(problem,elimination,rows,n,H,links,allow=False):
    expected=build(rows,n,H,links,allow);assert problem==expected
    rank,inconsistent=dense_rank(problem['equations'],len(problem['components']))
    status='STRUCTURAL_CONTRADICTION' if problem['structural'] else 'RATIONAL_INCONSISTENT' if inconsistent else 'REAL_CONSISTENT'
    assert elimination['status']==status
    # Producer stops at a first inconsistency; its partial rank is not full rank.
    if not inconsistent:assert elimination['rank']==rank and elimination['nullity']==len(problem['components'])-rank
    if elimination['certificate']:
        certificate=elimination['certificate'];sums=[Fraction(0)]*(len(problem['components'])+1)
        for j,w in certificate['weights'].items():
            e=problem['equations'][int(j)];sums=[x+Fraction(w)*y for x,y in zip(sums,e['coefficients']+[e['rhs']])]
        assert not any(sums[:-1]) and sums[-1]!=0 and str(sums[-1])==certificate['nonzero_rhs']

def physical(deck,k,rows):
    result=[]
    for row in rows:
        pos={b:i for i,b in enumerate(deck)};ops=[]
        for c in row:
            p=pos[c];ops.append(p)
            for b in pos:
                old=pos[b]
                if b==c:pos[b]=k
                elif p<old<=k:pos[b]-=1
                elif k<=old<p:pos[b]+=1
        result.append(ops)
    return result

def satisfy(problem,deck,k):
    assert not problem['structural'];values=[]
    for group in problem['components']:
        colors={int(b in deck[:k]) for b in group};assert len(colors)==1;values.append(colors.pop())
    assert all(sum(a*b for a,b in zip(e['coefficients'],values))==e['rhs'] for e in problem['equations'])

def main():
    report=read(OUT/'report.json');pre=read(OUT/'preflight.json');data=read(OUT/'input.json')
    for f,h in report['hashes'].items():assert sha(HERE/f)==h
    assert sha(OUT/'input.json')==report['input_sha256'] and sha(OUT/'preflight.json')==report['preflight_sha256']
    assert sha(ROOT/'data/corpus.json')==data['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=read(ROOT/'data/corpus.json')['full'];assert sum(map(len,full.values()))==1036
    assert data['rows']==[full[name][:-10] for name in data['panel_order']] and sum(map(len,data['rows']))==946
    assert data['alignments']==[[2,39,2,74,32],[6,57,8,58,33],[6,68,7,71,34]] and data['centers']==list(range(83))
    assert len(report['actual'])==83
    for H,r in enumerate(report['actual']):check(r['problem'],r['elimination'],data['rows'],83,H,data['alignments'])
    tiny_path=ROOT/'experiments/order_completion/results/preflight.json';assert sha(tiny_path)==pre['tiny_source_sha256']
    count=0
    for case,record in zip(read(tiny_path)['tiny_cases'],pre['tiny_cases']):
        p=case['input'];prob=build(p['rows'],p['n'],p['H'],p['alignments'],p['allow_center']);matches=0
        for deck in itertools.permutations(range(p['n'])):
            k=deck.index(p['H']);q=physical(deck,k,p['rows']);used={x for row in q for x in row}
            if len(used)>p['cap'] or (not p['allow_center'] and k in used):continue
            if not all(q[a][s:s+l]==q[b][t:t+l] for a,s,b,t,l in p['alignments']):continue
            satisfy(prob,deck,k);matches+=1
        assert record['compatible_physical_keys']==matches;count+=matches
    assert count==pre['compatible_physical_keys']==214
    key_hashes={}
    for plant in pre['plants']:
        sources=list(plant['source_hashes'])
        for f,h in plant['source_hashes'].items():assert sha(ROOT/f)==h
        truth=read(ROOT/sources[0]);old=read(ROOT/sources[1]);key=truth['key'];H=key['deck'][key['depth']]
        check(plant['problem'],plant['elimination'],old['rows'],83,H,old.get('alignments',[]))
        satisfy(plant['problem'],key['deck'],key['depth'])
        key_hashes[plant['case']]=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    counts={s:sum(r['elimination']['status']==s for r in report['actual']) for s in report['status_counts']};assert counts==report['status_counts']
    result=dict(status='PASS',checker_sha256=sha(__file__),report_sha256=sha(OUT/'report.json'),actual_centers=83,
                status_counts=counts,tiny_physical_keys=214,full_known_keys=4,key_sha256_canonical_json=key_hashes,
                limitation='Necessary model-conditional relations only; real consistency is not binary bank feasibility, key recovery, or Noita plaintext.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result))

if __name__=='__main__':main()
