"""Independent compositional circuit/CNF and physical bank audit, no solver import."""
import copy
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import random
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';CACHE={}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def unpack(p):return json.loads(gzip.decompress(Path(p).read_bytes()))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N107|20261103|'+s).encode()).digest()[:8],'big')
def lv(lit,values):return values[abs(lit)] if lit>0 else not values[abs(lit)]
def op(name,a,b):return (a!=b) if name=='xor' else (a and b) if name=='and' else (a or b) if name=='or' else (_ for _ in ()).throw(AssertionError(name))
def assignment(hard,model):
    assert model is not None and len({abs(v) for v in model})==len(model);values={abs(v):v>0 for v in model};assert all(any(lv(v,values) for v in clause) for clause in hard);return values
def circuit(hard,m,initial,header):
    assert hard[:len(header)]==header;covered=set(range(len(header)));outputs=[]
    for name,a,b,out,start,end in m['gates']:
        assert out>max(abs(a),abs(b)) and abs(a)!=abs(b) and min(abs(a),abs(b))>1 and out not in outputs;outputs.append(out)
        assert 0<=start<end<=len(hard)
        for idx in range(start,end):assert idx not in covered;covered.add(idx);assert {abs(v) for v in hard[idx]}<={abs(a),abs(b),out}
        for av,bv,ov in itertools.product([False,True],repeat=3):
            values={1:True,abs(a):av if a>0 else not av,abs(b):bv if b>0 else not bv,out:ov};satisfied=all(any(lv(v,values) for v in clause) for clause in hard[start:end]);assert satisfied==(ov==op(name,av,bv))
    assert outputs==list(range(max(initial+[1])+1,m['nv']+1))
    allcellgates=[]
    for a,b,cin,s,carry,start,end in m['cells']:
        free=sorted({abs(v) for v in [a,b,cin] if abs(v)!=1});allcellgates.extend(range(start,end))
        for word in itertools.product([False,True],repeat=len(free)):
            values=dict(zip(free,word));values[1]=True;total=int(lv(a,values))+int(lv(b,values))+int(lv(cin,values))
            for name,x,y,z,_,__ in m['gates'][start:end]:values[z]=op(name,lv(x,values),lv(y,values))
            assert int(lv(s,values))+2*int(lv(carry,values))==total
    assert allcellgates==list(range(len(m['gates'])));cell_use=[]
    for adder in m['adders']:
        left,right=adder['left'],adder['right'];assert len(adder['cells'])==max(len(left),len(right));carry=-1;out=[]
        for i,cell in enumerate(adder['cells']):
            a,b,cin,s,nextcarry,_,__=m['cells'][cell];assert a==(left[i] if i<len(left) else -1) and b==(right[i] if i<len(right) else -1) and cin==carry;out.append(s);carry=nextcarry;cell_use.append(cell)
        if carry!=-1:out.append(carry)
        while out and out[-1]==-1:out.pop()
        assert out==adder['output']
    assert cell_use==list(range(len(m['cells'])));adder_use=[]
    for counter in m['counters']:
        inputs=counter['inputs'];assert len(inputs)==len(set(inputs)) and all(v in initial for v in inputs);nodes=[[v] for v in inputs];leaves=[{i} for i in range(len(inputs))]
        for a,b,adder,out in counter['merges']:
            assert 0<=a<out and 0<=b<out and out==len(nodes) and not leaves[a]&leaves[b];addition=m['adders'][adder];assert addition['left']==nodes[a] and addition['right']==nodes[b];nodes.append(addition['output']);leaves.append(leaves[a]|leaves[b]);adder_use.append(adder)
        assert nodes==counter['nodes']
        if inputs:assert leaves[counter['root']]==set(range(len(inputs))) and nodes[counter['root']]==counter['output']
        else:assert counter['root'] is None and counter['output']==[] and not counter['merges']
    assert adder_use==list(range(len(m['adders'])));return covered
def events(rows,n,H,order):
    out=[]
    for i,row in enumerate(rows):
        owners={j:v for j,v in enumerate(order)};top=H;last={}
        for j,c in enumerate(row):
            assert c!=top;t=next(t for t,v in owners.items() if v==c)
            if t in last:
                others={v for v,when in last.items() if when>last[t]};out.append([1<<t,sum(1<<v for v in others),len(others),i,j])
            owners[t]=top;top=c;last[t]=j
    unique=sorted({tuple(e[:3]) for e in out});return out,[list(v) for v in unique]
def normal(clause):
    if 1 in clause or any(-v in clause for v in clause):return None
    return sorted(set(v for v in clause if v!=-1),key=lambda v:(abs(v),v))
def formula(f,data):
    hard,soft,m=f['hard'],f['soft'],f['meta'];n=data['n'];bank=list(range(2,n+1));used={str(r):n+1+i for i,r in enumerate(v for v in range(1-n,n) if v)};assert m['bank']==bank and m['used']==used and soft==[[-used[str(r)]] for r in range(1-n,n) if r]
    records,unique=events(data['rows'],n,data['H'],data['label_order']);assert m['records']==records and m['unique']==unique;covered=circuit(hard,m,bank+list(used.values()),[[1],[-bank[0]]]);index=0
    for bit,D,d in unique:
        anchor=bank[bit.bit_length()-1];inputs=[bank[j] for j in range(n-1) if D>>j&1]
        for count in range(d+1):
            entry=m['implications'][index];index+=1;counter=m['counters'][entry['counter']];assert counter['inputs']==inputs and entry['anchor']==anchor and entry['count']==count and entry['positive']==1+d-count and entry['negative']==-1-count;mismatch=[-v if count>>i&1 else v for i,v in enumerate(counter['output'])]
            expected=[normal([anchor]+mismatch+[used[str(1+d-count)]]),normal([-anchor]+mismatch+[used[str(-1-count)]])];expected=[v for v in expected if v is not None];assert hard[entry['start']:entry['end']]==expected
            for idx in range(entry['start'],entry['end']):assert idx not in covered;covered.add(idx)
    assert index==len(m['implications']) and covered==set(range(len(hard)));return records
def physical(data,bits,rows=None):
    n=data['n'];order=data['label_order'];H=data['H'];assert len(bits)==n-1 and bits[0]==0 and set(bits)<={0,1};left=[v for v,b in zip(order,bits) if b];right=[v for v,b in zip(order,bits) if not b];initial=left[::-1]+[H]+right;k=len(left);out=[]
    for i,row in enumerate(data['rows'] if rows is None else rows):
        d=list(initial);owners={j:v for j,v in enumerate(order)};top=H;seen=set()
        for j,c in enumerate(row):
            assert c!=top;t=next(t for t,v in owners.items() if v==c);p=d.index(c);d.pop(p);d.insert(k,c)
            if t in seen:out.append([i,j,p-k])
            owners[t]=top;top=c;seen.add(t)
    return out
def witness(f,data,model,w,native_cost):
    values=assignment(f['hard'],model);bits=[int(values[v]) for v in f['meta']['bank']];ranks=[z for _,__,z in physical(data,bits)];support=sorted(set(ranks));enabled=sorted(int(r) for r,v in f['meta']['used'].items() if values[v]);assert bits==w['bank'] and digest(bits)==w['bank_sha256'] and ranks==w['prefix_ranks'] and support==w['prefix_support']==w['enabled_ranks']==enabled and len(support)==native_cost
def candidate(j,lengths):
    s=seed(f'candidate|{j}');rng=random.Random(s);deck=list(range(83));rng.shuffle(deck);k=rng.randrange(20,42);S=sorted([0,82]+rng.sample([v for v in range(1,82) if v!=k],24));rows=[];words=[]
    for length in lengths:
        d=list(deck);row=[];word=[]
        for _ in range(length):p=rng.choice(S);c=d.pop(p);d.insert(k,c);row.append(c);word.append(p)
        rows.append(row);words.append(word)
    return dict(candidate=j,generation_seed=s,deck=deck,k=k,S=S,H=deck[k],rows=rows,selectors=words,key_sha256=digest(dict(deck=deck,k=k,S=S)))
def reject(fn):
    try:fn()
    except (AssertionError,KeyError,ValueError,IndexError,StopIteration):return
    raise AssertionError('Actual damaged artifact accepted')
def main():
    prep=read(OUT/'preparation.json');pre=read(OUT/'preflight.json');binding=read(OUT/'bindings.json');index=read(OUT/'index.json');assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preparation.json')==binding['preparation_sha256'] and sha(OUT/'preflight.json')==binding['preflight_sha256']
    for src,key in [(pre,'code'),(binding,'code')]:
        for f,h in src[key].items():assert sha(HERE/f)==h
    assert sha(ROOT/'experiments/low_rank_banks/core.py')==pre['events_kernel_sha256'];data=unpack(OUT/'preflight_data.json.gz');assert sha(OUT/'preflight_data.json.gz')==pre['data_sha256'];counter_proofs=0
    for degree,c in data['counter_circuits'].items():
        assert c['inputs']==list(range(2,int(degree)+2));covered=circuit(c['hard'],c['meta'],c['inputs'],[[1]]);assert covered==set(range(len(c['hard']))) and len(c['meta']['counters'])==1 and c['meta']['counters'][0]['inputs']==c['inputs'] and c['meta']['counters'][0]['output']==c['output'];counter_proofs+=1
    assert len(data['counter_cases'])==pre['counter_cases']==575;rng=random.Random(10720261103);tests=[(d,b) for d in range(9) for b in range(1<<d)]+[(d:=rng.randrange(9,83),rng.getrandbits(d)) for _ in range(64)]
    for case,(degree,bank) in zip(data['counter_cases'],tests):
        assert case['degree']==degree and int(case['input_bank'])==bank;c=data['counter_circuits'][str(degree)];values=assignment(c['hard'],case['assignment']);assert all(values[v]==bool(bank>>i&1) for i,v in enumerate(c['inputs']));result=sum(int(lv(v,values))<<i for i,v in enumerate(c['output']));assert result==case['expected_count']==bank.bit_count() and case['wrong_output_rejections']==len(c['output'])
    tiny_path=ROOT/'experiments/repeat_bank_sat/results/preflight.json';assert sha(tiny_path)==pre['N104_tiny_sha256'];tiny=read(tiny_path)['cases'];assert len(data['tiny'])==pre['tiny_optima']==64
    for entry,case in zip(data['tiny'],tiny):
        f=dict(hard=entry['hard'],soft=entry['soft'],meta=entry['meta']);formula(f,case['input']);r=entry['result'];assert r['status']=='NATIVE_OPTIMUM' and not r['interrupted'];witness(f,case['input'],r['assignment'],entry['witness'],r['native_cost']);minimum=min(len({z for _,__,z in physical(case['input'],[0]+list(bits))}) for bits in itertools.product([0,1],repeat=3));assert minimum==r['native_cost']==case['oracle_best']
    variable=lambda p,h:1+p*19+h;expectedphp=[[variable(p,h) for h in range(19)] for p in range(20)]+[[-variable(p,h),-variable(q,h)] for h in range(19) for p in range(20) for q in range(p+1,20)];assert data['deadline_php']==expectedphp;deadline=data['deadline_result'];assert deadline['status']=='UNKNOWN_INTERRUPTED' and deadline['interrupted'] and deadline['assignment'] is None and deadline['requested_wall']==.02
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';lengths=[len(read(corpus)['full'][n]) for n in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];assert sum(lengths)==1036 and lengths==prep['lengths'];sources=[candidate(j,lengths) for j in range(64)];eligibility=[]
    for s in sources:
        coverage=len({v for row in s['rows'] for v in row[:-10]});eligibility.append(dict(candidate=s['candidate'],generation_seed=s['generation_seed'],key_sha256=s['key_sha256'],rows_sha256=digest(s['rows']),coverage=coverage,eligible=coverage==83))
    assert eligibility==prep['eligibility'];selected=[s for s,e in zip(sources,eligibility) if e['eligible']][:4];assert [s['candidate'] for s in selected]==prep['selected'];source_map={};input_map={};physical_cells=0
    for i,s in enumerate(selected):
        mapping=list(range(83));random.Random(seed(f'rename|{i}')).shuffle(mapping)
        for kind in ['original','conjugate']:
            name=f'plant{i}_{kind}';folder=OUT/name;source=read(folder/'source.json');inp=read(folder/'input.json');expected=dict(s);order=[v for v in range(83) if v!=s['H']]
            if kind=='conjugate':expected.update(deck=[mapping[v] for v in s['deck']],H=mapping[s['H']],rows=[[mapping[v] for v in row] for row in s['rows']]);expected['key_sha256']=digest(dict(deck=expected['deck'],k=expected['k'],S=expected['S']));order=[mapping[v] for v in order]
            expected.update(kind=kind,selected_index=i,renaming=mapping if kind=='conjugate' else list(range(83)));assert source==expected and sha(folder/'source.json')==binding['sources'][name] and sha(folder/'input.json')==binding['inputs'][name];assert inp==dict(n=83,cap=26,H=source['H'],label_order=order,rows=[r[:-10] for r in source['rows']],wall=180)
            for row,word in zip(source['rows'],source['selectors']):
                d=list(source['deck'])
                for c,p in zip(row,word):assert d[p]==c and p in source['S'] and p!=source['k'];d.pop(p);d.insert(source['k'],c);physical_cells+=1
            source_map[name]=source;input_map[name]=inp
    fixed_formulas={};fixed_assignments={}
    for entry in pre['fixed']:
        name=entry['case'];folder=OUT/'fixed_truth'/name;assert sha(folder/'formula.json.gz')==entry['formula_sha256'] and sha(folder/'assignment.json.gz')==entry['assignment_sha256'];f=unpack(folder/'formula.json.gz');formula(f,input_map[name]);a=unpack(folder/'assignment.json.gz');values=assignment(f['hard'],a);bits=[int(values[v]) for v in f['meta']['bank']];assert bits==entry['bank'];source=source_map[name];left=set(source['deck'][:source['k']]);actualbits=[int(v in left) for v in input_map[name]['label_order']]
        if actualbits[0]:actualbits=[1-v for v in actualbits]
        assert bits==actualbits;records=physical(input_map[name],bits);support={z for _,__,z in records};enabled={int(r) for r,v in f['meta']['used'].items() if values[v]};assert support<=enabled and len(support)<=26;fixed_formulas[entry['formula_sha256']]=f;fixed_assignments[name]=a
    assert len(pre['fixed'])==4 and physical_cells==8288;summaries=[];formula_hashes=[]
    for name,h in index['result_hashes'].items():
        folder=OUT/name;assert sha(folder/'result.json')==h;r=read(folder/'result.json');assert all(sha(folder/f)==v for f,v in r['hashes'].items());result=r['result'];assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==240 and result==json.loads((folder/'stdout.txt').read_text());assert result['input_sha256']==sha(folder/'input.json') and all(sha(HERE/f)==v for f,v in result['code'].items()) and result['events_kernel_sha256']==pre['events_kernel_sha256'] and result['runtime']['pysat']=='1.9.dev17'
        fh=sha(folder/'formula.json.gz');assert fh==result['formula_sha256'] and sha(folder/'assignment.json.gz')==result['assignment_sha256'];formula_hashes.append(fh);f=fixed_formulas[fh] if fh in fixed_formulas else unpack(folder/'formula.json.gz');formula(f,input_map[name]);assert len(f['hard'])==result['hard_clauses'] and len(f['soft'])==result['soft_clauses']==164 and f['meta']['nv']==result['formula_variables'];assert [json.loads(line)['stage'] for line in (folder/'events.jsonl').read_text().splitlines()]==['BUILD_ENTER','COMPUTE_ENTER','COMPUTE_EXIT'];solved=result['solve'];assert solved['requested_wall']==180
        # This run has no returned optimum; its core-cost counter is not an exclusion.
        assert solved['status']=='UNKNOWN_INTERRUPTED' and solved['interrupted'] and result['witness'] is None and unpack(folder/'assignment.json.gz') is None and r['evaluation']==dict(gate=False,reason='NO_BANK_WITNESS')
        summaries.append(dict(case=name,status=solved['status'],reported_core_cost=solved['native_cost'],compute_seconds=solved['compute_wall'],solver_total_seconds=solved['total_solver_wall'],native_time=solved['native_time'],native_statistics=solved['native_statistics'],variables=result['formula_variables'],hard=result['hard_clauses'],soft=result['soft_clauses'],process_seconds=r['elapsed_seconds'],formula_sha256=fh))
    assert index['performed']==['plant0_original','plant0_conjugate'] and len(index['unrun'])==6 and not index['first_stage_passed'] and not index['all_sources_repeat_gate'] and index['actual_fits']==0 and not index['solution_claim'] and len(set(formula_hashes))==1
    for n in binding['negatives']:
        folder=OUT/'negatives'/n['kind'];assert n['exitcode']!=0 and not (folder/'events.jsonl').exists() and sha(folder/'input.json')==n['input_sha256'] and sha(folder/'stderr.txt')==n['stderr_sha256']
    # Actual native assignment with a changed gate output must fail CNF replay.
    entry=next(v for v in data['tiny'] if v['meta']['gates']);bad=list(entry['result']['assignment']);out=entry['meta']['gates'][0][3];idx=next(i for i,v in enumerate(bad) if abs(v)==out);bad[idx]*=-1;reject(lambda:assignment(entry['hard'],bad));w=copy.deepcopy(entry['witness']);w['bank'][0]=1;reject(lambda:witness(dict(hard=entry['hard'],soft=entry['soft'],meta=entry['meta']),tiny[entry['fixture']]['input'],entry['result']['assignment'],w,entry['result']['native_cost']));inp=copy.deepcopy(input_map['plant0_original']);inp['known_bank']=[0]*82
    def check_payload():assert set(inp)=={'n','cap','H','label_order','rows','wall'}
    reject(check_payload)
    audit=dict(status='PASS',checker_sha256=sha(__file__),index_sha256=sha(OUT/'index.json'),counter_circuit_proofs=counter_proofs,counter_cases=575,tiny_optima=64,complete_gate_adder_counter_cnf_replay=True,deadline_interrupt_checked=True,candidate_regenerations=64,physical_source_cells=physical_cells,fixed_bank_native_witnesses=4,damaged_artifacts_rejected=3,summaries=summaries,
        limitation='Independent compositional encoding/physical/tiny-optimum/witness checks, not a full-size native MaxSAT core/lower-bound or optimality proof. Both blind fits interrupted without model; no inference/family exclusion. Same-agent separate implementation.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
