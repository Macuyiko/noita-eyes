from pathlib import Path
import hashlib,json

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
for name,digest in r['hashes'].items():assert sha(R/name)==digest
rows=json.loads((R/'data/corpus.json').read_text())['full']
assert sum(map(len,rows.values()))==1036

def dsu(edge_sets):
    parent=list(range(83))
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    for edges in edge_sets:
        for x,y in edges:parent[root(x)]=root(y)
    groups={}
    for x in range(83):groups.setdefault(root(x),[]).append(x)
    return sorted(groups.values(),key=lambda g:(-len(g),g))

edges=[]
for a,s,e,b,t,u in r['windows']:
    assert e-s==u-t
    forward={};back={}
    for i in range(e-s):
        x,y=rows[a][s+i],rows[b][t+i]
        assert forward.get(x,y)==y and back.get(y,x)==x
        forward[x]=y;back[y]=x
    edges.append(list(forward.items()))
assert dsu(edges)==r['components']
assert len(r['components'][0])==68 and [50,71] in r['components']

f=r['fixture'];gs=f['updates'];heads=f['heads']
assert len(gs)==len(heads)==len(set(heads))==38
assert hashlib.sha256(json.dumps([gs,heads],separators=(',',':')).encode()).hexdigest()==r['fixture_key_sha256']
inverses=[];cost=0
for g in gs:
    assert sorted(g)==list(range(83))
    inverse=[0]*83
    for x,y in enumerate(g):inverse[y]=x
    inverses.append(inverse)
    visited=set();cycles=0
    for x in range(83):
        if x in visited:continue
        cycles+=1;y=x
        while y not in visited:visited.add(y);y=g[y]
    assert 83-cycles<=2;cost+=83-cycles
assert cost==76
for a,inv in enumerate(inverses):assert inv[heads[a]] not in heads
assert dsu([list(enumerate(g)) for g in gs])==f['orbits']
assert sorted(map(len,f['orbits']))==[2]*7+[69]
positions=list(range(83));decoded=[];outputs=[]
for expected,c in zip(f['input_word'],f['ciphertext']):
    assert positions[c] in heads
    a=heads.index(positions[c]);assert a==expected;decoded.append(a)
    outputs.append(positions.index(heads[a]))
    positions=[inverses[a][pos] for pos in positions]
assert outputs==f['ciphertext'] and set(outputs)==set(range(83))
assert all(a!=b for a,b in zip(outputs,outputs[1:]))

def verify_census(data,pair,h,saved):
    failures=[];firsts={};traces={}
    for name,row in data.items():
        indices=[i for i in range(h,len(row)) if row[i] in pair]
        traces[name]=[[i,row[i]] for i in indices]
        if indices:firsts[name]=row[indices[0]]
        for i,j in zip(indices,indices[1:]):
            assert not any(v in pair for v in row[i+1:j])
            if row[i]==row[j]:failures.append([name,i,j,row[i]])
    assert traces==saved['traces'] and failures==saved['violations']
    assert firsts==saved['firsts'] and (len(set(firsts.values()))<=1)==saved['shared_first']

for h in [0,1]:
    saved=r['actual'][str(h)];verify_census(rows,{50,71},h,saved)
    assert ['E1',68,75,71] in saved['violations'] and len(saved['violations'])==2
for j in range(7):
    filtered=[v for v in outputs if v in {69+2*j,70+2*j}]
    assert all(a!=b for a,b in zip(filtered,filtered[1:]))
for control in r['controls']:
    q=control['rename'];assert sorted(q)==list(range(83))
    changed={n:[q[v] for v in row] for n,row in rows.items()}
    for h in [0,1]:
        saved=control['results'][str(h)];verify_census(changed,{q[50],q[71]},h,saved)
        expected=[[n,i,j,q[v]] for n,i,j,v in r['actual'][str(h)]['violations']]
        assert saved['violations']==expected
receipt=dict(status='PASS',result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)),
             fixture_inputs=38,coverage_word_length=len(outputs),coverage_outputs=83,
             all_input_pair_cases=38*38,local_update_transposition_sum=cost,
             actual_violations_per_framing=2,global_rename_cases=16)
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
