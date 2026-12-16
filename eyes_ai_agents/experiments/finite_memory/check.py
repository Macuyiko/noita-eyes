"""Independent equality-graph components, table/certificate and physical audit."""
import collections,hashlib,itertools,json,math,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
H=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]

def positions(rows):return [(n,t) for n,row in rows.items() for t in range(len(row))]

def identity_edges(rows,which,entry):
    lookup={cell:i for i,cell in enumerate(positions(rows))};answer=[]
    for number in which:
        a,s,b,t,length=H[number-1]
        for k in range(entry,length):answer.append((lookup[a,s+k],lookup[b,t+k],f'H{number}'))
    return answer

def components(rows,m,edges):
    pos=positions(rows);adj={i:set() for i,(_,t) in enumerate(pos) if t>=m};grams={}
    for a,b,_ in edges:assert a in adj and b in adj;adj[a].add(b);adj[b].add(a)
    for i,(name,t) in enumerate(pos):
        if t<m:continue
        word=tuple(rows[name][t-m:t+1])
        if word in grams:adj[grams[word]].add(i);adj[i].add(grams[word])
        else:grams[word]=i
    group={};count=0
    for i in adj:
        if i in group:continue
        stack=[i];group[i]=count
        while stack:
            for j in adj[stack.pop()]:
                if j not in group:group[j]=count;stack.append(j)
        count+=1
    images={};bad=False
    for at,root in group.items():
        name,t=pos[at];key=(tuple(rows[name][t-m:t]),root);value=rows[name][t]
        if key in images and images[key]!=value:bad=True
        images[key]=value
    return group,count,bad

def validate(rows,m,edges,answer):
    assert answer['memory']==m;pos=positions(rows);group,count,bad=components(rows,m,edges)
    assert (answer['status']=='REJECT')==bad
    if bad:
        a,b=answer['conflict'];na,ta=pos[a];nb,tb=pos[b]
        assert ta>=m and tb>=m and rows[na][ta-m:ta]==rows[nb][tb-m:tb] and rows[na][ta]!=rows[nb][tb]
        allowed={(a,b,kind) for a,b,kind in edges}|{(b,a,kind) for a,b,kind in edges};current=a
        for x,y,kind in answer['path']:
            assert x==current;current=y
            if kind=='GRAM':
                nx,tx=pos[x];ny,ty=pos[y];assert tx>=m and ty>=m and rows[nx][tx-m:tx+1]==rows[ny][ty-m:ty+1]
            else:assert (x,y,kind) in allowed
        assert current==b;return dict(path_edges=len(answer['path']))
    mapping=answer['mapping'];K=answer['alphabet_upper_bound'];assert len(mapping)==len(pos) and answer['classes']==count
    assert set(c for c in mapping if c>=0)==set(range(K));rootcolors={};forward={};backward={}
    for at,(name,t) in enumerate(pos):
        char=mapping[at]
        if t<m:assert char==-1;continue
        assert 0<=char<K
        root=group[at]
        if root in rootcolors:assert rootcolors[root]==char
        rootcolors[root]=char;context=tuple(rows[name][t-m:t]);raw=rows[name][t]
        if (context,char) in forward:assert forward[context,char]==raw
        if (context,raw) in backward:assert backward[context,raw]==char
        forward[context,char]=raw;backward[context,raw]=char
    return dict(alphabet_upper_bound=K,table_entries=len(forward),contexts=len({k[0] for k in forward}),warmup_cells=sum(min(m,len(row)) for row in rows.values()),
        naive_full_table_bits=len({k[0] for k in forward})*K*math.log2(83),observed_entry_output_bits=len(forward)*math.log2(83))

def tiny(result):
    index=0;passed=0
    for length in range(1,4):
        for a in itertools.product(range(2),repeat=length):
            for b in itertools.product(range(2),repeat=length):
                for m in (0,1):
                    record=result[index];index+=1;assert record['length']==length and record['left']==list(a) and record['right']==list(b) and record['m']==m
                    rows={'a':a,'b':b};edges=[(i,i+length,'PAIR') for i in range(m,length)];_,_,bad=components(rows,m,edges)
                    all_contexts=list(itertools.product(range(2),repeat=m));satisfiable=False
                    for permutations in itertools.product(list(itertools.permutations(range(2))),repeat=len(all_contexts)):
                        table=dict(zip(all_contexts,permutations));left=[];right=[]
                        for t in range(m,length):left.append(table[tuple(a[t-m:t])].index(a[t]));right.append(table[tuple(b[t-m:t])].index(b[t]))
                        if left==right:satisfiable=True
                    assert record['sat']==satisfiable and satisfiable!=bad;passed+=1
    assert index==len(result)==168;return passed

def fixture(item,shape,names):
    m=item['memory'];seed=item['seed'];assert seed in [365001+100*m+i for i in (0,1)]
    assert m in (1,2,4,8);key=item['key'];assert sha(canonical(key))==item['key_sha256'];tables={tuple(c):row for c,row in key};assert len(tables)==len(key)
    for c,row in tables.items():assert len(c)==m and len(row)==len(set(row))==37 and all(0<=v<83 and v!=c[-1] for v in row)
    # Hypothesis-only graph has no warm-up equivalences; minimum flat index reproduces source colors.
    pos=positions(shape);adj=collections.defaultdict(set)
    for a,b,_ in identity_edges(shape,[1,2,3],0):adj[a].add(b);adj[b].add(a)
    minimum={}
    for i in range(len(pos)):
        if i in minimum:continue
        reached={i};stack=[i]
        while stack:
            for j in adj[stack.pop()]:
                if j not in reached:reached.add(j);stack.append(j)
        for j in reached:minimum[j]=min(reached)
    lookup={cell:i for i,cell in enumerate(pos)};rng=random.Random(seed);generated={};cells=0
    for name in names:
        plain=item['plaintext'][name];raw=item['raw'][name];assert len(raw)==len(plain)==len(shape[name])
        expected=[None if t<m else minimum[lookup[name,t]]%37 for t in range(len(raw))];assert expected==plain
        rebuilt=[]
        for _ in range(m):rebuilt.append(rng.choice([c for c in range(83) if not rebuilt or c!=rebuilt[-1]]))
        for t,char in enumerate(plain[m:],m):
            c=tuple(rebuilt[t-m:t])
            if c not in generated:generated[c]=rng.sample([v for v in range(83) if v!=rebuilt[-1]],37)
            rebuilt.append(generated[c][char]);assert tables[c][char]==raw[t] and tables[c].index(raw[t])==char
        assert rebuilt==raw and all(a!=b for a,b in zip(raw,raw[1:]));cells+=len(raw)
    assert [[list(c),row] for c,row in generated.items()]==key
    for entry in (0,1):
        edges=identity_edges(item['raw'],[1,2,3],entry);assert not components(item['raw'],m,edges)[2]
    return cells

def main():
    result=json.loads((P/'result.json').read_bytes());path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());names=corpus['names'];shape={n:corpus['full'][n] for n in names}
    assert sha(path.read_bytes())==result['corpus_sha256'] and sum(map(len,shape.values()))==1036 and names==result['names'] and [list(x) for x in H]==result['hypotheses']
    for path,digest in result['hashes'].items():assert sha((R/path).read_bytes())==digest
    cases=tiny(result['tiny']);assert len(result['fixtures'])==8 and {(x['memory'],x['seed']) for x in result['fixtures']}=={(m,365001+100*m+i) for m in (1,2,4,8) for i in (0,1)}
    physical=sum(fixture(item,shape,names) for item in result['fixtures'])
    boundary=result['hidden_boundary']
    for side in ('left','right'):
        bit=0;out=[]
        for a in boundary[side+'_input']:out.append(a^bit);bit=(1-bit) if a>=2 else bit
        assert out==boundary[side+'_raw'] and all(a!=b for a,b in zip(out,out[1:]))
    assert boundary['left_input'][-1]==boundary['right_input'][-1]==2 and boundary['left_raw'][-2]==boundary['right_raw'][-2]==0 and boundary['left_raw'][-1]!=boundary['right_raw'][-1]
    assert len(result['actual'])==8;checked=0;summary=[]
    for record in result['actual']:
        entry=record['entry'];which=record['hypotheses'];assert entry in (0,1) and which in ([1],[2],[3],[1,2,3]);assert len(record['decisions'])==33
        edges=identity_edges(shape,which,entry);facts=[]
        for m,answer in enumerate(record['decisions']):facts.append(validate(shape,m,edges,answer));checked+=1
        summary.append(dict(entry=entry,hypotheses=which,rejected=[m for m,x in enumerate(record['decisions']) if x['status']=='REJECT'],first_pass=next(m for m,x in enumerate(record['decisions']) if x['status']!='REJECT'),m1=facts[1],m2=facts[2]))
    assert {(x['entry'],tuple(x['hypotheses'])) for x in result['actual']}=={(e,h) for e in (0,1) for h in [(1,),(2,),(3,),(1,2,3)]}
    for i,control in enumerate(result['controls']):
        pi=control['permutation'];assert control['seed']==365501+i and pi==random.Random(365501+i).sample(range(83),83)
        raw={n:[pi[c] for c in row] for n,row in shape.items()}
        for record in result['actual']:
            edges=identity_edges(raw,record['hypotheses'],record['entry'])
            for m,answer in enumerate(record['decisions']):validate(raw,m,edges,answer);checked+=1
    assert len(result['controls'])==16 and checked==4488
    receipt=dict(status='PASS',tiny_oracles=cases,physical_fixture_cells=physical,actual_decisions=264,control_decisions=4224,summary=summary,result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
