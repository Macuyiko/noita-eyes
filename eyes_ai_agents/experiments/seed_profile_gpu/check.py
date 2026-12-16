"""Independent artifact/physical-deck/Counter-equivalent score audit.

Does not import producer numerical.py, gpu.py, run.py or source generator.
Not a replay of all full-size rejected proposals or proof of global optimality.
"""
import copy,hashlib,json,math,time
from collections import Counter
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def initial(seed,orientation):
    state=seed;remaining=list(range(83));result=[]
    for size in range(83,0,-1):
        state=state*16807%2147483647;index=math.floor(size*(state*4.656612875e-10))
        result.append(remaining[index]);remaining[index]=remaining[-1];remaining.pop()
    return result[::1 if orientation==0 else -1]
def literal(rows,order):
    decoded=[]
    for row in rows:
        deck=list(order);out=[]
        for card in row:
            i=deck.index(card);assert i>0;out.append(i-1)
            deck=[deck[i]]+deck[:i]+deck[i+1:]
        decoded.append(out)
    return decoded
def score(rows,quad,p):
    a=len(p);counts=Counter(v for row in rows for v in row);n=sum(counts.values())
    gram=sum(float(quad[sum(row[j+i]*a**(3-i) for i in range(4))]) for row in rows for j in range(len(row)-3))
    return gram-sum(k*math.log(k/(n*p[c])) for c,k in counts.items())
def profiles(table,maps,lengths,quad,p):
    a=len(p);n=table.shape[1];starts=[];base=0
    for length in lengths:starts.extend(range(base,base+length-3));base+=length
    starts=np.array(starts);result=[];power=np.array([a**3,a**2,a,1])
    for lo in range(0,len(table),256):
        q=table[lo:lo+256];keys=maps[lo:lo+256];batch=len(q)
        text=keys[np.arange(batch)[:,None],q].astype(np.int64)
        grams=np.stack([text[:,starts+i] for i in range(4)],axis=2);codes=grams@power
        hist=np.bincount((text+np.arange(batch)[:,None]*a).ravel(),minlength=batch*a).reshape(batch,a)
        present=hist>0;term=np.zeros_like(hist,dtype=np.float64)
        expected=n*np.broadcast_to(p,hist.shape);term[present]=hist[present]*np.log(hist[present]/expected[present])
        result.append(quad[codes].sum(axis=1)-term.sum(axis=1))
    return np.concatenate(result)

def bound_summary(result,payload,source,cuts,model,refinement,alphabet):
    """Shared audit path for genuine and deliberately damaged summaries."""
    assert payload['raw_prefixes']==[row[:c] for row,c in zip(source['raw_rows'],cuts)]
    sel=result['fit']['selected'];winner=sel['refinement_row']
    assert sel['candidate_index']==int(refinement['candidate_indices'][winner])
    assert sel['mapping']==refinement['maps'][winner].tolist()
    lookup={c:i for i,c in enumerate(alphabet)}
    decoded=[[lookup[c] for c in row] for row in result['evaluation']['frozen_body_text'].values()]
    suffix=score([row[c:] for row,c in zip(decoded,cuts)],model['quad_scores'],model['unigrams'])
    assert abs(suffix-result['evaluation']['suffix_score']['total'])<1e-6

def audit_candidate(folder,metadata,prep,counters):
    r=read(folder/'result.json');inp=read(folder/'input.json');src=read(folder/'source.json');fit=r['fit']
    assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['elapsed_seconds']<1500
    assert fit['status']=='HEURISTIC_CANDIDATE' and fit['seconds']<1200
    assert fit['input_sha256']==sha(folder/'input.json') and inp==read(folder/'input.json')
    for f,h in r['hashes'].items():assert sha(folder/f)==h
    for f,h in fit['code'].items():assert sha(HERE/f)==h
    model=np.load(inp['model_npz'],allow_pickle=False);quad,p=model['quad_scores'],model['unigrams']
    assert sha(inp['model_npz'])==fit['model_npz_sha256']==metadata['npz_sha256']
    assert sha(inp['positions_npy'])==fit['positions_sha256']==inp['positions_sha256']
    raw=src['raw_rows'];cuts=prep['training_body_cuts'];lengths=prep['lengths'];prefix=[row[:cut] for row,cut in zip(raw,cuts)]
    assert inp['raw_prefixes']==prefix and sum(map(len,src['raw_full_rows']))==1036
    assert [len(row) for row in raw]==lengths
    assert src['raw_full_rows']==[[h]+row for h,row in zip(src['headers'],raw)]
    if src.get('raw_kind')=='actual':
        corpus=read(ROOT/'data/corpus.json');assert src['raw_full_rows']==[corpus['full'][n] for n in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']]
    if src.get('raw_kind')=='global_pinned_renaming':
        report=ROOT/'experiments/factoradic_walk/results/report.json';assert sha(report)==prep['N98_report_sha256']
        controls=read(report)['controls'];control=next(c for c in controls if c['index']==src['control_index']);assert src['raw_full_rows']==control['rows']
    ids=np.load(folder/'valid_candidate_indices.npy',allow_pickle=False);table=np.load(folder/'rank_table.npy',allow_pickle=False)
    assert table.shape==(len(ids),679) and len(ids)==fit['valid_candidates'] and table.max()<82
    assert np.array_equal(ids,np.sort(np.unique(ids)))
    assert len(fit['records'])==3
    for number,record in enumerate(fit['records']):
        assert sha(folder/record['path'])==record['sha256']
        assert record['steps']==(50000 if number<2 else 250000)
        assert record['rows']==(len(ids) if number<2 else 2048)
        archive=np.load(folder/record['path'],allow_pickle=False)
        assert np.all(archive['accepted']<=record['steps']) and int(archive['accepted'].sum())==record['accepted']
    # Opening-rank0 exclusions are determined independently from physical decks.
    pos=np.load(inp['positions_npy'],allow_pickle=False);seenfirst={row[0] for row in prefix}
    expected=[]
    for seedindex in range(65535):
        for orientation in (0,1):
            top=int(np.flatnonzero(pos[seedindex]==(82 if orientation else 0))[0])
            if top not in seenfirst:expected.append(2*seedindex+orientation)
    assert np.array_equal(ids,expected)
    probes=np.unique(np.r_[np.linspace(0,len(ids)-1,128,dtype=int),np.searchsorted(ids,fit['selected']['candidate_index'])])
    for ix in probes:
        qi=int(ids[ix]);codes=literal(prefix,initial(qi//2+1,qi%2))
        assert np.array_equal(np.concatenate(codes),table[ix]);counters['literal_rank_cells']+=679
    maps=None;values=None;rng=np.random.default_rng(inp['seed'])
    for restart in (0,1):
        stored=np.load(folder/f'screen{restart}.npz',allow_pickle=False);assert stored['maps'].shape==(len(ids),82)
        expectedkeys=rng.choice(len(p),size=(len(ids),82),p=p).astype(np.uint8)
        seeds=rng.integers(1,2**32,size=len(ids),dtype=np.uint32)
        assert np.array_equal(stored['initial_maps'],expectedkeys) and np.array_equal(stored['proposal_seeds'],seeds)
        fresh=profiles(table,stored['maps'],cuts,quad,p);assert np.max(np.abs(fresh-stored['scores']))<1e-6
        counters['full_profile_scores']+=len(ids)
        if maps is None:maps=stored['maps'].copy();values=fresh.copy()
        else:
            # Producer uses its saved fresh totals; algebraic score tolerances
            # cannot change a near-tied ordering silently.
            previous=np.load(folder/'screen0.npz',allow_pickle=False)['scores'];choose=stored['scores']>previous
            maps[choose]=stored['maps'][choose];values=np.maximum(previous,stored['scores'])
    order=np.lexsort((ids,-values))[:256];pool=np.load(folder/'pool_indices.npy',allow_pickle=False);assert np.array_equal(ids[order],pool)
    stored=np.load(folder/'refinement.npz',allow_pickle=False);candidate_ids=np.repeat(pool,8);restarts=np.tile(np.arange(8),256)
    bound_summary(r,inp,src,cuts,model,stored,metadata['alphabet'])
    assert np.array_equal(stored['candidate_indices'],candidate_ids) and np.array_equal(stored['restarts'],restarts)
    keys=rng.choice(len(p),size=(2048,82),p=p).astype(np.uint8);keys[::8]=maps[order];seeds=rng.integers(1,2**32,size=2048,dtype=np.uint32)
    assert np.array_equal(stored['initial_maps'],keys) and np.array_equal(stored['proposal_seeds'],seeds)
    fresh=profiles(np.repeat(table[order],8,axis=0),stored['maps'],cuts,quad,p);assert np.max(np.abs(fresh-stored['scores']))<1e-6;counters['full_profile_scores']+=2048
    winner=int(np.lexsort((restarts,candidate_ids,-stored['scores']))[0]);sel=fit['selected'];qi=int(candidate_ids[winner])
    assert sel['refinement_row']==winner and sel['candidate_index']==qi and sel['deck_seed']==qi//2+1 and sel['orientation']==qi%2
    assert sel['mapping']==stored['maps'][winner].tolist() and sel['map_sha256']==digest(sel['mapping'])
    ranks=literal(raw,initial(sel['deck_seed'],sel['orientation']));decoded=[[sel['mapping'][c] for c in row] for row in ranks]
    parts=[[row[:cut] for row,cut in zip(decoded,cuts)],[row[cut:] for row,cut in zip(decoded,cuts)]]
    ev=r['evaluation'];totals=[score(v,quad,p) for v in parts]
    assert abs(totals[0]-sel['training_total'])<1e-6
    assert abs(totals[0]-ev['training_score']['total'])<1e-6 and abs(totals[1]-ev['suffix_score']['total'])<1e-6
    constants=[max(score([[c]*len(row) for row in part],quad,p) for c in range(len(p))) for part in parts]
    for i,name in enumerate(['training','suffix']):assert abs(ev['constant_baselines'][name]-constants[i])<1e-6
    assert list(ev['frozen_body_text'].values())==[''.join(metadata['alphabet'][c] for c in row) for row in decoded]
    detail=dict(case=folder.parent.name+'/'+folder.name,valid_candidates=len(ids),literal_candidate_samples=len(probes),literal_rank_cells=len(probes)*679,selected_candidate=qi,training_total=totals[0],suffix_total=totals[1])
    if 'plain' in src:
        truthcodes=literal(raw,initial(src['deck_seed'],src['orientation']));assert truthcodes==src['rank_codes']
        assert [[src['mapping'][c] for c in row] for row in truthcodes]==src['plain']
        good=[sum(a==b for row,truth,cut in zip(decoded,src['plain'],cuts) for a,b in zip(row[:cut] if part==0 else row[cut:],truth[:cut] if part==0 else truth[cut:])) for part in (0,1)]
        assert ev['correct']==good
        gate=good[0]>=.9*679 and good[1]>=.9*348 and totals[1]>constants[1];assert ev['recovery_gate']==gate
        trueprefix=[row[:c] for row,c in zip(src['plain'],cuts)];truesuffix=[row[c:] for row,c in zip(src['plain'],cuts)]
        trueqi=2*(src['deck_seed']-1)+src['orientation'];location=int(np.searchsorted(ids,trueqi));assert ids[location]==trueqi
        # Diagnostic only AFTER frozen evaluation: never inject into the search.
        stored0=np.load(folder/'screen0.npz',allow_pickle=False);stored1=np.load(folder/'screen1.npz',allow_pickle=False)
        screenbest=np.maximum(stored0['scores'],stored1['scores']);trueplace=int(np.flatnonzero(np.lexsort((ids,-screenbest))==location)[0])
        detail.update(correct=good,recovery_gate=gate,true_candidate=trueqi,true_candidate_screen_rank_zero_based=trueplace,true_candidate_in_pool=bool(trueqi in pool),true_training_total=score(trueprefix,quad,p),true_suffix_total=score(truesuffix,quad,p),true_candidate_optimized_screen_total=float(screenbest[location]))
    return detail

def main():
    started=time.monotonic();index=read(OUT/'index.json');prep=read(OUT/'preparation.json');pre=read(OUT/'data_preflight.json')
    assert pre['preparation_sha256']==sha(OUT/'preparation.json') and sha(ROOT/'data/corpus.json')==prep['corpus_sha256']
    for f,h in pre['code'].items():assert sha(HERE/f)==h
    for name,h in pre['inputs'].items():assert sha(OUT/name/'input.json')==h
    for name,h in pre['sources'].items():assert sha(OUT/name/'source.json')==h
    for name,h in pre['models'].items():assert sha(OUT/'models'/name)==h
    counters=Counter();details=[]
    for name in index['performed']:
        folder=OUT/name;assert sha(folder/'result.json')==index['result_hashes'][name]
        details.append(audit_candidate(folder,read(OUT/'models'/f'{folder.parent.name}.json'),prep,counters))
        print('AUDITED',name,details[-1].get('correct'),flush=True)
    gates=[d['recovery_gate'] for d in details[:2]];assert index['first_stage_passed']==all(gates)
    if not all(gates):assert index['performed']==['en_space/plant0','en_space/plant1'] and len(index['unrun'])==74 and not any(v['admitted'] for v in index['modes'].values())
    # Mode gating and all controlled suffix comparisons, including selection
    # over admitted modes. Failed recovery is method limitation, not exclusion.
    margins={};lookup={d['case']:d for d in details}
    for mode,info in index['modes'].items():
        plants=[lookup.get(mode+'/'+name) for name in ['plant0','plant1']]
        admitted=all(gates) and all(d is not None and d['recovery_gate'] for d in plants) and all(v['pass_gate'] for v in prep['modes'][mode]['sanity'])
        assert info['admitted']==admitted
        names=['actual']+[f'control{i}' for i in range(16)]
        if not admitted:
            assert all(mode+'/'+name not in lookup for name in names);continue
        entries=[lookup[mode+'/'+name] for name in names];actual=entries[0]['suffix_total'];controls=[e['suffix_total'] for e in entries[1:]]
        assert info['controls_at_least_actual']==sum(v>=actual for v in controls)
        assert abs(info['actual_suffix']-actual/348)<1e-6
        assert np.max(np.abs(np.asarray(info['control_suffix_range'])-[min(controls)/348,max(controls)/348]))<1e-6
        for name,entry in zip(names,entries):
            evaluation=read(OUT/mode/name/'result.json')['evaluation'];baseline=evaluation['constant_baselines']['suffix'];margins.setdefault(name,[]).append((entry['suffix_total']-baseline)/348)
    assert index['max_suffix_margin_over_admitted_modes'].keys()==margins.keys()
    for name,values in margins.items():assert abs(index['max_suffix_margin_over_admitted_modes'][name]-max(values))<1e-6
    mutants=[];folder=OUT/index['performed'][0];meta=read(OUT/'models'/f'{folder.parent.name}.json')
    r=read(folder/'result.json');payload=read(folder/'input.json');source=read(folder/'source.json');ref=np.load(folder/'refinement.npz',allow_pickle=False)
    model=np.load(OUT/'models'/f'{folder.parent.name}.npz',allow_pickle=False)
    bound_summary(r,payload,source,prep['training_body_cuts'],model,ref,meta['alphabet'])
    for damage in ['payload','winner','suffix_score']:
        bad_result=copy.deepcopy(r);bad_payload=copy.deepcopy(payload)
        if damage=='payload':bad_payload['raw_prefixes'][0][0]=(bad_payload['raw_prefixes'][0][0]+1)%83
        if damage=='winner':bad_result['fit']['selected']['candidate_index']^=2
        if damage=='suffix_score':bad_result['evaluation']['suffix_score']['total']+=1
        try:bound_summary(bad_result,bad_payload,source,prep['training_body_cuts'],model,ref,meta['alphabet'])
        except AssertionError:mutants.append(damage)
        else:raise AssertionError('Audit accepted damaged '+damage)
    result=dict(status='PASS',index_sha256=sha(OUT/'index.json'),data_preflight_sha256=sha(OUT/'data_preflight.json'),audit_code_sha256=sha(HERE/'check.py'),details=details,coverage=dict(counters),negative_checks=mutants,
                scope='All saved screen/refinement maps fully rescored independently;128+literal deck candidate samples per fit. No replay of every full-size proposal/global-optimum proof.',seconds=time.monotonic()-started)
    (OUT/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
