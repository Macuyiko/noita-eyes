import gzip,hashlib,itertools,json,math,random,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def hold(initial,codes,d):
    assert sorted(initial)==list(range(len(initial))) and all(0<=p<len(initial)-1 for p in codes)
    h=initial[0];A=initial[1:];raw=[]
    for p in codes:
        raw.append(A[p]);A[p],h=h,A[p];A=A[d:]+A[:d]
    return raw,[h]+A
def deck(initial,codes,d):
    D=initial.copy();raw=[];m=len(D)-1
    for p in codes:
        D[0],D[p+1]=D[p+1],D[0];raw.append(D[0]);D=[D[0]]+D[1+d:]+D[1:1+d]
    return raw,D
def decode(initial,raw,d):
    h=initial[0];A=initial[1:];plain=[]
    for c in raw:
        assert c in A;p=A.index(c);plain.append(p);A[p],h=h,A[p];A=A[d:]+A[:d]
    return plain,[h]+A
def tiny():
    checksum=hashlib.sha256();words=cells=0
    for n in (4,5):
        for initial in itertools.permutations(range(n)):
            for d in range(n-1):
                for k in (1,2):
                    for S in itertools.combinations(range(n-1),k):
                        for length in range(5):
                            for word in itertools.product(S,repeat=length):
                                initial=list(initial);word=list(word);a=hold(initial,word,d);b=deck(initial,word,d);assert a==b and decode(initial,a[0],d)==(word,a[1]);words+=1;cells+=length
                                checksum.update(json.dumps([n,initial,d,word,a],separators=(',',':')).encode()+b'\n')
    bad=0
    try:hold([0,1,1,3],[0],1)
    except AssertionError:bad+=1
    initial=[0,1,2,3,4];word=[0,1,0,1];good=hold(initial,word,1)
    assert good!=hold(initial,word,3);bad+=1
    # Emitting the hold after replacement differs immediately from pre-swap A[p].
    assert good[0][0]!=initial[0];bad+=1
    return {'words':words,'output_cells':cells,'trace_sha256':checksum.hexdigest(),'negative_fixtures':bad}
def conjugacies():
    out=[];m=82
    def cycles(step):
        unseen=set(range(m));cs=[]
        while unseen:
            start=min(unseen);cycle=[];v=start
            while v not in cycle:cycle.append(v);unseen.remove(v);v=(v+step)%m
            cs.append(cycle)
        return cs
    for d in range(m):
        g=math.gcd(d,m);representative=0 if g==m else g
        original=cycles(-d);canonical=cycles(representative);phi=[None]*m
        for one,two in zip(original,canonical):
            assert len(one)==len(two)
            for a,b in zip(one,two):phi[a]=b
        assert sorted(phi)==list(range(m)) and all(phi[(x-d)%m]==(phi[x]+representative)%m for x in range(m))
        out.append({'left_stride':d,'representative_right_stride':representative,'phi':phi})
    return out
def main():
    start=time.monotonic();small=tiny();print('tiny',small,flush=True)
    corpus=json.loads((ROOT/'data/corpus.json').read_text());names=corpus['names'];lengths=[len(corpus['full'][n]) for n in names];cases=[];control_cells=0
    for d in range(82):
        rng=random.Random(138000+d);initial=list(range(83));rng.shuffle(initial);S=sorted(rng.sample(range(82),26));words=[[rng.choice(S) for _ in range(n)] for n in lengths];raw=[];ends=[]
        for word in words:
            a=hold(initial,word,d);assert a==deck(initial,word,d) and decode(initial,a[0],d)==(word,a[1]);raw.append(a[0]);ends.append(a[1])
        cases.append({'stride':d,'initial':initial,'support':S,'words':words,'raw':raw,'final_states':ends,'key_sha256':digest([initial,S,d])})
        if d<16:
            rename=list(range(83));random.Random(138100+d).shuffle(rename);renamed=[rename[c] for c in initial]
            for word,row,end in zip(words,raw,ends):
                a=hold(renamed,word,d);assert a==deck(renamed,word,d) and a==([rename[c] for c in row],[rename[c] for c in end]);control_cells+=len(row)
    with gzip.open(P/'sources.json.gz','wt',encoding='utf8') as f:json.dump(cases,f,separators=(',',':'))
    from experiments.token_union import check as n45
    from experiments.orbit_completion import check as n47
    proof_results=[]
    for label,reportname,auditname,checker in [('N45','token_union.json','token_union_audit.json',n45),('N47','orbit_completion.json','orbit_completion_audit.json',n47)]:
        path=ROOT/'results'/reportname;old=json.loads(path.read_text());auditpath=ROOT/'results'/auditname;audit=json.loads(auditpath.read_text());assert audit['report_sha256']==sha(path) and audit['checker_sha256']==sha(Path(checker.__file__))
        for relative,value in old['hashes'].items():assert sha(ROOT/relative)==value,relative
        assert old['analysis_symbols_loaded']==1036 and old['training_cells']==688 and old['plaintext_equalities_used']==0
        screen=old['target'] if label=='N45' else old['target']['screen'];assert (screen['n'],screen['cap'],screen['subset_size'],screen['limit_per_top'])==(83,26,8,500000)
        stamp=time.monotonic();count=checker.audit_screen({name:row[:2*len(row)//3] for name,row in corpus['full'].items()},screen)
        proof_results.append({'label':label,'report_sha256':sha(path),'old_audit_sha256':sha(auditpath),'checker_sha256':sha(Path(checker.__file__)),'tests_replayed':count,'seconds':time.monotonic()-stamp,'status':screen['status'],'all_report_bound_files_checked':len(old['hashes'])})
        print(label,'target proof replay',count,flush=True)
    coverage=len({c for row in corpus['full'].values() for c in row[:2*len(row)//3]});assert coverage==83 and coverage>1+26 and coverage>1+2*26
    report={'status':'EXACT_LOCAL_SINGLE_HOLD_EQUIVALENCE_AND_SCOPED_TARGET_PROOFS','code_sha256':sha(__file__),'protocol_sha256':sha(P/'PROTOCOL.md'),'corpus_sha256':sha(ROOT/'data/corpus.json'),'sources_sha256':sha(P/'sources.json.gz'),'tiny':small,'known_key_cases':82,'known_key_cells':82*1036,'renaming_cells':control_cells,'conjugacies':conjugacies(),'proof_replays':proof_results,'prefix_raw_coverage':coverage,'orbit_bounds':{'stride0':27,'stride41':53},'seconds':time.monotonic()-start,'actual_fits':0,'historical_key':None}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'],flush=True)
if __name__=='__main__':main()
