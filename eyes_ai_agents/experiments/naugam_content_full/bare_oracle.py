def literal_decode(rows,key,param):
    p,d,s,k=param; words=[]
    for row in rows:
        deck=list(key); word=[]
        for position,c in enumerate(row):
            h=deck.index(c)
            if h>=(p if position==0 else k):return None
            word.append(h); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s] if s else deck
        words.append(word)
    return words

def encrypt(words,key,param):
    p,d,s,k=param; rows=[]
    for word in words:
        deck=list(key); row=[]
        for position,h in enumerate(word):
            assert 0<=h<(p if position==0 else k); row.append(deck[h]); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s] if s else deck
        rows.append(row)
    return rows

def bits_value(bits,truth):return sum(int(bool(truth[v]))<<i for i,v in enumerate(bits))

def physical_model(schema,truth):
    p,d,s,k=schema['parameter']; key=[bits_value(bits,truth) for bits in schema['root']]
    assert sorted(key)==list(range(p)); boards=[None]*len(schema['states']); boards[0]=key[:]; chosen=[]
    for e,(parent,c,child) in enumerate(schema['edges']):
        selectors=schema['heads'][e]; hs=[i for i,v in enumerate(selectors) if truth[v]]; assert len(hs)==1 and len(selectors)==(p if parent==0 else k)
        h=hs[0]; assert 0<=h<(p if parent==0 else k); chosen.append(h); before=boards[parent]; assert before[h]==c
        deck=before[:]; j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
        boards[child]=deck[-s:]+deck[:-s] if s else deck
    for node,encoded in enumerate(schema['states']):assert [bits_value(bits,truth) for bits in encoded]==boards[node],node
    words=[[chosen[e] for e in path] for path in schema['paths']]
    assert encrypt(words,key,schema['parameter'])==schema['rows']
    assert literal_decode(schema['rows'],key,schema['parameter'])==words
    return dict(key=key,inputs=words,states_checked=len(boards))

def scan_cnf(path,truth):
    count=0; variables=None; declared=None
    with path.open(encoding='ascii') as stream:
        for line in stream:
            if line.startswith('c') or not line.strip():continue
            if line.startswith('p'):
                _,_,n,m=line.split(); variables=int(n); declared=int(m); continue
            literals=list(map(int,line.split())); assert literals.pop()==0
            assert any(bool(truth[abs(v)])==(v>0) for v in literals),(count,literals)
            count+=1
    assert count==declared and len(truth)>variables
    return dict(variables=variables,clauses_checked=count)

def parse_model(path,variables):
    import re
    found={}
    for line in path.read_text(errors='strict').splitlines():
        line=re.sub(r'\x1b\[[0-9;]*m','',line)
        if line.startswith('v '):
            for token in line.split()[1:]:
                literal=int(token)
                if not literal:continue
                v=abs(literal); assert v not in found or found[v]==(literal>0); found[v]=literal>0
    assert all(v in found for v in range(1,variables+1)),(len(found),variables)
    result=bytearray(variables+1)
    for v,b in found.items():
        if v<=variables:result[v]=b
    return result
