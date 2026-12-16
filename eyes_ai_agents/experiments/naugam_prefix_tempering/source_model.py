import itertools,json,random
from core import HERE,ROOT,encrypt,digest
PARAM=[83,33,8,41];HORIZONS=[4,8,16,24,40,64,96,144]
def construct(raw):
    actual=[raw['full'][n]for n in raw['names']];rng=random.Random(912000);key=list(range(83));rng.shuffle(key);nonce=list(range(41,50))
    extents=[25,25,25,6,10,6,21,21,21];children=[{}];edges=[];paths=[];members={}
    for i,(row,extent)in enumerate(zip(actual,extents)):
        node=0;path=[]
        for c in row[1:extent+1]:
            if c not in children[node]:child=len(children);children[node][c]=child;children.append({});edges.append((node,c,child))
            node=children[node][c];e=node-1;members.setdefault(e,[]).append(i);path.append(e)
        paths.append(path)
    boards=[None]*len(children);boards[0]=key[-8:]+key[:-8];heads={};records=[]
    for parent,kids in enumerate(children):
        used=set()
        for child in kids.values():
            e=child-1;forbidden={key[q]for i in members[e]for q in [nonce[i],(nonce[i]+33)%83]}
            choices=[h for h in range(41)if h not in used and boards[parent][h]not in forbidden];assert choices
            h=rng.choice(choices);used.add(h);heads[e]=h;board=boards[parent][:];j=(h+33)%83;board[h],board[j]=board[j],board[h];boards[child]=board[-8:]+board[:-8]
            records.append(dict(edge=e,parent=parent,child=child,members=members[e],head=h,choices_sha256=digest(choices)))
    words=[]
    for i,(row,path)in enumerate(zip(actual,paths)):
        word=[nonce[i]]+[heads[e]for e in path];word+=[rng.randrange(41)for _ in range(len(row)-len(word))];words.append(word)
    rows=encrypt(words,key,PARAM)
    def common(a,b):return next((t for t,(x,y)in enumerate(zip(a[1:],b[1:]))if x!=y),min(len(a),len(b))-1)
    assert [common(rows[i],rows[j])for i,j in itertools.combinations(range(9),2)]==[common(actual[i],actual[j])for i,j in itertools.combinations(range(9),2)]
    assert len({c for row in rows for c in row[1:]})==83 and len({h for word in words for h in word[1:]})==41
    return dict(seed=912000,parameter=PARAM,key=key,words=words,rows=rows,nonce_heads=nonce,extents=extents,edges=edges,paths=paths,records=records,
                key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(rows))
