import itertools,json,random
from core import ROOT,encrypt,digest

def construct(config):
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']]
    key=list(range(83));random.Random(config['root_seed']).shuffle(key)
    order=list(range(41));random.Random(config['assignment_seed']).shuffle(order);W=[0]*41
    for h,w in zip(order,config['rank_weights']):W[h]=w
    nonce=list(range(41,50));extents=[25,25,25,6,10,6,21,21,21]
    children=[{}];paths=[];members={}
    for i,(row,extent)in enumerate(zip(actual,extents)):
        node=0;path=[]
        for c in row[1:extent+1]:
            if c not in children[node]:children[node][c]=len(children);children.append({})
            node=children[node][c];e=node-1;members.setdefault(e,[]).append(i);path.append(e)
        paths.append(path)
    def pick(choices,u,biased):
        weights=[W[h]if biased else 1 for h in choices];threshold=u*sum(weights);total=0
        for h,w in zip(choices,weights):
            total+=w
            if threshold<total:return h
        raise AssertionError()
    sources=[]
    for biased in [False,True]:
        rng=random.Random(config['draw_seed']);boards=[None]*len(children);boards[0]=key[-8:]+key[:-8];heads={};records=[]
        for parent,kids in enumerate(children):
            used=set()
            for child in kids.values():
                e=child-1;forbidden={key[q]for i in members[e]for q in [nonce[i],(nonce[i]+33)%83]}
                choices=[h for h in range(41)if h not in used and boards[parent][h]not in forbidden];assert choices
                u=rng.random();h=pick(choices,u,biased);used.add(h);heads[e]=h
                board=boards[parent][:];j=(h+33)%83;board[h],board[j]=board[j],board[h];boards[child]=board[-8:]+board[:-8]
                records.append(dict(edge=e,head=h,u=u,choices_sha256=digest(choices)))
        words=[]
        for i,(row,path)in enumerate(zip(actual,paths)):
            word=[nonce[i]]+[heads[e]for e in path]
            word += [pick(list(range(41)),rng.random(),biased)for _ in range(len(row)-len(word))];words.append(word)
        rows=encrypt(words,key,config['parameter'])
        def common(a,b):return next((t for t,(x,y)in enumerate(zip(a[1:],b[1:]))if x!=y),min(len(a),len(b))-1)
        lcps=lambda x:[common(x[i],x[j])for i,j in itertools.combinations(range(9),2)]
        assert lcps(rows)==lcps(actual)
        sources.append(dict(biased=biased,key=key,private_weights=W,words=words,rows=rows,records=records,extents=extents,
                            body_label_coverage=len({c for row in rows for c in row[1:]}),body_head_coverage=len({h for w in words for h in w[1:]}),
                            key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(rows)))
    return sources
