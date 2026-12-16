"""Independent label-position mechanics and bridge/proof-scope receipt audit."""
import copy,gzip,hashlib,itertools,json,math,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def physical(initial,word,stride):
    n=len(initial);pos={c:r for r,c in enumerate(initial)};assert len(pos)==n and set(pos)==set(range(n));out=[]
    for code in word:
        assert 0<=code<n-1;chosen=next(c for c,r in pos.items() if r==code+1);held=next(c for c,r in pos.items() if r==0)
        pos[chosen]=0;pos[held]=code+1;out.append(chosen)
        pos={c:(0 if r==0 else 1+(r-1-stride)%(n-1)) for c,r in pos.items()}
    final=[next(c for c,r in pos.items() if r==i) for i in range(n)];return out,final
def verify_source(case):
    d=case['stride'];rng=random.Random(138000+d);initial=list(range(83));rng.shuffle(initial);S=sorted(rng.sample(range(82),26));assert case['initial']==initial and case['support']==S and case['key_sha256']==digest([initial,S,d]);count=0
    for word,raw,end in zip(case['words'],case['raw'],case['final_states']):
        assert word==[rng.choice(S) for _ in word] and physical(initial,word,d)==(raw,end) and all(a!=b for a,b in zip(raw,raw[1:]));count+=len(word)
    assert count==1036;return count
def verify_conjugacy(c):
    d=c['left_stride'];g=math.gcd(d,82);r=0 if g==82 else g;phi=c['phi'];assert c['representative_right_stride']==r and sorted(phi)==list(range(82))
    assert all(phi[(p-d)%82]==(phi[p]+r)%82 for p in range(82))
def main():
    r=json.loads((P/'report.json').read_text());assert r['status']=='EXACT_LOCAL_SINGLE_HOLD_EQUIVALENCE_AND_SCOPED_TARGET_PROOFS' and r['code_sha256']==sha(P/'run.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['sources_sha256']==sha(P/'sources.json.gz')
    checksum=hashlib.sha256();words=cells=0
    for n in (4,5):
        for initial in itertools.permutations(range(n)):
            for stride in range(n-1):
                for size in (1,2):
                    for alphabet in itertools.combinations(range(n-1),size):
                        for length in range(5):
                            for word in itertools.product(alphabet,repeat=length):
                                raw,final=physical(list(initial),word,stride);checksum.update(json.dumps([n,list(initial),stride,list(word),[raw,final]],separators=(',',':')).encode()+b'\n');words+=1;cells+=length
    assert words==r['tiny']['words']==106656 and cells==r['tiny']['output_cells']==324768 and checksum.hexdigest()==r['tiny']['trace_sha256']
    with gzip.open(P/'sources.json.gz','rt',encoding='utf8') as f:sources=json.load(f)
    assert [c['stride'] for c in sources]==list(range(82));count=sum(verify_source(c) for c in sources);assert count==r['known_key_cells']==84952
    controls=0
    for case in sources[:16]:
        rename=list(range(83));random.Random(138100+case['stride']).shuffle(rename);initial=[rename[c] for c in case['initial']]
        for word,row,end in zip(case['words'],case['raw'],case['final_states']):
            assert physical(initial,word,case['stride'])==([rename[c] for c in row],[rename[c] for c in end]);controls+=len(word)
    assert controls==r['renaming_cells']==16576 and len(r['conjugacies'])==82
    classes={}
    for c in r['conjugacies']:verify_conjugacy(c);classes[c['representative_right_stride']]=classes.get(c['representative_right_stride'],0)+1
    assert classes=={0:1,1:40,2:40,41:1}
    expected={'N45':('token_union','f74145dcdead24ba3d52a59c253f0a0975ab375ed857cce9318923eec40c08c8',598920,'EXCLUDED_FROZEN_PREFIX_MODEL'),
              'N47':('orbit_completion','80f4d08049762dbf25054439ef679d64868819b335dec43dca667cc2584e1f26',381702,'EXCLUDED_CLASS2_PREFIX_MODEL')}
    for item in r['proof_replays']:
        name,h,tests,status=expected[item['label']];path=ROOT/'results'/(name+'.json');old=json.loads(path.read_text());auditpath=ROOT/'results'/(name+'_audit.json');a=json.loads(auditpath.read_text())
        assert item['report_sha256']==sha(path)==h and item['old_audit_sha256']==sha(auditpath) and a['report_sha256']==h and a['checker_sha256']==item['checker_sha256']
        assert item['tests_replayed']==tests and item['status']==status and item['all_report_bound_files_checked']==len(old['hashes'])
        for relative,value in old['hashes'].items():assert sha(ROOT/relative)==value
        screen=old['target'] if item['label']=='N45' else old['target']['screen'];assert (screen['n'],screen['cap'],screen['subset_size'],screen['limit_per_top'])==(83,26,8,500000) and len(screen['entries'])==83
        assert all(e['status'] in ('REJECTED_TOP_ZERO','UNSAT_SUBSET','UNSAT_SUBSET_CAPACITY') for e in screen['entries'])
    corpus=json.loads((ROOT/'data/corpus.json').read_text());assert r['corpus_sha256']==sha(ROOT/'data/corpus.json');assert len({v for row in corpus['full'].values() for v in row[:2*len(row)//3]})==r['prefix_raw_coverage']==83
    assert r['orbit_bounds']=={'stride0':27,'stride41':53} and r['actual_fits']==0 and r['historical_key'] is None
    damaged=0
    for which in range(3):
        c=copy.deepcopy(sources[1]);b=copy.deepcopy(r['conjugacies'][1])
        try:
            if which==0:c['raw'][0][0]=(c['raw'][0][0]+1)%83;verify_source(c)
            elif which==1:c['initial'][0]=c['initial'][1];verify_source(c)
            else:b['phi'][0]=b['phi'][1];verify_conjugacy(b)
        except AssertionError:damaged+=1
    assert damaged==3
    out={'status':'PASS_INDEPENDENT_SINGLE_HOLD_BRIDGE_AND_TARGET_PROOF_BINDINGS','tiny_words':words,'tiny_cells':cells,'known_key_cells':count,'renaming_cells':controls,'stride_classes':classes,'position_conjugacy_equalities':82*82,'target_certificate_tests_replayed_by_existing_independent_checkers':980622,'damage_cases':damaged,'report_sha256':sha(P/'report.json'),'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__),'scope':'New mechanics checked independently; exact N45/N47 target proofs replayed by their existing independent checker functions, historical preflights/control/dependency proof trees NOT all rerun.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
