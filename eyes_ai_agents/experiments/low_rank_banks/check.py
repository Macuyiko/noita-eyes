"""Independent count-certificate and literal physical-bank audit."""
import copy
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import random
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';LOW=[-4,-3,-2,-1,1,2,3,4]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N106|20261103|'+s).encode()).digest()[:8],'big')
def events(rows,n,H,order):
    out=[]
    for i,row in enumerate(rows):
        owners={j:v for j,v in enumerate(order)};top=H;last={}
        for j,c in enumerate(row):
            assert c!=top;t=next(t for t,v in owners.items() if v==c)
            if t in last:
                others={v for v,when in last.items() if when>last[t]};out.append((1<<t,sum(1<<v for v in others),len(others),i,j))
            owners[t]=top;top=c;last[t]=j
    return out,sorted({e[:3] for e in out})
def physical(rows,n,H,order,bank):
    assert 0<=bank<1<<(n-1) and not bank&1;left=[v for i,v in enumerate(order) if bank>>i&1];right=[v for i,v in enumerate(order) if not bank>>i&1];initial=left[::-1]+[H]+right;k=len(left);out=[]
    for i,row in enumerate(rows):
        d=list(initial);owners={j:v for j,v in enumerate(order)};top=H;seen=set()
        for j,c in enumerate(row):
            assert c!=top;t=next(t for t,v in owners.items() if v==c);p=d.index(c);d.pop(p);d.insert(k,c)
            if t in seen:out.append((i,j,p-k))
            owners[t]=top;top=c;seen.add(t)
    return out
def pairs(event,known,ones,allowed):
    bit,D,d=event;lo=(D&ones).bit_count();u=(D&~known).bit_count();anchors=[int(bool(ones&bit))] if known&bit else [0,1];permitted=[]
    for anchor in anchors:
        for count in range(lo,lo+u+1):
            z=-1-count if anchor else 1+d-count
            if z in allowed:permitted.append((anchor,count))
    return permitted,lo,u
def certificate(unique,n,allowed,p):
    known=1;ones=0;conflict=False
    for index,step in enumerate(p['steps']):
        assert int(step['known'])==known and int(step['ones'])==ones;event=unique[step['constraint']];possible,lo,u=pairs(event,known,ones,allowed)
        if step['kind']=='conflict':assert not possible and index==len(p['steps'])-1;conflict=True;break
        assert possible;mask=int(step['mask']);value=step['value'];assert value in [0,1] and mask and mask&known==0
        if step['kind']=='anchor':assert mask==event[0] and all(a==value for a,c in possible)
        else:assert step['kind']=='between' and mask==event[1]&~known and all(c==lo+(u if value else 0) for a,c in possible)
        known|=mask
        if value:ones|=mask
    assert known==int(p['known']) and ones==int(p['ones']) and known<1<<(n-1) and ones&~known==0
    assert p['status']==('CONFLICT' if conflict else 'FIXED_POINT') and 1<=p['passes']<=n
    if not conflict:
        for event in unique:
            possible,lo,u=pairs(event,known,ones,allowed);assert possible
            if not known&event[0]:assert {a for a,c in possible}=={0,1}
            if u:assert not all(c==lo for a,c in possible) and not all(c==lo+u for a,c in possible)
    return known,ones
def completions(rows,n,H,order,known,ones,allowed,cap,pattern=None):
    remaining=[i for i in range(n-1) if not known>>i&1];assert len(remaining)<=12;accepted=[]
    for word in itertools.product([0,1],repeat=len(remaining)):
        bank=ones|sum(v<<i for i,v in zip(remaining,word));support={z for _,__,z in physical(rows,n,H,order,bank)}
        if not support<=allowed or len(support)>cap:continue
        if pattern is not None and sum(1<<i for i,v in enumerate(LOW) if v in support)!=pattern:continue
        accepted.append(dict(bank=str(bank),support=sorted(support),cost=len(support)))
    return sorted(accepted,key=lambda v:int(v['bank']))
def candidate(j,lengths):
    s=seed(f'candidate|{j}');rng=random.Random(s);deck=list(range(83));rng.shuffle(deck);k=rng.randrange(20,42);S=sorted([0,82]+rng.sample([v for v in range(1,82) if v!=k],24));rows=[];words=[]
    for length in lengths:
        d=list(deck);row=[];word=[]
        for _ in range(length):p=rng.choice(S);c=d.pop(p);d.insert(k,c);row.append(c);word.append(p)
        rows.append(row);words.append(word)
    return dict(candidate=j,generation_seed=s,deck=deck,k=k,S=S,H=deck[k],rows=rows,selectors=words,key_sha256=digest(dict(deck=deck,k=k,S=S)))
def payload(data,source,order):assert data==dict(n=83,cap=26,H=source['H'],label_order=order,rows=[r[:-10] for r in source['rows']],wall=120)
def check_bank(rows,n,H,order,bank,allowed):assert all(z in allowed for _,__,z in physical(rows,n,H,order,bank))
def reject(fn):
    try:fn()
    except (AssertionError,IndexError,KeyError,ValueError,StopIteration):return
    raise AssertionError('Damaged artifact accepted')
def main():
    pre=read(OUT/'preflight.json');oracle=read(OUT/'oracle.json');prep=read(OUT/'preparation.json');binding=read(OUT/'bindings.json');index=read(OUT/'index.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'];assert sha(OUT/'preflight.json')==binding['preflight_sha256'] and sha(OUT/'oracle.json')==binding['oracle_sha256'] and sha(OUT/'preparation.json')==binding['preparation_sha256']
    for src,key in [(binding,'code'),(pre,'code')]:
        for f,h in src[key].items():assert sha(HERE/f)==h
    oldtiny=ROOT/'experiments/repeat_bank_sat/results/preflight.json';assert sha(oldtiny)==pre['N104_tiny_sha256'] and sha(OUT/'tiny.json.gz')==pre['tiny_sha256'];fixtures=read(oldtiny)['cases'];tiny=json.loads(gzip.decompress((OUT/'tiny.json.gz').read_bytes()));assert len(tiny)==pre['conditions']==4096
    tinycache={};tinyconflicts=0
    for case in tiny:
        fi=case['fixture'];d=fixtures[fi]['input'];pattern=case['pattern'];allowed={v for i,v in enumerate(LOW) if pattern>>i&1}
        if fi not in tinycache:
            _,unique=events(d['rows'],5,d['H'],d['label_order']);supports={bank:{z for _,__,z in physical(d['rows'],5,d['H'],d['label_order'],bank)} for bank in range(0,16,2)};tinycache[fi]=(unique,supports)
        unique,supports=tinycache[fi];known,ones=certificate(unique,5,allowed,case['propagation']);expected=[str(bank) for bank,s in supports.items() if s<=allowed];assert expected==case['compatible_banks']
        if case['propagation']['status']=='CONFLICT':assert not expected;tinyconflicts+=1
        else:
            assert all(int(bank)&known==ones for bank in expected);actual=completions(d['rows'],5,d['H'],d['label_order'],known,ones,allowed,8);assert [v['bank'] for v in actual]==expected
    assert set(tinycache)==set(range(8))|set(range(32,40)) and {(c['fixture'],c['pattern']) for c in tiny}==set(itertools.product(sorted(tinycache),range(256)))
    giftpath=ROOT/'experiments/bank_information/results/preparation.json';assert sha(giftpath)==oracle['N105_preparation_sha256'];gifts=read(giftpath)['oracle_values'];proved=[];oracle_unknown=[]
    for r in oracle['records']:
        name=r['source'];folder=ROOT/'experiments/repeat_bank_sat/results'/name;data=read(folder/'input.json');source=read(folder/'source.json');assert sha(folder/'input.json')==r['input_sha256'] and r['palette']==gifts[name]['palette'];_,unique=events(data['rows'],83,data['H'],data['label_order']);known,ones=certificate(unique,83,set(r['palette']),r['propagation']);assert 82-known.bit_count()==r['unknown']
        if r['unknown']<=12:
            actual=completions(data['rows'],83,data['H'],data['label_order'],known,ones,set(r['palette']),26);assert sorted(r['accepted'],key=lambda v:int(v['bank']))==actual and r['evaluated']==1<<r['unknown'] and r['status']=='EXHAUSTIVE_ORACLE_COMPATIBILITY'
            if len(actual)==1:
                left=set(source['deck'][:source['k']]);bank=sum(1<<i for i,v in enumerate(data['label_order']) if v in left)
                if bank&1:bank^=(1<<82)-1
                assert str(bank)==actual[0]['bank'];proved.append(name)
        else:assert r['accepted'] is None and r['evaluated']==0 and r['status']=='UNKNOWN_UNEXPLORED';oracle_unknown.append(name)
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';data=read(corpus)['full'];lengths=[len(data[n]) for n in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];assert sum(lengths)==1036 and lengths==prep['lengths'];sources=[candidate(j,lengths) for j in range(64)];eligibility=[]
    for s in sources:
        coverage=len({v for row in s['rows'] for v in row[:-10]});eligibility.append(dict(candidate=s['candidate'],generation_seed=s['generation_seed'],key_sha256=s['key_sha256'],rows_sha256=digest(s['rows']),coverage=coverage,eligible=coverage==83))
    assert eligibility==prep['eligibility'];selected=[s for s,e in zip(sources,eligibility) if e['eligible']][:4];assert [s['candidate'] for s in selected]==prep['selected'];source_map={};input_map={};physical_cells=0
    for i,s in enumerate(selected):
        permutation=list(range(83));random.Random(seed(f'rename|{i}')).shuffle(permutation)
        for kind in ['original','conjugate']:
            name=f'plant{i}_{kind}';folder=OUT/name;source=read(folder/'source.json');inp=read(folder/'input.json');expected=dict(s);order=[v for v in range(83) if v!=s['H']]
            if kind=='conjugate':expected.update(deck=[permutation[v] for v in s['deck']],H=permutation[s['H']],rows=[[permutation[v] for v in row] for row in s['rows']]);expected['key_sha256']=digest(dict(deck=expected['deck'],k=expected['k'],S=expected['S']));order=[permutation[v] for v in order]
            expected.update(kind=kind,selected_index=i,renaming=permutation if kind=='conjugate' else list(range(83)));assert source==expected and sha(folder/'source.json')==binding['sources'][name] and sha(folder/'input.json')==binding['inputs'][name];payload(inp,source,order)
            for row,word in zip(source['rows'],source['selectors']):
                d=list(source['deck'])
                for c,p in zip(row,word):assert d[p]==c;d.pop(p);d.insert(source['k'],c);physical_cells+=1
            source_map[name]=source;input_map[name]=inp
    summaries=[];fits={}
    for name,h in index['result_hashes'].items():
        folder=OUT/name;assert sha(folder/'result.json')==h;r=read(folder/'result.json');assert all(sha(folder/f)==v for f,v in r['hashes'].items());fit=r['result'];assert fit==json.loads((folder/'stdout.txt').read_text()) and fit['input_sha256']==sha(folder/'input.json') and all(sha(HERE/f)==v for f,v in fit['code'].items());assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==150;assert [json.loads(line)['stage'] for line in (folder/'events.jsonl').read_text().splitlines()]==['FIT_ENTER','FIT_EXIT']
        inp=input_map[name];records,unique=events(inp['rows'],83,inp['H'],inp['label_order']);accepted=[];evaluated=0;counts={};assert [b['pattern'] for b in fit['branches']]+fit['unrun_patterns']==list(range(256))
        for branch in fit['branches']:
            pattern=branch['pattern'];allowed={v for v in range(-82,83) if v and (abs(v)>4 or pattern>>LOW.index(v)&1)};known,ones=certificate(unique,83,allowed,branch['propagation']);u=82-known.bit_count();assert u==branch['unknown'];counts[branch['status']]=counts.get(branch['status'],0)+1
            if branch['propagation']['status']=='CONFLICT':assert branch['status']=='CONFLICT_CERTIFICATE' and not branch['accepted'] and branch['evaluated']==0
            elif u>12:assert branch['status']=='UNKNOWN_UNEXPLORED' and not branch['accepted'] and branch['evaluated']==0
            else:
                actual=completions(inp['rows'],83,inp['H'],inp['label_order'],known,ones,allowed,26,pattern);assert sorted(branch['accepted'],key=lambda v:int(v['bank']))==actual and branch['status']=='EXHAUSTED_SMALL_REMAINDER' and branch['evaluated']==1<<u;accepted.extend(dict(v,pattern=pattern) for v in actual)
            evaluated+=branch['evaluated']
        assert evaluated==fit['total_bank_evaluations']<=1048576 and len(accepted)==fit['compatible_bank_count'] and fit['unknown_branch_count']==counts.get('UNKNOWN_UNEXPLORED',0);best=min(accepted,key=lambda v:(v['cost'],int(v['bank']),v['pattern'])) if accepted else None;assert fit['selected']==best and not fit['global_minimum_claim']
        # Current result has no completion leaf; do not promote unresolved branches.
        assert best is None and fit['status']=='UNKNOWN_NO_CANDIDATE' and fit['bank_sha256'] is None and fit['prefix_ranks'] is None and r['evaluation']==dict(gate=False,reason='NO_BANK_WITNESS')
        fits[name]=fit;summaries.append(dict(case=name,branch_counts=counts,bank_evaluations=evaluated,unrun_patterns=len(fit['unrun_patterns']),fit_seconds=fit['seconds'],process_seconds=r['elapsed_seconds']))
    assert index['performed']==['plant0_original','plant0_conjugate'] and len(index['unrun'])==6 and not index['first_stage_passed'] and not index['all_sources_repeat_gate'] and index['actual_fits']==0 and not index['solution_claim'];a=copy.deepcopy(fits['plant0_original']);b=copy.deepcopy(fits['plant0_conjugate'])
    for f in [a,b]:
        for key in ['seconds','input_sha256']:f.pop(key)
    assert a==b
    for n in binding['negatives']:
        folder=OUT/'negatives'/n['kind'];assert n['exitcode']!=0 and not (folder/'events.jsonl').exists() and sha(folder/'input.json')==n['input_sha256'] and sha(folder/'stderr.txt')==n['stderr_sha256']
    r=next(v for v in oracle['records'] if v['accepted'] and len(v['accepted'])==1);folder=ROOT/'experiments/repeat_bank_sat/results'/r['source'];inp=read(folder/'input.json');_,unique=events(inp['rows'],83,inp['H'],inp['label_order']);bad=copy.deepcopy(r['propagation']);step=next(v for v in bad['steps'] if v['kind']!='conflict');step['value']=1-step['value'];reject(lambda:certificate(unique,83,set(r['palette']),bad));bank=int(r['accepted'][0]['bank'])^2;reject(lambda:check_bank(inp['rows'],83,inp['H'],inp['label_order'],bank,set(r['palette'])));inp=copy.deepcopy(input_map['plant0_original']);inp['palette']=[1];reject(lambda:payload(inp,source_map['plant0_original'],input_map['plant0_original']['label_order']))
    audit=dict(status='PASS',checker_sha256=sha(__file__),index_sha256=sha(OUT/'index.json'),tiny_conditions=4096,tiny_conflict_certificates=tinyconflicts,independently_unique_given_oracle=proved,oracle_unexpanded=oracle_unknown,candidate_regenerations=64,physical_source_cells=physical_cells,damaged_artifacts_rejected=3,summaries=summaries,limitation='Exact conditional propagation/finite-completion certificates only. Fresh blind first pair unresolved, sixunrun. Oracle uniqueness proves three saved given-palette cases only, not Noita mechanism/key/plaintext or broad exclusion.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
