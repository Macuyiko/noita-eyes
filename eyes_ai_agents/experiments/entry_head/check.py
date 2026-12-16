import hashlib
import itertools
import json
from pathlib import Path

p=Path(__file__).resolve().parent;root=p.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((p/'result.json').read_text());c=json.loads((root/'data/corpus.json').read_text())['full']
assert sum(map(len,c.values()))==1036
assert r['input_sha256']==sha(root/'data/corpus.json') and r['code_sha256']==sha(p/'run.py') and r['plan_sha256']==sha(p/'PLAN.md')
windows=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]
def compatible(a,b):
    return all((a[i]==a[j])==(b[i]==b[j]) for i in range(len(a)) for j in range(i))
for record,window in zip(r['actual'],windows):
    an,i,bn,j,length=window;assert record['window']==list(window)
    a=c[an][i:i+length];b=c[bn][j:j+length]
    assert compatible(a,b) and sorted(set(zip(a,b)))==list(map(tuple,record['original']['mapping']))
    x=c[an][i-1:i+length];y=c[bn][j-1:j+length]
    assert not compatible(x,y) and record['extended']['compatible'] is False
    assert record['entry']==[x[0],y[0]]
    offsets=record['extended']['offsets'];assert 0 in offsets
    assert (x[offsets[0]]==x[offsets[1]])!=(y[offsets[0]]==y[offsets[1]])
    for offset,witness in zip(offsets,record['witnesses']):
        assert witness==dict(source=[an,i-1+offset],target=[bn,j-1+offset],raw=[x[offset],y[offset]])
    renamed_a=[(17*z+9)%83 for z in x];renamed_b=[(17*z+9)%83 for z in y]
    assert not compatible(renamed_a,renamed_b)
def inverse_emit(deck,word):
    # Independent card->position representation; update by inverse position map.
    positions=[deck.index(label) for label in range(len(deck))]
    out=[positions.index(0)]
    for permutation in word:
        inv=[permutation.index(i) for i in range(len(deck))]
        positions=[inv[pos] for pos in positions];out.append(positions.index(0))
    return out
perms=list(itertools.permutations(range(3)));rolling=hashlib.sha256();count=0
for a,b,s,t in itertools.product(perms,repeat=4):
    x,y=inverse_emit(a,[s,t]),inverse_emit(b,[s,t]);assert compatible(x,y)
    h={a[k]:b[k] for k in range(3)};assert [h[z] for z in x]==y
    rolling.update(json.dumps([a,b,s,t,x,y],separators=(',',':')).encode()+b'\n');count+=1
assert count==r['tiny_cases']==1296 and rolling.hexdigest()==r['tiny_digest']
assert len(r['large'])==32
for record in r['large']:
    a,b,word=record['initial_a'],record['initial_b'],record['word']
    assert sorted(a)==sorted(b)==list(range(83)) and len(word)==40
    assert all(sorted(v)==list(range(83)) for v in word)
    x,y=inverse_emit(a,word),inverse_emit(b,word)
    assert x==record['outputs_a'] and y==record['outputs_b']
    h={a[k]:b[k] for k in range(83)};assert [h[z] for z in x]==y
assert compatible([0,1,0],[2,0,2]) and not compatible([0,0,1,0],[1,2,0,2])
out=dict(status='PASS',result_sha256=sha(p/'result.json'),audit_code_sha256=sha(Path(__file__)),
         theorem_sha256=sha(p/'THEOREM.md'),tiny_cases=count,large_cases=32,
         incompatible_equal_move_windows=[list(x) for x in windows],
         scope='Ordinary fixed position permutations then emit top; not all plaintext repeats or all deck ciphers')
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
