import hashlib,itertools,json,random,subprocess,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def dump(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')
def move(state,p,L):
    a=state.copy();a[p],a[L+p]=a[L+p],a[p];return a[1:L]+a[:1]+a[L:]
def encode(initial,word,K):
    n=len(initial);L=n-K;assert sorted(initial)==list(range(n));state=initial.copy();raw=[]
    for p in word:assert 0<=p<K;raw.append(state[p]);state=move(state,p,L)
    return raw,state
def inverse(q,raw,K):
    n=len(q);L=n-K;assert sorted(q)==list(range(n));state=list(range(n));plain=[]
    for c in raw:
        p=state.index(q[c]);assert p<K;plain.append(p);state=move(state,p,L)
    return plain,state
class Limit(Exception):pass
def search(data,n,K,node_cap=100000,cell_cap=2000000,wall_cap=120):
    L=n-K;start=time.monotonic();counts={'nodes':0,'cells':0,'rejected':0};best={'consumed':0,'q':[None]*n,'offsets':[0]*len(data),'token_state_sha256':digest([list(range(n)) for _ in data])};answer=None
    def wall():
        if time.monotonic()-start>=wall_cap:raise Limit('WALL_CAP')
    def visit(q,states,offsets):
        nonlocal answer,best
        wall()
        if counts['nodes']>=node_cap:raise Limit('NODE_CAP')
        counts['nodes']+=1
        while True:
            changed=False
            for j,row in enumerate(data):
                while offsets[j]<len(row) and q[row[offsets[j]]] is not None:
                    c=row[offsets[j]];p=states[j].index(q[c])
                    if p>=K:counts['rejected']+=1;return False
                    wall()
                    if counts['cells']>=cell_cap:raise Limit('CELL_CAP')
                    counts['cells']+=1;states[j]=move(states[j],p,L);offsets[j]+=1;changed=True
                    total=sum(offsets)
                    if total>best['consumed']:best={'consumed':total,'q':q.copy(),'offsets':offsets.copy(),'token_state_sha256':digest(states)}
            if not changed:break
        if all(offsets[j]==len(row) for j,row in enumerate(data)):
            missing=[c for c in range(n) if q[c] is None];unused=sorted(set(range(n))-{v for v in q if v is not None});answer=q.copy()
            for c,v in zip(missing,unused):answer[c]=v
            return True
        used={v for v in q if v is not None};domains={};multiplicity={}
        for j,row in enumerate(data):
            if offsets[j]<len(row):
                c=row[offsets[j]];assert q[c] is None;allowed=set(states[j][:K])-used
                domains[c]=domains.get(c,allowed)&allowed;multiplicity[c]=multiplicity.get(c,0)+1
        if any(not d for d in domains.values()):counts['rejected']+=1;return False
        c=min(domains,key=lambda c:(len(domains[c]),-multiplicity[c],c))
        for value in sorted(domains[c]):
            child=q.copy();child[c]=value
            if visit(child,[s.copy() for s in states],offsets.copy()):return True
        return False
    reason=None
    try:visit([None]*n,[list(range(n)) for _ in data],[0]*len(data))
    except Limit as e:reason=str(e)
    return {'status':'SAT' if answer is not None else ('UNKNOWN' if reason else 'INFEASIBLE'),'reason':reason,'q':answer,'counts':counts,'best_prefix':best,'seconds':time.monotonic()-start,'limits':{'nodes':node_cap,'cells':cell_cap,'wall_seconds':wall_cap}}
def source(seed,lengths,n=83,K=26):
    rng=random.Random(seed);initial=list(range(n));rng.shuffle(initial);words=[[rng.randrange(K) for _ in range(length)] for length in lengths];outputs=[encode(initial,word,K)[0] for word in words]
    return {'seed':seed,'n':n,'K':K,'initial':initial,'q':[initial.index(c) for c in range(n)],'words':words,'panels':outputs}
def preflight():
    records=[];rng=random.Random(139900)
    for i in range(32):
        data=source(139900+i,[6,6],5,2)['panels'] if i<16 else [[rng.randrange(5) for _ in range(6)] for _ in range(2)]
        oracle=[]
        for q in itertools.permutations(range(5)):
            try:
                for row in data:inverse(q,row,2)
            except AssertionError:continue
            oracle.append(list(q))
        got=search(data,5,2);assert got['status']==('SAT' if oracle else 'INFEASIBLE') and (not oracle or got['q'] in oracle)
        records.append({'data':data,'oracle_count':len(oracle),'result':got})
    for limits in ((0,2000000,120),(100000,0,120),(100000,2000000,0)):
        assert search([[0,1],[1,0]],5,2,*limits)['status']=='UNKNOWN'
    bad=0
    try:encode([0,1,1,3,4],[0],2)
    except AssertionError:bad+=1
    try:inverse([0,1,2,3,4],[3],2)
    except AssertionError:bad+=1
    initial=[0,1,2,3,4];raw,end=encode(initial,[0,1,0,1],2);assert end!=initial and raw!=[initial[p] for p in [0,1,0,1]];bad+=1
    return {'cases':records,'zero_node_cell_wall':'UNKNOWN','negative_fixtures':bad}
def prepare():
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';corpus=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(corpus['full'][n]) for n in corpus['names']]
    for i in range(4):
        d=source(139001+i,lengths);dump(P/f'plant{i}.json',d);rename=list(range(83));random.Random(139100+i).shuffle(rename);initial=[rename[c] for c in d['initial']]
        dump(P/f'conjugate{i}.json',{'seed':139100+i,'n':83,'K':26,'initial':initial,'q':[initial.index(c) for c in range(83)],'words':d['words'],'panels':[[rename[c] for c in row] for row in d['panels']]})
    dump(P/'preflight.json',preflight());dump(P/'bindings.json',{'producer_sha256':sha(__file__),'protocol_sha256':sha(P/'PROTOCOL.md'),'preflight_sha256':sha(P/'preflight.json'),'corpus_sha256':sha(ROOT/'data/corpus.json')});print('PREFLIGHT_PASS',flush=True)
def worker(label):
    path=P/(label+'.json');dataset=json.loads(path.read_text());data=dataset['panels'];del dataset
    r=search([row[:2*len(row)//3] for row in data],83,26);r.update(input_sha256=sha(path),producer_sha256=sha(__file__),runtime_sha256=sha(sys.executable));print(json.dumps(r),flush=True)
def run():
    bindings=json.loads((P/'bindings.json').read_text());assert bindings['producer_sha256']==sha(__file__);results=[]
    for label in [f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)]:
        start=time.monotonic();p=subprocess.Popen([sys.executable,'-X','utf8','-B',__file__,'worker',label],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:out,err=p.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True);p.communicate(timeout=20);raise RuntimeError('Parent timeout '+label)
        assert p.returncode==0,(out,err);r=json.loads(out);r.update(label=label,parent_seconds=time.monotonic()-start,exit_code=p.returncode,stderr=err)
        # Freeze first q above, then compare truth and suffix codes only.
        d=json.loads((P/(label+'.json')).read_text());q=r['q'];suffix_good=0;valid=True
        if q is not None:
            for row,word in zip(d['panels'],d['words']):
                try:codes,_=inverse(q,row,26)
                except AssertionError:valid=False;continue
                suffix_good+=sum(a==b for a,b in zip(codes[2*len(row)//3:],word[2*len(row)//3:]))
        r.update(prefix_label_coverage=len({c for row in d['panels'] for c in row[:2*len(row)//3]}),suffix_correct=suffix_good if q is not None else None,full_valid=valid if q is not None else None,recovery_pass=q==d['q'] and valid and suffix_good==348)
        results.append(r);dump(P/(label+'_result.json'),r);dump(P/'report.json',{'bindings':bindings,'results':results});print(label,r['status'],r['reason'],r['counts'],'max_prefix',r['best_prefix']['consumed'],'recovery',r['recovery_pass'],flush=True)
        if not r['recovery_pass']:break
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    elif sys.argv[1]=='worker':worker(sys.argv[2])
    else:run()
