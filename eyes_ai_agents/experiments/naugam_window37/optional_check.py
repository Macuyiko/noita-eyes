import gc,itertools,json,random,time
import prior_check
from encode import HERE,ROOT,sha,build,values,verify_clauses
from oracle import scan_cnf,physical_model

def extract(rows):
    longest={}
    for end in range(4,max(map(len,rows))+1):
        for prefix in sorted({tuple(row[1:end])for row in rows if len(row)>=end}):
            panels=[i for i,row in enumerate(rows)if len(row)>=end and tuple(row[1:end])==prefix]
            initial={rows[i][0]for i in panels}
            if len(panels)<3 or len(initial)!=len(panels)or initial&set(prefix):continue
            if len(panels)-len(set(prefix))+1>=2:longest[tuple(panels)]=dict(panels=panels,prefix=list(prefix))
    return [longest[key]for key in sorted(longest)]

def exact(tag):
    prior_check.exact(tag);z=json.loads((HERE/(tag+'_schema.json')).read_bytes());k=z['parameter'][3]
    nv=z['prior_variables']+1;count=z['prior_clauses'];ops=[];cores=[]
    with (HERE/(tag+'.cnf')).open('rb')as f:
        header=f.readline().split();assert list(map(int,header[2:]))==[z['variables'],z['clauses']]
        for _ in range(count):assert f.readline()
        def clause(*lits):
            nonlocal count
            assert f.readline()==(' '.join(map(str,lits))+' 0\n').encode(),(tag,count);count+=1
        for block in extract(z['rows']):
            seen=set();previous=None;steps=[];m=len(block['panels'])
            for t,c in enumerate(block['prefix']):
                main=list(range(nv,nv+k));nv+=k;alive=list(range(nv,nv+m));nv+=m
                clause(*main);counter=None
                for h in range(k-1):
                    q=nv;nv+=1;ops.append(['copy',q,main[h]]if counter is None else['or',q,counter,main[h]])
                    clause(-main[h],q)
                    if counter is not None:clause(-counter,q);clause(-main[h],-counter)
                    counter=q
                if k>1:clause(-main[-1],-counter)
                clause(*alive);deaths=[]
                if t==0:
                    for a in alive:clause(a)
                else:
                    for a,b in zip(alive,previous):clause(-a,b)
                    if c in seen:
                        for a,b in zip(alive,previous):clause(-b,a)
                    else:
                        deaths=list(range(nv,nv+m));nv+=m
                        for dead,a,b in zip(deaths,alive,previous):clause(-dead,b);clause(-dead,-a);clause(dead,-b,a)
                        for i,dead in enumerate(deaths):
                            for other in deaths[i+1:]:clause(-dead,-other)
                for a,panel in zip(alive,block['panels']):
                    H=z['heads'][z['paths'][panel][t+1]]
                    for h,M in enumerate(main):clause(-a,-M,H[h])
                steps.append(dict(main=main,alive=alive,deaths=deaths));previous=alive;seen.add(c)
            cores.append(dict(**block,steps=steps))
        assert count==z['optional_core_clauses']and nv==z['variables']+1
    assert cores==z['cores']and ops==z['operations'][z['prior_operations']:]
    return dict(tag=tag,variables=z['variables'],clauses=count,prior_clauses=z['prior_clauses'],cores=[dict(panels=b['panels'],prefix=b['prefix'])for b in cores])

def possible(words,prefix):
    m=len(words);active={2**m-1};seen=set()
    for t,c in enumerate(prefix):
        following=set();budget=int(t>0 and c not in seen)
        for old in active:
            for mask in range(1,2**m):
                if mask&~old or(old^mask).bit_count()>budget:continue
                if len({words[i][t]for i in range(m)if mask>>i&1})==1:following.add(mask)
        active=following;seen.add(c)
    return bool(active)

def regenerate(actual):
    p,d,s,k=83,28,13,41;boards=[list(range(p))for _ in actual];root=[None]*p;origins={};words=[[]for _ in actual];records=[]
    for i,row in enumerate(actual):
        root[i]=row[0];origins[row[0]]=i;words[i].append(i)
        boards[i][i],boards[i][(i+d)%p]=boards[i][(i+d)%p],boards[i][i]
    for t in range(1,6):
        for code in sorted({row[t]for row in actual}):
            group=[i for i,row in enumerate(actual)if row[t]==code]
            if code not in origins:
                candidates=[]
                for h in range(k):
                    slot=(h-t*s)%p;tokens=[boards[i][slot]for i in group]
                    if len(set(tokens))==1 and root[tokens[0]]is None:candidates.append((h,tokens[0]))
                assert candidates;h,token=candidates[0];root[token]=code;origins[code]=token;heads=[h]*len(group)
            else:heads=[(boards[i].index(origins[code])+t*s)%p for i in group]
            records.append(dict(raw=t,code=code,panels=group,heads=heads,origin=origins[code]))
            for i,h in zip(group,heads):
                assert h<k;words[i].append(h);x=(h-t*s)%p;y=(x+d)%p;boards[i][x],boards[i][y]=boards[i][y],boards[i][x]
    rng=random.Random(890000);remaining=sorted(set(range(p))-{c for c in root if c is not None});rng.shuffle(remaining)
    for q,c in zip([q for q,c in enumerate(root)if c is None],remaining):root[q]=c
    for i,row in enumerate(actual):words[i]+=[rng.randrange(k)for _ in range(len(row)-6)]
    return root,words,records

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for record in[result,pre]:
        for path,value in record['hashes'].items():assert sha(ROOT/path)==value,path
    manifest=json.loads((HERE/'manifest.json').read_bytes())
    for path,value in manifest['hashes'].items():assert sha(ROOT/path)==value,path
    prior=ROOT/'experiments/naugam_opening_s12'
    for a,b in manifest['copied'].items():assert sha(HERE/a)==sha(prior/b)
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][name]for name in raw['names']]
    source=json.loads((HERE/'source.json').read_bytes());key,words,records=regenerate(actual)
    assert source['seed']==890000 and key==source['key']and words==source['words']and records==source['construction']
    assert sum(map(len,actual))==sum(map(len,source['rows']))==1036
    assert prior_check.stationary(source['rows'],key,[83,28,13,41])==words
    assert all(row[:6]==target[:6]for row,target in zip(source['rows'],actual))
    assert {c for row in source['rows']for c in row}==set(range(83))
    total=0;exacts=[]
    for rec in pre['cases']:
        case=rec['fixture'];valid=[]
        for candidate in itertools.permutations(range(case['parameter'][0])):
            total+=1
            if prior_check.stationary(case['rows'],candidate,case['parameter'])is not None:valid.append(list(candidate))
        assert valid==rec['valid_keys'];exacts.append(exact(rec['tag']))
        if 'key'in case:
            z=json.loads((HERE/(rec['tag']+'_schema.json')).read_bytes());truth=(HERE/(rec['tag']+'_known.bin')).read_bytes()
            scan_cnf(HERE/(rec['tag']+'.cnf'),truth);phys=physical_model(z,truth);assert phys['key']==case['key']
    assert total==31440
    for rec in pre['pure_nested']:assert rec['satisfiable']==possible(rec['words'],[10,11,10])
    corrected=[[0,0,0],[0,0,0],[0,0,1]];bad=[[0,0,0],[0,0,1],[0,1,0]]
    assert possible(corrected,[10,11,10])and not possible(bad,[10,11,10])
    witnesses=json.loads((ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json').read_bytes())['witnesses']
    for rec in witnesses:
        rows=[row[:3]for row in rec['ciphertext']];word=[w[:3]for w in rec['words']]
        assert prior_check.stationary(rows,rec['key'],rec['parameter'])==word
        c,z=build(rows,rec['parameter']);t=values(z,rec['key'],word);verify_clauses(c.clauses,t);physical_model(z,t)
    assert pre['finite_witness_cases']==267220
    for tag in ['actual','control']:exacts.append(exact(tag))
    z=json.loads((HERE/'control_schema.json').read_bytes());t=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',t)
    phys=physical_model(z,t);assert phys['key']==key and phys['inputs']==words
    az=json.loads((HERE/'actual_schema.json').read_bytes());assert az['rows']==actual and z['rows']==source['rows']
    assert extract(actual)==extract(source['rows'])and az['paths']==z['paths']
    for rec in json.loads((HERE/'native_preflight.json').read_bytes()):prior_check.native(rec)
    outcomes=[]
    for record in result['outcomes']:
        report,phys=prior_check.native(record['native'])
        if record['kind']=='control'and phys is not None:
            report.update(key_equal=phys['key']==key,heads_equal=phys['inputs']==words)
            assert report['key_equal']==record['native']['key_equal']and report['heads_equal']==record['native']['heads_equal']
        outcomes.append(report)
    paths=[HERE/name for name in ['check.py','prior_check.py','result.json','preflight.json','manifest.json','source.json','control_known.bin','oracle_correction.json']]
    paths+=list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    audit=dict(status='PASS',root_permutations=total,pure_head_arrays=512,known_prefix_witnesses=10,
        finite_auxiliary_checks_producer=267220,exact_clauses=exacts,outcomes=outcomes,source_same_actual_first54=True,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',outcomes=outcomes,seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
