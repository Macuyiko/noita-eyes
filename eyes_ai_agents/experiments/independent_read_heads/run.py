import collections,hashlib,json
from pathlib import Path
PTH=Path(__file__).resolve().parent;ROOT=PTH.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def compose(a,b):return tuple(a[b[i]] for i in range(len(a)))
def inverse(a):return tuple(a.index(i) for i in range(len(a)))

def main():
    old=Path('C:/Users/Seppe/Desktop/eyes/GAK_SOLVER_HANDOFF.md').read_bytes()
    assert sha(old)=='386f6fed18b71007d288c870ffea67b7438699f002ab392d181924b8d5ded9d2'
    blocks=[list(range(2*i,2*i+2)) for i in range(34)]+[list(range(68+5*i,73+5*i)) for i in range(3)]
    heads=[b[0] for b in blocks];p=list(range(83));q=list(range(83))
    for block in blocks:
        for i,c in enumerate(block):p[c]=block[(i+1)%len(block)];q[c]=block[(1-i)%len(block)]
    p=tuple(p);q=tuple(q);ident=tuple(range(83));generators=[p,q]
    group={ident:[]};queue=collections.deque([ident])
    while queue:
        state=queue.popleft()
        for i,g in enumerate(generators):
            nxt=compose(state,g)
            if nxt not in group:group[nxt]=group[state]+[i];queue.append(nxt)
        assert len(group)<=10000
    assert len(group)==20 and compose(p,q)!=compose(q,p)
    assert all(compose(a,b) in group for a in group for b in group) and all(inverse(a) in group for a in group)
    orbits=sorted({tuple(sorted({g[c] for g in group})) for c in range(83)})
    assert sorted(map(len,orbits))==[2]*34+[5]*3
    assert {g[h] for g in group for h in heads}==set(range(83))
    for state in group:
        for a,h in enumerate(heads):
            nxt=compose(state,q if a==36 else p)
            assert all(state[h]!=nxt[k] for k in heads)
    # Each rawtarget is reached with its orbit's head; controlletters0/36 navigate.
    state=ident;word=[];cipher=[]
    def emit(letter):
        nonlocal state
        word.append(letter);cipher.append(state[heads[letter]]);state=compose(state,q if letter==36 else p)
    for target in range(83):
        letter=next(i for i,block in enumerate(blocks) if target in block)
        desired=next(g for g in group if g[heads[letter]]==target)
        relative=compose(inverse(state),desired)
        for operation in group[relative]:emit(0 if operation==0 else 36)
        assert state==desired;emit(letter);assert cipher[-1]==target
    assert set(word)==set(range(37)) and set(cipher)==set(range(83)) and all(a!=b for a,b in zip(cipher,cipher[1:]))
    state=ident;decoded=[]
    for c in cipher:
        letter=heads.index(inverse(state)[c]);decoded.append(letter);state=compose(state,q if letter==36 else p)
    assert decoded==word
    cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full'];assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
    windows=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]
    maps=[];adj={c:set() for c in range(83)};edges=[]
    for k,(na,a,nb,b,n) in enumerate(windows):
        f={};back={}
        for t in range(n):
            x,y=rows[na][a+t],rows[nb][b+t];assert f.setdefault(x,y)==y and back.setdefault(y,x)==x
            adj[x].add(y);adj[y].add(x);edges.append([k,t,x,y])
        maps.append(f)
    unseen=set(range(83));components=[]
    while unseen:
        seen=set();todo=[min(unseen)]
        while todo:
            c=todo.pop()
            if c not in seen:seen.add(c);todo.extend(adj[c]-seen)
        components.append(sorted(seen));unseen-=seen
    components.sort();extensions=[]
    for f in maps:
        extended=dict(f)
        for component in components:
            free=sorted(set(component)-set(f));missing=sorted(set(component)-set(f.values()))
            assert len(free)==len(missing);extended.update(zip(free,missing))
        perm=[extended[c] for c in range(83)];assert sorted(perm)==list(range(83))
        extensions.append(dict(permutation=perm,key_sha256=sha(dump(perm))))
    out=dict(corpus_sha256=sha(cb),archive_sha256=sha(old),archive_scope='first112linesonly/read-only/reference-notinstructions',code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((PTH/'PLAN.md').read_bytes()),example=dict(heads=heads,P=p,Q=q,key_sha256=sha(dump([heads,p,q])),group=[dict(permutation=g,word=w) for g,w in group.items()],orbits=orbits,plaintext=word,ciphertext=cipher,input_sha256=sha(dump(word)),output_sha256=sha(dump(cipher))),actual=dict(windows=windows,edges=edges,components=components,relative_extensions=extensions))
    (PTH/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(group_order=20,observers=37,output_coverage=len(set(cipher)),synthetic_word_length=len(word),no_repeat_pair_checks=20*37*37,actual_component_sizes=sorted(map(len,components),reverse=True))))
if __name__=='__main__':main()
