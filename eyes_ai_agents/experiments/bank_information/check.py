"""Literal physical/inverse-ownership audit; imports neither solver nor producer."""
import copy
import hashlib
import itertools
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';PRIOR=ROOT/'experiments/repeat_bank_sat/results'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def trace(rows,n,H,order,bits):
    assert len(bits)==n-1 and bits[0]==0 and set(bits)<={0,1};left=[v for v,b in zip(order,bits) if b];right=[v for v,b in zip(order,bits) if not b];initial=left[::-1]+[H]+right;k=len(left);out=[]
    for i,row in enumerate(rows):
        d=list(initial);owners={v:v for v in order};top=H;last={}
        for j,c in enumerate(row):
            assert c!=top;token=next(v for v,w in owners.items() if w==c);p=d.index(c);z=p-k;d.pop(p);d.insert(k,c)
            if token in last:
                between={v for v,when in last.items() if when>last[token]};side=bits[order.index(token)];assert z==(-1 if side else 1)*(1+sum(bits[order.index(v)]==side for v in between));out.append(dict(row=i,pos=j,rank=z))
            owners[token]=top;top=c;last[token]=j
    return out
def compatible(data,bits):
    records=trace(data['rows'],data['n'],data['H'],data['label_order'],bits);support={e['rank'] for e in records}
    return len(support)<=data['cap'] and ('left_count' not in data or sum(bits)==data['left_count']) and ('palette' not in data or support<=set(data['palette']))
def witness(data,w,blocked=None):
    bits=w['bank'];assert digest(bits)==w['bank_sha256'] and compatible(data,bits)
    if blocked is not None:assert bits!=blocked
    ranks=[e['rank'] for e in trace(data['rows'],data['n'],data['H'],data['label_order'],bits)];assert ranks==w['prefix_ranks'] and sorted(set(ranks))==w['prefix_support'];enabled=w['enabled_ranks'];assert set(ranks)<=set(enabled) and len(enabled)==len(set(enabled))<=data['cap'] and all(0<abs(v)<data['n'] for v in enabled)
    if 'palette' in data:assert enabled==data['palette']
def payload(data,base,arm,gift):
    expected=dict(base,wall=60,arm=arm)
    if arm in ['D','DP']:expected['left_count']=gift['left_count']
    if arm in ['P','DP']:expected['palette']=gift['palette']
    assert data==expected and sum(map(len,data['rows']))==946
def evaluation(result,data,source):
    if not result['witness']:return dict(gate=False,reason='NO_BANK_WITNESS')
    witness(data,result['witness']);bits=result['witness']['bank'];records=trace(source['rows'],83,data['H'],data['label_order'],bits);prefix=[e for e in records if e['pos']<len(source['rows'][e['row']])-10];suffix=[e for e in records if e['pos']>=len(source['rows'][e['row']])-10]
    def correct(part,sign):return sum(sign*e['rank']==source['selectors'][e['row']][e['pos']]-source['k'] for e in part)
    sign=max([1,-1],key=lambda s:correct(prefix,s));a=correct(prefix,sign);b=correct(suffix,sign);support={e['rank'] for e in prefix};inside=sum(e['rank'] in support for e in suffix);left=set(source['deck'][:source['k']]);agreement=sum((bit if sign==1 else 1-bit)==int(v in left) for bit,v in zip(bits,data['label_order']))
    return dict(gate=a>=.95*len(prefix) and b>=.9*len(suffix) and inside>=.9*len(suffix),prefix_correct=a,prefix_total=len(prefix),suffix_correct=b,suffix_total=len(suffix),suffix_support=inside,bank_agreement=agreement,bank_total=82,reflection=sign,first_events_forecast=False)
def reject(fn):
    try:fn()
    except (AssertionError,KeyError,IndexError,ValueError,StopIteration):return
    raise AssertionError('Damaged artifact accepted')
def main():
    prep=read(OUT/'preparation.json');pre=read(OUT/'preflight.json');binding=read(OUT/'bindings.json');index=read(OUT/'index.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preparation.json')==binding['preparation_sha256'] and sha(OUT/'preflight.json')==binding['preflight_sha256']
    assert sha(PRIOR/'index.json')==prep['N104_index_sha256'] and sha(PRIOR/'audit.json')==prep['N104_audit_sha256'] and sha(PRIOR/'preflight.json')==pre['N104_preflight_sha256']
    assert sha(HERE/'run.py')==prep['script_sha256']==pre['script_sha256'] and sha(ROOT/'experiments/repeat_bank_sat/model.py')==prep['kernel_sha256']==pre['kernel_sha256'] and sha(HERE/'PROTOCOL.md')==prep['protocol_sha256']
    for f,h in binding['code'].items():assert sha(HERE/f)==h
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,read(corpus)['full'].values()))==1036
    sources={};baseinputs={};gifts={};truthbanks={};physical=0
    for name,h in prep['source_sha256'].items():
        folder=PRIOR/name;assert sha(folder/'source.json')==h and sha(folder/'input.json')==prep['original_input_sha256'][name];source=read(folder/'source.json');base=read(folder/'input.json');left=set(source['deck'][:source['k']]);bits=[int(v in left) for v in base['label_order']];sign=-1 if bits[0] else 1
        if sign==-1:bits=[1-v for v in bits]
        records=trace(base['rows'],83,base['H'],base['label_order'],bits);palette=sorted({sign*(source['selectors'][e['row']][e['pos']]-source['k']) for e in records});gift=dict(left_count=sum(bits),palette=palette,gauge=sign);assert gift==prep['oracle_values'][name] and sorted({e['rank'] for e in records})==palette
        for row,word in zip(source['rows'],source['selectors']):
            d=list(source['deck'])
            for c,p in zip(row,word):assert d[p]==c and p in source['S'] and p!=source['k'];d.pop(p);d.insert(source['k'],c);physical+=1
        assert digest(dict(deck=source['deck'],k=source['k'],S=source['S']))==source['key_sha256'];sources[name]=source;baseinputs[name]=base;gifts[name]=gift;truthbanks[name]=bits
    assert physical==8288 and len(sources)==8
    for job in prep['jobs']:
        arm,name=job.split('/');data=read(OUT/job/'input.json');assert sha(OUT/job/'input.json')==binding['inputs'][job];payload(data,baseinputs[name],arm,gifts[name]);assert compatible(data,truthbanks[name])
    assert len(pre['cases'])==192;oldcases=read(PRIOR/'preflight.json')['cases'];tinycounts={'satisfiable':0,'infeasible':0};alternative_count=0
    for case in pre['cases']:
        i=case['fixture'];arm=case['arm'];base=oldcases[i]['input'];allbits=[[0]+list(t) for t in itertools.product([0,1],repeat=3)];base_solutions=[bits for bits in allbits if compatible(base,bits)];anchor=base_solutions[0] if base_solutions else [0]*4;count=sum(anchor);palette=sorted({e['rank'] for e in trace(base['rows'],5,base['H'],base['label_order'],anchor)})[:base['cap']]
        if i%2:count=(count+1)%5;palette=[1]
        expected_input=dict(base,arm=arm)
        if arm in ['D','DP']:expected_input['left_count']=count
        if arm in ['P','DP']:expected_input['palette']=palette
        data=case['input'];assert data==expected_input;expected=[bits for bits in allbits if compatible(data,bits)];assert expected==case['expected'];r=case['result'];assert bool(r['witness'])==bool(expected)
        if r['witness']:
            tinycounts['satisfiable']+=1;witness(data,r['witness']);assert r['witness']['bank'] in expected;alt=case['alternative'];assert alt['blocked_sha256']==digest(r['witness']['bank']) and bool(alt['witness'])==any(bits!=r['witness']['bank'] for bits in expected)
            if alt['witness']:witness(data,alt['witness'],r['witness']['bank']);alternative_count+=1
            else:assert alt['status']=='INFEASIBLE'
        else:tinycounts['infeasible']+=1;assert r['status']=='INFEASIBLE' and case['alternative'] is None
    summaries=[];proto={}
    for job,h in index['result_hashes'].items():
        arm,name=job.split('/');folder=OUT/job;assert sha(folder/'result.json')==h;r=read(folder/'result.json');assert all(sha(folder/f)==v for f,v in r['hashes'].items());data=read(folder/'input.json');result=r['result'];assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==100
        lines=(folder/'stdout.txt').read_text().splitlines();assert len(lines)==2 and json.loads(lines[1])==result and json.loads(lines[0])['primary_frozen']==result['primary'];assert result['input_sha256']==sha(folder/'input.json') and result['script_sha256']==sha(HERE/'run.py') and result['kernel_sha256']==prep['kernel_sha256'] and result['tokens_sha256']==sha(ROOT/'experiments/bank_tokens/tokens.py') and result['runtime']['ortools']=='9.15.6755'
        p=result['primary'];alt=result['alternative'];assert p['status'] in ['OPTIMAL','FEASIBLE','UNKNOWN'] and p['blocked_sha256'] is None
        stages=['PRIMARY_ENTER','PRIMARY_EXIT']
        if p['witness']:
            witness(data,p['witness']);assert alt and alt['blocked_sha256']==digest(p['witness']['bank']);stages+=['ALTERNATIVE_ENTER','ALTERNATIVE_EXIT']
            if alt['witness']:witness(data,alt['witness'],p['witness']['bank'])
            elif alt['status']=='INFEASIBLE':assert truthbanks[name]==p['witness']['bank'],'Known truth is an alternative, contradicts native uniqueness'
            else:assert alt['status']=='UNKNOWN'
        else:assert alt is None
        for solution,limit in [(p,60)]+([(alt,10)] if alt else []):
            assert f'max_time_in_seconds: {limit}' in solution['native_parameters'] and 'num_search_workers: 1' in solution['native_parameters'] and 'max_deterministic_time: inf' in solution['native_parameters']
        assert [json.loads(line)['stage'] for line in (folder/'events.jsonl').read_text().splitlines()]==stages
        e=evaluation(p,data,sources[name]);ae=evaluation(alt,data,sources[name]) if alt else None;assert e==r['evaluation'] and ae==r['alternative_evaluation'];proto[job]=p['proto_sha256'];summaries.append(dict(case=job,status=p['status'],primary_wall=p['wall'],primary_deterministic=p['deterministic'],primary_branches=p['branches'],primary_conflicts=p['conflicts'],source_variables=p['source_variables'],source_constraints=p['source_constraints'],key_sha256=p['witness']['bank_sha256'] if p['witness'] else None,evaluation=e,alternative_status=alt['status'] if alt else None,alternative_wall=alt['wall'] if alt else None,alternative_evaluation=ae,process_seconds=r['elapsed_seconds']))
    first=[r for r in summaries if 'plant0_' in r['case']];continuing=any(r['key_sha256'] for r in first);assert len(first)==6 and continuing==index['continued_after_first'] and len(summaries)==(24 if continuing else 6);assert set(index['performed'])==set(index['result_hashes']) and set(index['unrun'])==set(prep['jobs'])-set(index['performed'])
    for arm in ['D','P','DP']:
        for i in range(4):
            a=f'{arm}/plant{i}_original';b=f'{arm}/plant{i}_conjugate'
            if a in proto and b in proto:assert proto[a]==proto[b]
    for n in binding['negatives']:
        folder=OUT/'negatives'/n['kind'];assert n['exitcode']!=0 and not (folder/'events.jsonl').exists() and sha(folder/'input.json')==n['input_sha256'] and sha(folder/'stderr.txt')==n['stderr_sha256']
    success=next(c for c in pre['cases'] if c['result']['witness']);bad=copy.deepcopy(success['result']['witness']);bad['bank'][0]=1;reject(lambda:witness(success['input'],bad));bad=copy.deepcopy(success['result']['witness']);bad['prefix_support'].append(0);reject(lambda:witness(success['input'],bad));base=baseinputs['plant0_original'];data=read(OUT/'P/plant0_original/input.json');bad=copy.deepcopy(data);bad['known_bank']=[0]*82;reject(lambda:payload(bad,base,'P',gifts['plant0_original']))
    assert index['actual_fits']==0 and index['privileged_oracle_diagnostic'] and not index['blind_recovery_claim'] and not index['solution_claim']
    audit=dict(status='PASS',checker_sha256=sha(__file__),index_sha256=sha(OUT/'index.json'),tiny_conditions=192,tiny_counts=tinycounts,tiny_alternative_witnesses=alternative_count,physical_source_cells=physical,damaged_artifacts_rejected=3,summaries=summaries,limitation='Explicit oracle-aided retrospective diagnostic. Given-H/depth/prefix-rank-set information, not unknown-key or language recovery. Native full-size INFEASIBLE uniqueness not independently proved. Same-agent separate literal implementation.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps({k:v for k,v in audit.items() if k!='summaries'}));print(json.dumps({arm:[dict(case=r['case'],status=r['status'],gate=r['evaluation']['gate'],alternative=r['alternative_status'],prefix=r['evaluation'].get('prefix_correct'),suffix=r['evaluation'].get('suffix_correct'),bank=r['evaluation'].get('bank_agreement'),wall=r['primary_wall']) for r in summaries if r['case'].startswith(arm+'/')] for arm in ['D','P','DP']}))
if __name__=='__main__':main()
