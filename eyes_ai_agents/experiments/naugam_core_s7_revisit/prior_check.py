import gc,itertools,json,random,re,time
import fixed_core
from encode import HERE,ROOT,sha,digest,build,values,verify_clauses
from oracle import physical_model,scan_cnf,parse_model

def stationary(rows,key,param):
    p,d,s,k=param;words=[]
    for row in rows:
        deck=list(key);pos=[deck.index(c)for c in range(p)];word=[];clock=0
        for code in row:
            x=pos[code];h=(x+clock)%p
            if h>=k:return None
            word.append(h);y=(x+d)%p;other=deck[y]
            deck[x],deck[y]=other,code;pos[other],pos[code]=x,y;clock=(clock+s)%p
        words.append(word)
    return words

def exact(tag):
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes());p,d,s,k=z['parameter']
    assert k<=(d+s)%p<=p-k
    c,old=fixed_core.build(z['rows'],z['parameter'])
    assert z['base_variables']==old['variables']and z['base_clauses']==old['clauses']
    for field in ['root','heads','edges','paths','states']:assert z[field]==json.loads(json.dumps(old[field]))
    assert z['operations'][:len(old['operations'])]==old['operations']
    groups=[];rows=z['rows']
    for second in sorted({row[1]for row in rows if len(row)>=2}):
        panels=[i for i,row in enumerate(rows)if len(row)>=2 and row[1]==second]
        if len(panels)<2 or len({rows[i][0]for i in panels})!=len(panels):continue
        thirds=[]
        for third in sorted({rows[i][2]for i in panels if len(rows[i])>=3}):
            subset=[i for i in panels if len(rows[i])>=3 and rows[i][2]==third]
            if len(subset)>=3 and third!=second and third not in {rows[i][0]for i in subset}:thirds.append(subset)
        groups.append(dict(panels=panels,majorities=thirds))
    assert groups==z['opening_groups'];count=0;nv=old['variables']+1;channels=[];extraops=[];eq=0
    with (HERE/(tag+'.cnf')).open('rb')as f:
        assert f.readline().split()==[b'p',b'cnf',str(z['variables']).encode(),str(z['clauses']).encode()]
        def clause(*seq):
            nonlocal count
            assert f.readline()==(' '.join(map(str,seq))+' 0\n').encode(),(tag,count);count+=1
        for seq in c.clauses:clause(*seq)
        del c;gc.collect()
        for group in groups:
            panels=group['panels'];a=z['heads'][z['paths'][panels[0]][1]]
            for panel in panels[1:]:
                b=z['heads'][z['paths'][panel][1]]
                for x,y in zip(a,b):clause(-x,y);clause(x,-y);eq+=2
            for subset in group['majorities']:
                main=list(range(nv,nv+k));nv+=k;exceptions=list(range(nv,nv+len(subset)));nv+=len(subset)
                clause(*main);previous=None
                for i in range(k-1):
                    q=nv;nv+=1;extraops.append(['copy',q,main[i]]if previous is None else['or',q,previous,main[i]])
                    clause(-main[i],q)
                    if previous is not None:clause(-previous,q);clause(-main[i],-previous)
                    previous=q
                if k>1:clause(-main[-1],-previous)
                for i,e in enumerate(exceptions):
                    for other in exceptions[i+1:]:clause(-e,-other)
                for panel,e in zip(subset,exceptions):
                    vector=z['heads'][z['paths'][panel][2]]
                    for h,m in enumerate(main):
                        clause(-m,e,vector[h]);clause(-m,-e,-vector[h])
                        allowed=sorted(q for q in set([(h-d)%p,(h-2*d)%p])if q!=h and q<k)
                        clause(-m,-e,*[vector[q]for q in allowed])
                channels.append(dict(panels=subset,main=main,exceptions=exceptions))
        assert count==z['prior_clauses']and nv==z['prior_variables']+1
    assert channels==z['majority_channels']and eq==z['equality_clauses']
    assert extraops==z['operations'][z['base_operations']:z['prior_operations']]
    return dict(tag=tag,variables=z['variables'],clauses=count,base_clauses=z['base_clauses'],groups=len(groups),majorities=len(channels))

def native(rec):
    tag=rec['tag'];c=rec['container'];host=c['HostConfig'];state=c['State']
    assert not state['Running']and not state['OOMKilled']and not rec['external_stop']
    assert host['NanoCpus']==12*10**9 and host['Memory']==24*2**30
    assert c['Image']=='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
    mounts=c['Mounts'];assert len(mounts)==1 and mounts[0]['Destination']=='/input'and not mounts[0]['RW']
    assert all(f.suffix=='.cnf'for f in(HERE/'inputs').iterdir())
    assert all(opt in rec['args']for opt in ['-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1'])
    assert sha(HERE/(tag+'.log'))==rec['log_sha256']
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes())
    assert sha(HERE/(tag+'.cnf'))==sha(HERE/'inputs'/(tag+'.cnf'))==z['cnf_sha256']
    log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text())
    assert re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',log,re.M)[-1]==rec['status']
    phys=None
    if rec['status']=='SATISFIABLE':
        t=parse_model(HERE/(tag+'.log'),z['variables']);scan_cnf(HERE/(tag+'.cnf'),t);phys=physical_model(z,t)
        assert stationary(z['rows'],phys['key'],z['parameter'])==phys['inputs']
        assert phys==rec['validation']['physical']and t==(HERE/(tag+'_returned.bin')).read_bytes()
    stats=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)',log,re.M)
    if tag in ['actual','control']:assert sorted(int(r[0])for r in stats)==list(range(16))and all(int(r[1])>0 for r in stats)
    return dict(tag=tag,status=rec['status'],native_seconds=float(re.search(r'Resolution time:\s*([\d.]+)',log)[1]),
        workers_with_conflicts=sum(int(r[1])>0 for r in stats),conflicts=sum(int(r[1])for r in stats),propagations=sum(int(r[2])for r in stats)),phys

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    for report in [result,pre]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    manifest=json.loads((HERE/'manifest.json').read_bytes())
    for path,value in manifest['hashes'].items():assert sha(ROOT/path)==value,path
    prior=ROOT/'experiments/naugam_opening_s10'
    for name in ['fixed_core.py','base_oracle.py','encode.py','oracle.py']:assert sha(HERE/name)==sha(prior/name)
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][name]for name in raw['names']]
    source=json.loads((HERE/'source.json').read_bytes());assert source['seed']==888000
    # Independently regenerate frozen construction and RNG draw ordering.
    key=[None]*83
    for q,c in [(71,66),(59,5)]+[(i,row[0])for i,row in enumerate(actual)]:key[q]=c
    free=[q for q,c in enumerate(key)if c is None];labels=sorted(set(range(83))-{c for c in key if c is not None})
    rng=random.Random(888000);rng.shuffle(labels)
    for q,c in zip(free,labels):key[q]=c
    words=[[i,0,0]+[rng.randrange(41)for _ in range(len(row)-3)]for i,row in enumerate(actual)]
    assert key==source['key']and words==source['words']
    assert stationary(source['rows'],key,[83,29,12,41])==words
    assert sum(map(len,source['rows']))==sum(map(len,actual))==1036
    assert all(row[:3]==target[:3]for row,target in zip(source['rows'],actual))
    assert {c for row in source['rows']for c in row}==set(range(83))
    total=0;exacts=[]
    for case in pre['cases']:
        valid=[];fixture=case['fixture']
        for candidate in itertools.permutations(range(fixture['parameter'][0])):
            total+=1
            if stationary(fixture['rows'],candidate,fixture['parameter'])is not None:valid.append(list(candidate))
        assert valid==case['valid_keys'];exacts.append(exact(case['tag']))
        if 'key'in fixture:
            z=json.loads((HERE/(case['tag']+'_schema.json')).read_bytes());t=(HERE/(case['tag']+'_known.bin')).read_bytes()
            scan_cnf(HERE/(case['tag']+'.cnf'),t);phys=physical_model(z,t);assert phys['key']==fixture['key']
    assert total==21360
    for rec in pre['abstract_majority']:
        hs=rec['heads'];common=[h for h in set(hs)if hs.count(h)>=2]
        expected=bool(common)and all(h==common[0]or(common[0]-h)%7 in {6,5}for h in hs)
        assert rec['satisfiable']==expected
    witnesses=json.loads((ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json').read_bytes())['witnesses']
    for witness,record in zip(witnesses,pre['prefix_witnesses']):
        rows=[row[:3]for row in witness['ciphertext']];word=[w[:3]for w in witness['words']]
        assert stationary(rows,witness['key'],witness['parameter'])==word
        c,z=build(rows,witness['parameter']);t=values(z,witness['key'],word);verify_clauses(c.clauses,t);physical_model(z,t)
        assert record['tag']==witness['tag']and record['clauses']==len(c.clauses)
    for tag in ['actual','control']:exacts.append(exact(tag))
    z=json.loads((HERE/'control_schema.json').read_bytes());t=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',t)
    phys=physical_model(z,t);assert phys['key']==key and phys['inputs']==words
    az=json.loads((HERE/'actual_schema.json').read_bytes());assert az['rows']==actual and z['rows']==source['rows']
    assert az['opening_groups']==z['opening_groups']and az['paths']==z['paths']
    for rec in json.loads((HERE/'native_preflight.json').read_bytes()):native(rec)
    outcomes=[]
    for record in result['outcomes']:
        report,phys=native(record['native'])
        if record['kind']=='control'and phys is not None:
            report.update(key_equal=phys['key']==key,heads_equal=phys['inputs']==words)
            assert report['key_equal']==record['native']['key_equal']and report['heads_equal']==record['native']['heads_equal']
        outcomes.append(report)
    paths=[HERE/name for name in ['check.py','result.json','preflight.json','manifest.json','source.json','control_known.bin']]
    paths+=list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    audit=dict(status='PASS',root_permutations=total,prefix_witnesses=10,exact_clauses=exacts,outcomes=outcomes,
        source_same_actual_first27=True,all_model_preservation_checks=True,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',outcomes=outcomes,seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
