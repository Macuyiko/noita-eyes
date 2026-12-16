"""Independent inverse ownership/physical positions and literal palette audit."""
import copy
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def seed(kind,i):return int.from_bytes(hashlib.sha256(f'N91|20261103|{kind}|{i}'.encode()).digest()[:8],'big')

def events(rows,n,H,order):
    result=[];where={b:i for i,b in enumerate(order)}
    for i,row in enumerate(rows):
        owners={b:b for b in range(n) if b!=H};center=H;history=[]
        for j,c in enumerate(row):
            assert c!=center
            token=next(b for b,v in owners.items() if v==c);owners[token]=center;center=c
            if token in history:
                previous=max(t for t,b in enumerate(history) if b==token)
                between=sorted({where[b] for b in history[previous+1:]})
                result.append((where[token],between,i,j))
            history.append(token)
    return result

def score(mask,ev):
    palettes=[set(),set()]
    for b,middle,_,__ in ev:
        selected=(mask>>b)&1;rank=1+sum(((mask>>v)&1)==selected for v in middle)
        palettes[0 if selected else 1].add(rank)
    return sum(map(len,palettes))

def physical(deck,k,rows):
    answer=[]
    for row in rows:
        positions={b:i for i,b in enumerate(deck)};ops=[]
        for c in row:
            p=positions[c];ops.append(p)
            positions={b:(k if b==c else q-1 if p<q<=k else q+1 if k<=q<p else q) for b,q in positions.items()}
        answer.append(ops)
    return answer

def payload(data,source,i):
    assert set(data)=={'rows','n','H','label_order','seed'}
    assert data['n']==83 and data['seed']==seed('search',i) and data['seed']!=source['plant_seed']
    assert data['rows']==[row[:-10] for row in source['rows']] and sum(map(len,data['rows']))==946
    assert data['H']==source['key']['deck'][source['key']['depth']]
    assert set(data['label_order'])==set(range(83))-{data['H']} and len(data['label_order'])==82

def state(mask,cost,ev):
    assert 0<=mask<1<<82 and mask&1==0 and score(mask,ev)==cost

def main():
    index=read(OUT/'index.json');bindings=read(OUT/'bindings.json');pre=read(OUT/'preflight.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preflight.json')==bindings['preflight_sha256']
    for f,h in bindings['code'].items():assert sha(HERE/f)==h
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'experiments/bank_tokens/tokens.py')==bindings['token_kernel_sha256']
    assert sha(ROOT/'data/corpus.json')==bindings['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=read(ROOT/'data/corpus.json')['full'];lengths=[len(corpus[n]) for n in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];assert sum(lengths)==1036
    assert len(pre['cases'])==64
    for c in pre['cases']:
        ev=events(c['rows'],5,c['H'],c['label_order']);costs=[]
        for mask in range(0,16,2):
            left=[b for j,b in enumerate(c['label_order']) if mask>>j&1];d=left+[c['H']]+[b for b in c['label_order'] if b not in left];q=physical(d,len(left),c['rows'])
            expected=len({q[i][j] for _,__,i,j in ev});assert score(mask,ev)==expected;costs.append(expected)
        assert costs==c['all8costs']
    reports={};records=[];state_checks=0;key_hashes={}
    for name,h in index['result_hashes'].items():
        i=int(name[5]);folder=OUT/name;assert sha(folder/'result.json')==h
        r=read(folder/'result.json');s=read(folder/'source.json');data=read(folder/'input.json');fit=r['fit'];payload(data,s,i)
        assert sha(folder/'source.json')==bindings['sources'][name] and sha(folder/'input.json')==bindings['inputs'][name]
        assert all(sha(folder/f)==v for f,v in r['hashes'].items()) and fit==json.loads((folder/'stdout.txt').read_text())
        assert fit['input_sha256']==sha(folder/'input.json') and all(sha(HERE/f)==v for f,v in fit['code_sha256'].items())
        assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==210 and fit['elapsed']<=180
        assert fit['status']=='COMPLETE_SCHEDULE' and fit['cost_calls']==160008 and fit['proposals']==160000 and not fit['global_optimum_claim']
        key=s['key'];assert sorted(key['deck'])==list(range(83)) and len(set(key['active']))==26 and key['depth'] not in key['active']
        assert list(map(len,s['rows']))==lengths and physical(key['deck'],key['depth'],s['rows'])==s['slots'] and all(v in key['active'] for row in s['slots'] for v in row)
        keyhash=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest();assert keyhash==s['key_sha256'];key_hashes[name]=keyhash
        ev=events(data['rows'],83,data['H'],data['label_order']);full=events(s['rows'],83,data['H'],data['label_order'])
        unique=sorted({(1<<b,sum(1<<v for v in middle),len(middle)) for b,middle,_,__ in ev})
        assert len(ev)==fit['events'] and len(unique)==fit['unique_events'] and hashlib.sha256(json.dumps(unique,separators=(',',':')).encode()).hexdigest()==fit['abstract_events_sha256']
        assert len(fit['initials'])==8 and len(fit['history'])==160
        for v in fit['initials']:state(int(v['bank']),v['cost'],ev);state_checks+=1
        prevcall=0;prevcost=10**9
        for v in fit['improvements']:
            state(int(v['bank']),v['cost'],ev);state_checks+=1
            assert prevcall<v['call']<=160008 and v['cost']<prevcost;prevcall=v['call'];prevcost=v['cost']
        assert fit['improvements'][-1]['bank']==fit['best_bank'] and fit['improvements'][-1]['cost']==fit['best_cost']
        for j,v in enumerate(fit['history']):
            restart=j//20;step=(j%20+1)*1000
            assert v['restart']==restart and v['step']==step and v['calls']==restart*20001+1+step
            state(int(v['bank']),v['cost'],ev);state(int(v['best']),v['best_cost'],ev);state_checks+=2
            best=[b for b in fit['improvements'] if b['call']<=v['calls']][-1]
            assert v['best']==best['bank'] and v['best_cost']==best['cost'] and v['cost']>=v['best_cost']
        bank=int(fit['best_bank']);left={b for j,b in enumerate(data['label_order']) if bank>>j&1};assert sorted(left)==fit['left']
        trueleft=set(key['deck'][:key['depth']]);other=set(range(83))-{data['H']}-trueleft;exact=left==trueleft or left==other
        truthmask=sum(1<<j for j,b in enumerate(data['label_order']) if b in trueleft)
        truecost=score(truthmask,ev);assert truecost<=26
        totals=[0,0];correct=[[0,0],[0,0]];k=len(left)
        for b,middle,row,col in full:
            side=bool(bank>>b&1);rank=1+sum(bool(bank>>v&1)==side for v in middle);p=k-rank if side else k+rank
            part=int(col>=len(data['rows'][row]));totals[part]+=1;want=s['slots'][row][col]
            for gauge in [0,1]:correct[gauge][part]+=int(p==(82-want if gauge else want))
        coverage=len({b for row in data['rows'] for b in row});evaluation=r['evaluation']
        assert evaluation['training_raw_coverage']==coverage and evaluation['exact_banks_mod_reflection']==exact and evaluation['bank_gate']==(exact and coverage==83)
        assert evaluation['repeated_prefix_cells']==totals[0] and evaluation['repeated_suffix_cells']==totals[1] and evaluation['repeated_correct_by_gauge']==correct
        records.append(dict(case=name,found_score=fit['best_cost'],truth_score_postfreeze=truecost,coverage=coverage,exact=exact,bank_gate=evaluation['bank_gate'],process_seconds=r['elapsed'],repeat_correct_by_gauge=correct,repeat_totals=totals))
        reports[name]=(r,s,data)
    assert len(reports)==8
    for i in range(4):
        a,s,d=reports[f'plant{i}_original'];b,t,e=reports[f'plant{i}_renamed'];perm=t['renaming']
        assert e['rows']==[[perm[c] for c in row] for row in d['rows']] and e['H']==perm[d['H']] and e['label_order']==[perm[c] for c in d['label_order']]
        for f in ['status','best_bank','best_cost','abstract_events_sha256','initials','improvements','history','cost_calls','proposals','accepts']:assert a['fit'][f]==b['fit'][f]
    assert index['controls_equivariant'] and not index['admission_gate'] and not index['all4_original_bank_gate'] and index['actual_fits']==0 and not index['solution_claim']
    r,s,data=reports['plant0_original']
    for what in ['suffix','secret']:
        bad=copy.deepcopy(data)
        if what=='suffix':bad['rows'][0].append(s['rows'][0][len(bad['rows'][0])])
        else:bad['initial_deck']=s['key']['deck']
        try:payload(bad,s,0)
        except AssertionError:pass
        else:raise AssertionError('bad payload admitted')
    try:state(int(r['fit']['best_bank']),r['fit']['best_cost']+1,events(data['rows'],83,data['H'],data['label_order']))
    except AssertionError:pass
    else:raise AssertionError('damaged score accepted')
    audit=dict(status='PASS',checker_sha256=sha(__file__),index_sha256=sha(OUT/'index.json'),tiny_physical_bank_costs=512,stored_state_cost_checks=state_checks,
        key_hashes=key_hashes,records=records,all4_gate=False,conjugation_controls=True,damaged_artifacts_rejected=3,
        limitation='Same-agent independent physical/objective/artifact audit; checks retained states not all rejected proposals/global optimality. GivenH/bank-only and all first-event/order/letter recovery absent.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps({k:v for k,v in audit.items() if k!='key_hashes'}))
if __name__=='__main__':main()
