import gc,hashlib,itertools as it,json,re,time
from pathlib import Path
import fixed_core
from oracle import physical_model,scan_cnf,parse_model,encrypt
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def stationary(rows,key,param):
    p,d,s,k=param;words=[]
    for row in rows:
        slots=list(key);loc=[slots.index(c)for c in range(p)];clock=0;word=[]
        for c in row:
            x=loc[c];h=(x+clock)%p
            if h>=k:return None
            word.append(h);j=(x+d)%p;other=slots[j]
            slots[x],slots[j]=slots[j],slots[x];loc[c],loc[other]=j,x;clock=(clock+s)%p
        words.append(word)
    return words


def exact_cnf(tag):
    schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());p,d,s,k=schema['parameter']
    c,old=fixed_core.build(schema['rows'],schema['parameter'])
    assert schema['base_variables']==old['variables']and schema['base_clauses']==old['clauses']
    assert schema['operations'][:len(old['operations'])]==old['operations']
    for field in['root','heads','edges','paths','states']:
        assert schema[field]==json.loads(json.dumps(old[field])),field
    extraops=iter(schema['operations'][schema['base_operations']:]);matrix=schema['root_matrix'];count=0
    with(HERE/(tag+'.cnf')).open('rb')as stream:
        header=next(stream).split();assert list(map(int,header[2:]))==[schema['variables'],schema['clauses']]
        def clause(lits):
            nonlocal count
            assert stream.readline()==(' '.join(map(str,lits))+' 0\n').encode(),(tag,count);count+=1
        for row in c.clauses:clause(row)
        del c;gc.collect()
        def one(seq):
            clause(seq);prev=None
            for i in range(len(seq)-1):
                op=next(extraops);kind,q,*args=op
                assert (kind,args)==('copy',[seq[i]])if prev is None else(kind,args)==('or',[prev,seq[i]])
                clause([-seq[i],q])
                if prev is not None:clause([-prev,q]);clause([-seq[i],-prev])
                prev=q
            clause([-seq[-1],-prev])
        for card,row in enumerate(matrix):
            for q,v in enumerate(row):
                bits=schema['root'][q];clause([v,*[-x if card>>bit&1 else x for bit,x in enumerate(bits)]])
                for bit,x in enumerate(bits):clause([-v,x if card>>bit&1 else -x])
            one(row)
        for q in range(p):one([matrix[card][q]for card in range(p)])
        assert next(extraops,None)is None
        for e,(parent,card,child)in enumerate(schema['edges']):
            if parent:continue
            for h,v in enumerate(schema['heads'][e]):clause([-v,matrix[card][h]]);clause([v,-matrix[card][h]])
        added=0;coords=[];rows=schema['rows']
        for a,b in it.combinations(range(len(rows)),2):
            for t,C in enumerate(rows[a]):
                TA=set(rows[a][:t])
                if len(TA)!=t:continue
                for u,E in enumerate(rows[b]):
                    TB=set(rows[b][:u]);union=TA|TB
                    if len(TB)!=u or C==E or C in union or E in union:continue
                    coords.append((a,b,t,u));A=schema['heads'][schema['paths'][a][t]];B=schema['heads'][schema['paths'][b][u]]
                    for h,x in enumerate(A):
                        y=(h+(u-t)*s)%p
                        if y<k:clause([-x,-B[y]]);added+=1
        assert coords==[(r['left'],r['right'],r['left_raw'],r['right_raw'])for r in schema['origin_proof']['rules']]
        assert added==schema['origin_clauses']and count==schema['clauses']and not stream.readline()
    assert schema['gauge']is None and'active'not in schema and all(len(v)==k for v in schema['heads'])
    return dict(tag=tag,variables=schema['variables'],clauses=count,base_prefix_clauses=old['clauses'],
        root_matrix_and_all_origin_clauses_verified=True,origin_coordinates=len(coords),origin_clauses=added,first_input_not_fixed=True)


def native(rec,result):
    tag=rec['tag'];state=rec['container']['State'];host=rec['container']['HostConfig']
    assert not state['Running']and not state['OOMKilled']and not rec['external_stop']
    assert host['NanoCpus']==12*10**9 and host['Memory']==24*2**30 and rec['container']['Image']==result['image']
    mounts=rec['container']['Mounts'];assert len(mounts)==1 and mounts[0]['Destination']=='/input'and not mounts[0]['RW']
    assert all(f.suffix=='.cnf'for f in(HERE/'inputs').iterdir())
    for opt in ['-c=16','-solver=k','-shr-strat=1']:assert opt in rec['args']
    log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text())
    assert sha(HERE/(tag+'.log'))==rec['log_sha256']
    assert re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',log,re.M)[-1]==rec['status']
    schema=json.loads((HERE/(tag+'_schema.json')).read_bytes())
    assert sha(HERE/(tag+'.cnf'))==schema['cnf_sha256']==sha(HERE/'inputs'/(tag+'.cnf'))
    phys=None
    if rec['status']=='SATISFIABLE':
        t=parse_model(HERE/(tag+'.log'),schema['variables']);scan_cnf(HERE/(tag+'.cnf'),t);phys=physical_model(schema,t)
        assert stationary(schema['rows'],phys['key'],schema['parameter'])==phys['inputs']
    stats=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)',log,re.M)
    return dict(status=rec['status'],native_seconds=float(re.search(r'Resolution time:\s*([\d.]+)',log)[1]),
        workers_with_conflicts=sum(int(r[1])>0 for r in stats),conflicts=sum(int(r[1])for r in stats),
        propagations=sum(int(r[2])for r in stats)),phys


def main():
    start=time.monotonic();result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    for report in[result,pre]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    prior=ROOT/'experiments/naugam_eyes_included'
    assert sha(HERE/'fixed_core.py')==sha(prior/'encode.py')and sha(HERE/'base_oracle.py')==sha(prior/'oracle.py')
    assert sha(HERE/'origin_rule.py')==sha(ROOT/'experiments/asynchronous_fresh_origins/run.py')
    tiny=[];total=0
    for case in pre['cases']:
        fixture=case['fixture'];valid=[];nonzero=0;p=fixture['parameter'][0]
        for key in it.permutations(range(p)):
            total+=1;word=stationary(fixture['rows'],key,fixture['parameter'])
            if word is not None:valid.append(list(key));nonzero+=word[0][0]!=0
        assert valid==case['valid_keys']and nonzero==case['valid_nonzero_first_keys']
        if'key'in fixture:
            assert nonzero>0
            schema=json.loads((HERE/(case['tag']+'_schema.json')).read_bytes());truth=(HERE/(case['tag']+'_known.bin')).read_bytes()
            scan_cnf(HERE/(case['tag']+'.cnf'),truth);physical_model(schema,truth)
        tiny.append(exact_cnf(case['tag']))
    assert total==11280
    for rec in json.loads((HERE/'native_preflight.json').read_bytes()):native(rec,result)
    proofs=[exact_cnf(tag)for tag in['small','control','actual']]
    small=json.loads((HERE/'small_source.json').read_bytes());source=json.loads((HERE/'source_original.json').read_bytes())
    assert small==json.loads((ROOT/'experiments/naugam_flow29/controls.json').read_bytes())[0]
    assert source==json.loads((ROOT/'experiments/naugam_two_card_tree/sources.json').read_bytes())[1]
    actual_raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[actual_raw['full'][n]for n in actual_raw['names']]
    control=encrypt(source['inputs'],source['key'],(83,34,7,41))
    assert control==json.loads((HERE/'control_rows.json').read_bytes())and sum(map(len,actual))==1036
    for tag,rows,key,words in[('small',small['train'],small['key'],[w[:87]for w in small['words']]),('control',control,source['key'],source['inputs'])]:
        schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());truth=(HERE/(tag+'_known.bin')).read_bytes()
        assert schema['rows']==rows;scan_cnf(HERE/(tag+'.cnf'),truth);phys=physical_model(schema,truth)
        assert phys['key']==key and phys['inputs']==words
    assert json.loads((HERE/'actual_schema.json').read_bytes())['rows']==actual
    smallrec=result['small_outcome'];smallinfo,phys=native(smallrec,result);passed=False
    if phys:
        prediction=encrypt(small['words'],phys['key'],(29,12,2,14));matches=sum(a==b for r,t in zip(prediction,small['full'])for a,b in zip(r[87:],t[87:]))
        passed=phys['key']==small['key']and phys['inputs']==[w[:87]for w in small['words']]and matches==87
        assert matches==smallrec['reserve_matches']
    assert passed==smallrec['strict_gate_pass']
    outcomes=[]
    for row in result['outcomes']:
        rec=row['native'];assert row['parameter']==dict(d=34,s=7)
        info,phys=native(rec,result);assert '-t=600'in rec['args']and rec['seconds']<660
        assert rec['existence_check_pass']==(phys is not None)
        if row['kind']=='control':
            assert rec['status']!='UNSATISFIABLE'
            if phys:assert rec['source_key_equal']==(phys['key']==source['key'])
        outcomes.append(dict(kind=row['kind'],existence_check_pass=rec['existence_check_pass'],**info))
    assert(len(outcomes)==2 and passed)or(not outcomes and not passed)
    coverage=json.loads((ROOT/'experiments/naugam_scan_block03/coverage.json').read_bytes());assert coverage['remaining_order'][0]==dict(d=34,s=7)
    audit=dict(status='PASS',tiny_roots=11280,tiny=tiny,large_clause_checks=proofs,small=smallinfo,small_strict_gate_pass=passed,
        outcomes=outcomes,actual_cells=1036,proof_verified=False,seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'check.py',HERE/'result.json',HERE/'preflight.json']})
    target=HERE/'audit.json'
    if target.exists():
        frozen=json.loads(target.read_bytes());assert {k:v for k,v in frozen.items()if k!='seconds'}=={k:v for k,v in audit.items()if k!='seconds'}
        audit=frozen
    else:target.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
