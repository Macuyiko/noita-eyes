"""Independent pointwise group/action, decoding and component verification."""
import hashlib,json
from pathlib import Path
PTH=Path(__file__).resolve().parent;ROOT=PTH.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((PTH/'result.json').read_bytes())
assert r['code_sha256']==sha((PTH/'run.py').read_bytes()) and r['plan_sha256']==sha((PTH/'PLAN.md').read_bytes())
assert r['archive_sha256']==sha(Path('C:/Users/Seppe/Desktop/eyes/GAK_SOLVER_HANDOFF.md').read_bytes())=='386f6fed18b71007d288c870ffea67b7438699f002ab392d181924b8d5ded9d2'
assert r['corpus_sha256']==sha((ROOT/'data/corpus.json').read_bytes())
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
e=r['example'];heads=e['heads'];p=e['P'];q=e['Q'];generators=[p,q]
assert len(heads)==len(set(heads))==37 and sorted(p)==sorted(q)==list(range(83))
assert e['key_sha256']==sha(dump([heads,p,q]))
blocks=[list(range(2*i,2*i+2)) for i in range(34)]+[list(range(68+5*i,73+5*i)) for i in range(3)]
assert heads==[b[0] for b in blocks]
for block in blocks:
    for i,c in enumerate(block):assert p[c]==block[(i+1)%len(block)] and q[c]==block[(1-i)%len(block)]
states={tuple(item['permutation']) for item in e['group']};assert len(states)==len(e['group'])==20
identity=tuple(range(83));assert identity in states and tuple(p) in states and tuple(q) in states
for item in e['group']:
    perm=item['permutation'];assert sorted(perm)==list(range(83))
    for c in range(83):
        target=c
        for operation in reversed(item['word']):target=generators[operation][target]
        assert perm[c]==target
for a in states:
    assert tuple(a.index(i) for i in range(83)) in states
    for b in states:assert tuple(a[b[i]] for i in range(83)) in states
assert any(p[q[c]]!=q[p[c]] for c in range(83))
def point_orbits(gens):
    unseen=set(range(83));orbits=[]
    while unseen:
        seen={min(unseen)};todo=list(seen)
        while todo:
            c=todo.pop()
            for g in gens:
                nxt=g[c]
                if nxt not in seen:seen.add(nxt);todo.append(nxt)
        orbits.append(sorted(seen));unseen-=seen
    return sorted(orbits)
assert point_orbits(generators)==e['orbits']==sorted(blocks)
assert {s[h] for s in states for h in heads}==set(range(83))
assert len({s[0] for s in states})==2
checks=0
for state in states:
    inv={card:pos for pos,card in enumerate(state)}
    for a,h in enumerate(heads):
        assert heads.index(inv[state[h]])==a
        g=q if a==36 else p
        for k in heads:assert state[h]!=state[g[k]];checks+=1
state=list(range(83));out=[];plain=[]
assert e['input_sha256']==sha(dump(e['plaintext'])) and e['output_sha256']==sha(dump(e['ciphertext']))
for letter,c in zip(e['plaintext'],e['ciphertext']):
    assert state[heads[letter]]==c;out.append(c)
    plain.append(heads.index(state.index(c)))
    g=q if letter==36 else p;state=[state[g[j]] for j in range(83)]
assert plain==e['plaintext'] and len(plain)==len(e['ciphertext'])==248
assert set(plain)==set(range(37)) and set(out)==set(range(83)) and all(a!=b for a,b in zip(out,out[1:]))
actual=r['actual'];windows=[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'W4',71,34]];assert windows==actual['windows']
parent=list(range(83))
def find(x):
    while parent[x]!=x:x=parent[x]
    return x
edges=[]
for k,(na,a,nb,b,n) in enumerate(windows):
    forward={};back={}
    for t in range(n):
        x,y=rows[na][a+t],rows[nb][b+t];assert forward.setdefault(x,y)==y and back.setdefault(y,x)==x
        edges.append([k,t,x,y]);parent[find(x)]=find(y)
assert edges==actual['edges'] and len(edges)==99
components={}
for c in range(83):components.setdefault(find(c),[]).append(c)
components=sorted(components.values());assert components==actual['components']
extensions=[]
for k,rec in enumerate(actual['relative_extensions']):
    perm=rec['permutation'];assert sorted(perm)==list(range(83)) and rec['key_sha256']==sha(dump(perm))
    for which,_,x,y in edges:
        if which==k:assert perm[x]==y
    assert all({perm[c] for c in component}==set(component) for component in components);extensions.append(perm)
assert point_orbits(extensions)==components
def encode_letters(letters):
    state=list(range(83));cipher=[]
    for letter in letters:
        cipher.append(state[heads[letter]]);g=q if letter==36 else p
        state=[state[g[j]] for j in range(83)]
    return cipher
# Post-construction illustrative consequence, not an untouched prediction.
left=encode_letters([0,0,0]);right=encode_letters([1,0,0])
assert left==[0,1,0] and right==[2,1,0] and left[1:]==right[1:]
assert left[0]==left[2] and right[0]!=right[2]
entry=dict(timing='Derived after constructing example; no model/key change',plaintexts=[[0,0,0],[1,0,0]],ciphertexts=[left,right],common_word_interval=[1,3],scope='Ordinaryfixed-head entry requirement fails in this different independent-head model')
out=dict(result_sha256=sha((PTH/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),group_order=20,output_coverage=83,distinct_heads=37,no_repeat_checks=checks,one_symbol_decodes=20*37,coverage_word_length=len(plain),actual_component_sizes=sorted(map(len,components),reverse=True),completed_relative_maps=3,entry_counterexample=entry,scope='IndependentheadMODELcounterexample+conditionalorbitbound; notactualcipherkey-oridentifiedgroup')
(PTH/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
