def encrypt(words,key,param):
    p,d,s,k=param;rows=[]
    for word in words:
        deck=list(key);row=[]
        for h in word:
            assert 0<=h<k;row.append(deck[h]);j=(h+d)%p;deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]if s else deck
        rows.append(row)
    return rows

def decode(rows,key,p,k,s):
    words=[];d=(k-s)%p
    for row in rows:
        deck=list(key);word=[]
        for card in row:
            h=deck.index(card)
            if h>=k:return None
            word.append(h);j=(h+d)%p;deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]if s else deck
        words.append(word)
    return words

def number(bits,truth):
    return sum((int(bool(truth[v]))if v>0 else int(not truth[-v]))<<j for j,v in enumerate(bits))

def physical_model(schema,truth):
    p,k=schema['parameter'];s=number(schema['shift'],truth);assert 0<=s<p;d=(k-s)%p
    positions=[number(bits,truth)for bits in schema['root']];assert sorted(positions)==list(range(p))
    key=[None]*p
    for card,pos in enumerate(positions):key[pos]=card
    boards=[None]*len(schema['states']);boards[0]=key[:];heads=[]
    for parent,card,child in schema['edges']:
        deck=boards[parent][:];h=deck.index(card);assert 0<=h<k;heads.append(h)
        j=(h+d)%p;deck[h],deck[j]=deck[j],deck[h];boards[child]=deck[-s:]+deck[:-s]if s else deck
    encoded=0
    for node,state in enumerate(schema['states']):
        for card,bits in state:assert number(bits,truth)==boards[node].index(card),(node,card);encoded+=1
    inputs=[[heads[e]for e in path]for path in schema['paths']]
    assert encrypt(inputs,key,(p,d,s,k))==schema['rows']
    assert decode(schema['rows'],key,p,k,s)==inputs
    return dict(key=key,shift=s,distance=d,inputs=inputs,states_checked=len(boards),encoded_positions_checked=encoded)

def scan_cnf(path,truth):
    count=0
    with path.open()as stream:
        for line in stream:
            if line.startswith('p'):
                _,_,n,m=line.split();n=int(n);m=int(m);continue
            if line.startswith('c')or not line.strip():continue
            literals=list(map(int,line.split()));assert literals.pop()==0
            assert any(bool(truth[abs(v)])==(v>0)for v in literals),(count,literals)
            count+=1
    assert count==m and len(truth)==n+1
    return dict(variables=n,clauses_checked=count)

def parse_model(path,variables):
    import re
    found={}
    for line in path.read_text().splitlines():
        line=re.sub(r'\x1b\[[0-9;]*m','',line)
        if line.startswith('v '):
            for item in line.split()[1:]:
                lit=int(item)
                if not lit:continue
                v=abs(lit);assert v not in found or found[v]==(lit>0);found[v]=lit>0
    assert all(v in found for v in range(1,variables+1))
    truth=bytearray(variables+1)
    for v in range(1,variables+1):truth[v]=found[v]
    return truth
