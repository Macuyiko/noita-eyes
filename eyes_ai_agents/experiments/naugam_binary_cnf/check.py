"""Independent prefix/union/physical-bit/gate/whole-clause audit."""
import hashlib,itertools,json,re,time
from pathlib import Path
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/naugam_eager_cnf'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def gate_truth():
    import encode as generator
    checked=0
    for kind,arity in [('and',n)for n in range(2,8)]+[('xor',2),('mux',3)]:
        circuit=generator.Circuit();args=[circuit.new()for _ in range(arity)]
        z=circuit.and_(*args)if kind=='and'else circuit.xor(*args)if kind=='xor'else circuit.mux(*args)
        for inputs in itertools.product([False,True],repeat=arity):
            expected=all(inputs)if kind=='and'else inputs[0]!=inputs[1]if kind=='xor'else inputs[1]if inputs[0]else inputs[2]
            for output in [False,True]:
                valuation={1:True,z:output};valuation.update(zip(args,inputs))
                actual=all(any(valuation[abs(lit)]==(lit>0)for lit in clause)for clause in circuit.clauses)
                assert actual==(output==expected);checked+=1
    return checked
def structure(meta):
    rows=meta['rows'];p,d,s,k=meta['param'];prefixes={():0};paths=[];parent=[None];live=[set()]
    for row in rows:
        path=[];prefix=();live[0].update(row)
        for i,c in enumerate(row):
            before=prefixes[prefix];prefix+=c,
            if prefix not in prefixes:prefixes[prefix]=len(parent);parent.append((before,c));live.append(set())
            node=prefixes[prefix];live[node].update(row[i+1:]);path.append(node)
        paths.append(path)
    cells=sorted((node,c)for node,cards in enumerate(live)for c in cards);indices={x:i for i,x in enumerate(cells)};uf=list(range(len(cells)))
    def find(x):
        while uf[x]!=x:uf[x]=uf[uf[x]];x=uf[x]
        return x
    def union(a,b):
        x,y=find(indices[a]),find(indices[b]);uf[max(x,y)]=min(x,y)
    for a,u,b,v,n in meta['words']:
        pairs=list(zip(rows[a][u+1:u+n],rows[b][v+1:v+n]));forward={};backward={}
        for x,y in pairs:assert forward.setdefault(x,y)==y and backward.setdefault(y,x)==x
        for offset in range(n):
            left,right=paths[a][u+offset],paths[b][v+offset]
            for x,y in pairs:
                if(left,x)in indices and(right,y)in indices:union((left,x),(right,y))
    ordered=sorted({find(i)for i in range(len(cells))});names={root:i for i,root in enumerate(ordered)};groups={cell:names[find(i)]for i,cell in enumerate(cells)}
    assert meta['groups']==[[node,c,i]for(node,c),i in sorted(groups.items())]
    domains=[(1<<p)-1]*len(ordered);transitions=[];seen=set()
    for node in range(1,len(parent)):
        before,eye=parent[node];h=groups[before,eye];domains[h]&=(1<<k)-1
        for card in sorted(live[node]):
            signature=(h,groups[before,card],groups[node,card],eye==card)
            if signature not in seen:transitions.append(list(signature));seen.add(signature)
    assert domains==meta['domains']and transitions==meta['transitions'];assert meta['roots']=={str(c):groups[0,c]for c in sorted(live[0])}
    assert len(meta['primary'])==len(ordered)and all(len(bits)==(p-1).bit_length()for bits in meta['primary'])
    return paths,live,groups
def decode(rows,key,param):
    p,d,s,k=param;words=[]
    for row in rows:
        pos={card:i for i,card in enumerate(key)};word=[]
        for card in row:
            h=pos[card]
            if h>=k:return None
            word.append(h);partner=(h+d)%p
            pos={c:((partner if x==h else h if x==partner else x)+s)%p for c,x in pos.items()}
        words.append(word)
    return words
def evaluate(meta,key):
    paths,live,groups=structure(meta);p,d,s,k=meta['param'];known={}
    for row,path in zip(meta['rows'],paths):
        pos={c:i for i,c in enumerate(key)}
        for node in [0]+path:
            for c in live[node]:
                index=groups[node,c];assert known.setdefault(index,pos[c])==pos[c]
            if node==path[-1]:break
            depth=0 if node==0 else path.index(node)+1;head=pos[row[depth]];assert head<k;partner=(head+d)%p
            pos={c:((partner if x==head else head if x==partner else x)+s)%p for c,x in pos.items()}
    truth=bytearray(meta['variables']+1);truth[1]=1;covered={1}
    for index,bits in enumerate(meta['primary']):
        for bit,var in enumerate(bits):assert var not in covered;covered.add(var);truth[var]=(known[index]>>bit)&1
    for kind,z,args in meta['gates']:
        assert z not in covered and all(abs(x)in covered for x in args);values=[truth[abs(x)]if x>0 else 1-truth[-x]for x in args]
        if kind=='and':out=int(all(values))
        elif kind=='xor':assert len(values)==2;out=values[0]^values[1]
        else:assert kind=='mux'and len(values)==3;out=values[1]if values[0]else values[2]
        truth[z]=out;covered.add(z)
    assert len(covered)==meta['variables'];return truth
def clauses(path,truth):
    count=maximum=0
    with path.open()as f:
        header=f.readline().split();assert header[:2]==['p','cnf']
        for line in f:
            literals=list(map(int,line.split()));assert literals[-1]==0;maximum=max(maximum,max(map(abs,literals)))
            assert any(bool(truth[abs(x)])==(x>0)for x in literals[:-1]);count+=1
    assert list(map(int,header[2:]))==[maximum,count];return count
def main():
    begin=time.monotonic();gatechecks=gate_truth();result=json.loads((HERE/'result.json').read_text());small=json.loads((HERE/'preflight.json').read_text());original=json.loads((OLD/'preflight.json').read_text());count=valid=checked=0
    for fixture,old in zip(small['tiny'],original['cases'],strict=True):
        index=fixture['case'];meta=json.loads((HERE/f'tiny{index}_meta.json').read_text());assert meta['rows']==old['rows']and meta['param']==old['parameter']and meta['words']==old['words'];structure(meta);expected=[]
        formula=[list(map(int,line.split()))[:-1]for line in(HERE/f'tiny{index}.raw.cnf').read_text().splitlines()]
        with Solver(name='g3',bootstrap_with=formula)as solver:
            for perm in itertools.permutations(range(meta['param'][0])):
                count+=1;word=decode(meta['rows'],perm,meta['param']);okay=word is not None and all(word[a][u+1:u+n]==word[b][v+1:v+n]for a,u,b,v,n in meta['words'])
                assumptions=[]
                for card,indexvar in meta['roots'].items():
                    position=perm.index(int(card));assumptions.extend(var if position>>j&1 else-var for j,var in enumerate(meta['primary'][indexvar]))
                assert solver.solve(assumptions=assumptions)==okay
                if okay:expected.append(list(perm));valid+=1;checked+=clauses(HERE/f'tiny{index}.cnf',evaluate(meta,perm))
        assert expected==fixture['keys']and len(expected)==old['valid_keys']and sha(HERE/f'tiny{index}.cnf')==fixture['cnf_sha256']
    assert count==30960 and valid==15
    src=json.loads((OLD/'source.json').read_text());meta=json.loads((HERE/'control_meta.json').read_text());known=json.loads((HERE/'known.json').read_text());assert meta['rows']==[src['rows'][i]for i in [0,1,2,6,7,8]]
    oldcontrol=json.loads((OLD/'control.json').read_text())['result'];assert meta['param']==oldcontrol['parameter']and meta['words']==oldcontrol['words'];truth=evaluate(meta,src['key']);assert digest(list(truth))==known['truth_sha256'];assert clauses(HERE/'control.cnf',truth)==3116017
    assert sha(HERE/'control.cnf')==known['model_sha256']==meta['cnf_sha256'];assert meta['variables']==780599;assert sum(map(len,meta['primary']))==133196
    for record,fixture in zip(result['native_preflight'],small['tiny'],strict=True):
        assert record['status']==('SATISFIABLE'if fixture['keys']else'UNSATISFIABLE');assert record['exit_code']==(10 if fixture['keys']else 20);assert not record['external_stop']and not record['container']['State']['OOMKilled'];assert sha(HERE/(record['tag']+'.log'))==record['log_sha256']
        if fixture['keys']:
            assignment={}
            for line in(HERE/(record['tag']+'.log')).read_text().splitlines():
                if line.startswith('v '):
                    for lit in map(int,line.split()[1:]):
                        if lit:assignment[abs(lit)]=lit>0
            native_truth=bytearray(max(assignment)+1)
            for v,x in assignment.items():native_truth[v]=x
            clauses(HERE/(record['tag']+'.cnf'),native_truth)
    native=result['control'];assert native==json.loads((HERE/'control.json').read_text());assert not native['container']['State']['Running'];assert sha(HERE/'control.log')==native['log_sha256']
    assert not native['external_stop']and not native['container']['State']['OOMKilled']
    assert native['container']['HostConfig']['NanoCpus']==16000000000 and native['container']['HostConfig']['Memory']==64*1024**3
    for flag in ['-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1','-v=1','-t=600']:assert flag in native['args']
    assert result['image']==json.loads((ROOT/'experiments/naugam_painless/result.json').read_text())['image'];assert result['image']in native['args']
    text=re.sub(r'\x1b\[[0-9;]*m','',(HERE/'control.log').read_text());assert 'Producers: 16, Consumers: 16'in text
    assert 'Successfully parsed 3116017 clauses (filtered out: 0) with 780599 variables'in text
    cpus=[float(json.loads(sample['stats'])['CPUPerc'].rstrip('%'))for sample in native['resources']if sample['stats']];assert max(cpus)>800
    rows=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|',text,re.M)
    stats=[dict(worker=int(i),conflicts=int(c),propagations=int(p),restarts=int(r),decisions=int(d))for i,c,p,r,d in rows]
    assert len(stats)==16 and {r['worker']for r in stats}==set(range(16));assert all(r['conflicts']>0 for r in stats)
    sharing=re.findall(r'Strategy Basic Stats: receivedCls (\d+), sharedCls (\d+), filteredAtImport: (\d+)',text);assert sharing
    if native['status']=='UNKNOWN':assert native['exit_code']==0 and not result['physical_gate']['passed']and not re.search(r'^v ',text,re.M)
    elif native['status']=='SATISFIABLE':
        assignment={}
        for line in text.splitlines():
            if line.startswith('v '):
                for lit in map(int,line.split()[1:]):
                    if lit:assert abs(lit)not in assignment;assignment[abs(lit)]=lit>0
        modeltruth=bytearray(meta['variables']+1)
        for v,x in assignment.items():modeltruth[v]=x
        assert clauses(HERE/'control.cnf',modeltruth)==3116017
        deck=[None]*83
        for card,index in meta['roots'].items():
            pos=sum(modeltruth[var]<<j for j,var in enumerate(meta['primary'][index]));assert deck[pos]is None;deck[pos]=int(card)
        assert sorted(deck)==list(range(83));physical=result['physical_gate'];assert deck==physical['key']and digest(deck)==physical['key_sha256']
        word=decode(meta['rows'],deck,meta['param']);assert word==physical['decoded_training']and word is not None
        assert all(word[a][u+1:u+n]==word[b][v+1:v+n]for a,u,b,v,n in meta['words']);rename={};reverse={};consistent=True
        for p,ops in zip([0,1,2,6,7,8],word):
            for a,b in zip(src['inputs'][p],ops,strict=True):
                if a in rename and rename[a]!=b or b in reverse and reverse[b]!=a:consistent=False
                rename[a]=b;reverse[b]=a
        assert consistent==physical['training_alignment']
        if not consistent:assert not physical['passed']
        else:
            assert rename=={int(k):v for k,v in physical['rename'].items()}and digest(rename)==physical['rename_sha256'];predictions=[]
            for p in [3,4,5]:
                positions={c:i for i,c in enumerate(deck)};outputs=[]
                for original in src['inputs'][p]:
                    h=rename[original];outputs.append(next(c for c,x in positions.items()if x==h));partner=(h+33)%83;positions={c:((partner if x==h else h if x==partner else x)+8)%83 for c,x in positions.items()}
                predictions.append(outputs)
            assert predictions==physical['predictions']and physical['reserve_cells']==360;assert(predictions==[src['rows'][p]for p in [3,4,5]])==physical['passed']
    else:raise AssertionError('Unexpected solver status')
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    assert result['actual']=='UNRUN'
    audit=dict(status='PASS',gate_truth_assignments=gatechecks,tiny_keys=count,valid_tiny_keys=valid,tiny_known_clauses=checked,full_known_clauses=3116017,full_variables=780599,known_truth_sha256=digest(list(truth)),native_status=native['status'],worker_totals={key:sum(r[key]for r in stats)for key in ['conflicts','propagations','restarts','decisions']},worker_launch_seconds=re.findall(r'c\[([0-9.]+)\] All solvers are fully initialized and launched',text),sharing=sharing,max_sampled_cpu_percent=max(cpus),external_stop=native['external_stop'],oom=native['container']['State']['OOMKilled'],seconds=time.monotonic()-begin,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'encode.py',HERE/'preflight.py',HERE/'run.py',HERE/'check.py',HERE/'result.json',HERE/'control.cnf',HERE/'control_meta.json',HERE/'control.log',ROOT/'data/corpus.json',OLD/'source.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
