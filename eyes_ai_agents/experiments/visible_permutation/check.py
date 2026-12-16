import collections,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
H=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]

def points(rows):return [(n,t) for n,row in rows.items() for t in range(len(row))]

def pairs(rows,which,entry):
    index={v:i for i,v in enumerate(points(rows))};edges=[]
    for hi in which:
        a,s,b,t,length=H[hi-1]
        for k in range(entry,length):edges.append((index[a,s+k],index[b,t+k],f'H{hi}'))
    return edges

def groups(rows,edges):
    pos=points(rows);adj={i:set() for i,(_,t) in enumerate(pos) if t};seen={}
    for a,b,_ in edges:adj[a].add(b);adj[b].add(a)
    for at,(n,t) in enumerate(pos):
        if not t:continue
        word=tuple(rows[n][t-1:t+1])
        if word in seen:adj[at].add(seen[word]);adj[seen[word]].add(at)
        else:seen[word]=at
    comp={}
    for at in adj:
        if at in comp:continue
        found={at};queue=collections.deque([at])
        while queue:
            for j in adj[queue.popleft()]:
                if j not in found:found.add(j);queue.append(j)
        for j in found:comp[j]=min(found)
    return comp,len(seen)

def validate(rows,edges,answer):
    pos=points(rows);comp,distinct=groups(rows,edges);forward={};backward={};bad=set()
    for i,root in comp.items():
        n,t=pos[i];source,target=rows[n][t-1:t+1]
        if (root,source) in forward and forward[root,source]!=target:bad.add('FUNCTION')
        if (root,target) in backward and backward[root,target]!=source:bad.add('INVERSE')
        forward[root,source]=target;backward[root,target]=source
    assert (answer['status']=='REJECT')==bool(bad)
    if bad:
        assert answer['kind'] in bad;a,b=answer['conflict'];na,ta=pos[a];nb,tb=pos[b];sa,oa=rows[na][ta-1:ta+1];sb,ob=rows[nb][tb-1:tb+1]
        assert (sa==sb and oa!=ob) if answer['kind']=='FUNCTION' else (oa==ob and sa!=sb)
        allowed=set(edges)|{(b,a,k) for a,b,k in edges};current=a
        for x,y,k in answer['path']:
            assert x==current;current=y
            if k=='EDGE':
                nx,tx=pos[x];ny,ty=pos[y];assert rows[nx][tx-1:tx+1]==rows[ny][ty-1:ty+1]
            else:assert (x,y,k) in allowed
        assert current==b;return
    assert answer['input_classes']==len(set(comp.values())) and answer['distinct_edges']==distinct and answer['class_representatives']==[comp.get(i,-1) for i in range(len(pos))]

def fixture(item,shape,names,index):
    seed=366001+index;assert item['seed']==seed;key=item['key'];assert sha(canonical(key))==item['key_sha256'];rng=random.Random(seed)
    assert key['L']==rng.sample(range(83),83) and key['R']==rng.sample(range(83),83);L=key['L'];Rr=key['R'];raw={n:item['raw'][n] for n in names};pos=points(shape)
    # Pure hypothesis components, not repeated directed-edge identities.
    adj=collections.defaultdict(set)
    for a,b,_ in pairs(shape,[1,2,3],0):adj[a].add(b);adj[b].add(a)
    minimum={}
    for at in range(len(pos)):
        if at in minimum:continue
        found={at};todo=[at]
        while todo:
            for j in adj[todo.pop()]:
                if j not in found:found.add(j);todo.append(j)
        for j in found:minimum[j]=min(found)
    expected=[minimum[i]%37 if t else -1 for i,(_,t) in enumerate(pos)];assert item['input_codes']==expected
    at=0;cells=0
    for name in names:
        row=raw[name];assert len(row)==len(shape[name]) and row[0]==rng.randrange(83)
        for t in range(1,len(row)):
            char=(L[row[t]]-Rr[row[t-1]])%83;assert char==expected[at+t] and 0<=char<37
        at+=len(row);cells+=len(row)
    actions=[[L.index((Rr[x]+a)%83) for x in range(83)] for a in range(37)]
    assert all(sorted(p)==list(range(83)) for p in actions) and all(len({p[x] for p in actions})==37 for x in range(83))
    for entry in (0,1):
        comp,_=groups(raw,pairs(raw,[1,2,3],entry));values={}
        for i,g in comp.items():
            if g in values:assert values[g]==expected[i]
            values[g]=expected[i]
    return cells

def prior_witness_audit(corpus):
    path=R/'experiments/finite_memory/countermodel.json';old=json.loads(path.read_bytes());receipt=json.loads((path.parent/'check_completion.json').read_bytes());assert receipt['countermodel_sha256']==sha(path.read_bytes())
    table=old['table'];unique=[len({row[a] for row in table}) for a in range(19)];observed=collections.defaultdict(list)
    for name in corpus['names']:
        raw=corpus['full'][name]
        for t,char in enumerate(old['plaintext_codes'][name],1):observed[char,raw[t]].append([name,t,raw[t-1]])
    collisions=[]
    for (char,output),cells in observed.items():
        for first,second in itertools.combinations(cells,2):
            if first[2]!=second[2]:collisions.append(dict(input_code=char,output=output,first=first,second=second));break
    return dict(source_sha256=sha(path.read_bytes()),unique_outputs_per_completed_input_map=unique,nonpermutation_maps=sum(n!=83 for n in unique),observed_inverse_collision_classes=len(collisions),first_observed_inverse_collision=collisions[0] if collisions else None)

def main():
    result=json.loads((P/'result.json').read_bytes());path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036 and sha(path.read_bytes())==result['corpus_sha256']
    for name,digest in result['hashes'].items():assert sha((P/name).read_bytes())==digest
    assert result['names']==corpus['names'] and result['hypotheses']==[list(h) for h in H]
    tiny=[]
    for n in (2,3):
        for a,b,c,d in itertools.product(range(n),repeat=4):tiny.append([n,a,b,c,d,any(p[a]==b and p[c]==d for p in itertools.permutations(range(n)))])
    assert result['tiny']==tiny and len(tiny)==97 and len(result['fixtures'])==8;physical=sum(fixture(x,shape,corpus['names'],i) for i,x in enumerate(result['fixtures']))
    assert len(result['actual'])==8 and {(x['entry'],tuple(x['hypotheses'])) for x in result['actual']}=={(e,h) for e in (0,1) for h in [(1,),(2,),(3,),(1,2,3)]}
    for x in result['actual']:validate(shape,pairs(shape,x['hypotheses'],x['entry']),x['answer'])
    assert len(result['controls'])==16
    for i,control in enumerate(result['controls']):
        assert control['seed']==366501+i and control['permutation']==random.Random(366501+i).sample(range(83),83);pi=control['permutation'];rows={n:[pi[c] for c in row] for n,row in shape.items()}
        for x in result['actual']:validate(rows,pairs(rows,x['hypotheses'],x['entry']),x['answer'])
    audit=prior_witness_audit(corpus)
    summary=[dict(entry=x['entry'],hypotheses=x['hypotheses'],status=x['answer']['status'],kind=x['answer'].get('kind'),input_classes=x['answer'].get('input_classes')) for x in result['actual']]
    receipt=dict(status='PASS',tiny_cases=97,physical_fixture_cells=physical,actual_cases=8,invariant_control_cases=128,summary=summary,prior_witness=audit,result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
