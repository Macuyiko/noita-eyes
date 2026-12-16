"""Independent N118 literal-deck/physical-position/selection/RNG audit.

No engine/optimizer/runner imports. Written after plant0failure was known.
"""
from collections import Counter
import copy,hashlib,json,math,random,re,unicodedata
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'recovery'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def literal(rows,q,key):
    decoded=[];codes=[]
    for row in rows:
        deck=list(map(int,q));word=[];ranks=[]
        for card in row:
            at=deck.index(card);assert at>0;word.append(int(key[at-1]));ranks.append(at-1);deck=[deck[at]]+deck[:at]+deck[at+1:]
        decoded.append(word);codes.append(ranks)
    return decoded,codes
def scalar(rows,quad,p):
    a=len(p);counts=Counter(c for row in rows for c in row);n=sum(counts.values());score=0.
    for row in rows:
        for j in range(len(row)-3):score+=float(quad[sum(row[j+k]*a**(3-k) for k in range(4))])
    return score-sum(v*math.log(v/(n*p[c])) for c,v in counts.items())
def physical_scores(rawrows,orders,maps,quad,p):
    # Physical card-position update for EVERYcell, not first-event/prefix masks.
    a=len(p);t=sum(map(len,rawrows));windows=[];at=0
    for row in rawrows:windows.extend(range(at,at+len(row)-3));at+=len(row)
    w=np.array(windows);out=[]
    for lo in range(0,len(orders),256):
        qs=orders[lo:lo+256];keys=maps[lo:lo+256];n=len(qs);initial=np.argsort(qs,axis=1).astype(np.int16);codes=np.empty((n,t),np.int16);at=0
        for row in rawrows:
            positions=initial.copy()
            for card in row:
                rank=positions[:,card].copy();assert np.all(rank>0);codes[:,at]=rank-1
                positions+=positions<rank[:,None];positions[:,card]=0;at+=1
        text=keys[np.arange(n)[:,None],codes].astype(np.int64);idx=text[:,w]*a**3+text[:,w+1]*a**2+text[:,w+2]*a+text[:,w+3];values=quad[idx].sum(axis=1)
        counts=np.bincount((text+np.arange(n)[:,None]*a).ravel(),minlength=n*a).reshape(n,a);present=counts>0;term=np.zeros_like(counts,dtype=float);den=t*np.broadcast_to(p,counts.shape);term[present]=counts[present]*np.log(counts[present]/den[present]);out.append(values-term.sum(axis=1))
    return np.concatenate(out)
def xorshift(s):
    s^=(s<<13)&0xffffffff;s^=s>>17;s^=(s<<5)&0xffffffff;return s&0xffffffff
def jump_basis(steps):
    result=[]
    for bit in range(32):
        state=1<<bit
        for _ in range(steps):state=xorshift(state)
        result.append(state)
    return result
def jump(states,basis):
    result=np.zeros(len(states),dtype=np.uint32)
    for bit,effect in enumerate(basis):result^=np.where((states&np.uint32(1<<bit))!=0,np.uint32(effect),np.uint32(0))
    return result
def resample(scores,old,new,u):
    beta=1/new-1/old;top=max(map(float,scores));unnormalized=[math.exp(beta*(float(v)-top)) for v in scores];total=math.fsum(unnormalized);weights=np.array([v/total for v in unnormalized]);parents=[];at=0;cumulative=float(weights[0]);n=len(scores)
    for j in range(n):
        point=(j+u)/n
        while at<n-1 and point>=cumulative:at+=1;cumulative+=float(weights[at])
        parents.append(at)
    return np.array(parents),weights
def validation(result,source,prep,quad,p,alphabet,selected_pool,expected_prefix):
    assert [row[:c] for row,c in zip(source['raw_rows'],prep['cuts'])]==expected_prefix
    sel=result['fit']['selected'];ix=sel['particle'];assert sel['initial_order']==selected_pool['bestorders'][ix].tolist() and sel['mapping']==selected_pool['bestmaps'][ix].tolist()
    decoded,_=literal(source['raw_rows'],sel['initial_order'],sel['mapping']);cuts=prep['cuts'];prefix=[row[:c] for row,c in zip(decoded,cuts)];suffix=[row[c:] for row,c in zip(decoded,cuts)];training=scalar(prefix,quad,p);held=scalar(suffix,quad,p);assert abs(training-sel['training_total'])<1e-5
    e=result['evaluation'];assert abs(e['training_total']-training)<1e-6 and abs(e['suffix_total']-held)<1e-6
    correct=[sum(a==b for row,truth,c in zip(decoded,source['plain'],cuts) for a,b in zip(row[:c] if part==0 else row[c:],truth[:c] if part==0 else truth[c:])) for part in (0,1)];assert e['correct']==correct
    constant=max(scalar([[a]*len(row) for row in suffix],quad,p) for a in range(27));assert abs(e['constant_suffix']-constant)<1e-6
    gate=correct[0]>=.9*679 and correct[1]>=.9*348 and held>constant;assert gate==e['recovery_gate']
    assert list(e['frozen_body_text'].values())==[''.join(alphabet[v] for v in row) for row in decoded]
    return dict(correct=correct,recovery_gate=gate,training_total=training,suffix_total=held,constant_suffix=constant)
def main():
    index=read(OUT/'index.json');prep=read(OUT/'preparation.json');assert index['Noita_fits']==0 and index['controls_fitted']==0 and index['performed']==['plant0','plant1']
    for name,h in prep['code'].items():assert sha(HERE/name)==h
    for name,h in prep['sources'].items():assert sha(OUT/name/'source.json')==h
    for name,h in prep['inputs'].items():assert sha(OUT/name/'input.json')==h
    # Verify source prose independently from its normalization/resource bytes.
    resource=ROOT/'experiments/homophonic_language/resources/en.txt';assert sha(resource)==prep['source_resource_sha256'];raw=resource.read_text(encoding='utf-8-sig');start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',raw,re.MULTILINE);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',raw,re.MULTILINE);prose=unicodedata.normalize('NFC',raw[start.end():end.start()]).lower();alphabet='abcdefghijklmnopqrstuvwxyz ';prose=re.sub(' +',' ',''.join(c if c in alphabet[:-1] else ' ' for c in prose)).strip();values=[alphabet.index(c) for c in prose];tail=values[8*len(values)//10:]
    basis=jump_basis(50000);coverage=Counter();details=[]
    for number,name in enumerate(index['performed']):
        folder=OUT/name;r=read(folder/'result.json');source=read(folder/'source.json');inp=read(folder/'input.json');fit=r['fit'];assert fit['status']=='HEURISTIC_CANDIDATE' and r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['elapsed_seconds']<1000 and fit['seconds']<900
        assert sha(folder/'result.json')==index['result_hashes'][name]
        for file,h in r['hashes'].items():assert sha(folder/file)==h
        for file,h in fit['code'].items():assert sha(HERE/file)==h
        assert set(inp)=={'raw_prefixes','model_npz','model_json','model_sha256','fit_seed'} and sha(inp['model_npz'])==prep['model_npz_sha256']==fit['model_npz_sha256'];m=np.load(inp['model_npz'],allow_pickle=False);quad,p=m['quad_scores'],m['unigrams'];assert sha(inp['model_json'])==prep['model_json_sha256']==fit['model_json_sha256']
        assert sum(source['plain'],[])==tail[source['source_offset']:source['source_offset']+1027]
        truth,codes=literal(source['raw_rows'],source['initial_order'],source['mapping']);assert truth==source['plain'] and codes==source['rank_codes']
        assert inp['raw_prefixes']==[row[:c] for row,c in zip(source['raw_rows'],prep['cuts'])];assert sum(map(len,source['raw_full_rows']))==1036 and source['coverage_retries']==0;coverage['source_body_cells']+=1027
        # Mechanical positive equivalences, NOT negative/randomization evidence.
        rg=np.random.default_rng(118900+number)
        for _ in range(16):
            perm=rg.permutation(83).tolist();mapped=[[perm[c] for c in row] for row in source['raw_rows']];q=[perm[c] for c in source['initial_order']];a,b=literal(mapped,q,source['mapping']);assert a==truth and b==codes;coverage['positive_conjugacy_cells']+=1027
        assert fit['particles']==8192 and fit['epochs']==128 and fit['steps_per_epoch']==10000 and fit['proposals']==8192*128*10000 and len(fit['records'])==129
        rng=np.random.default_rng(inp['fit_seed']);openings={row[0] for row in inp['raw_prefixes']};initial=[]
        while len(initial)<8192:
            q=rng.permutation(83)
            if int(q[0]) not in openings:initial.append(q)
        initial=np.array(initial,np.uint8);initial_maps=rng.choice(27,size=(8192,82),p=p).astype(np.uint8);initial_rng=rng.integers(1,2**32,size=8192,dtype=np.uint32)
        previous=None;winner=None;total_accepted=0;final=None
        for epoch,record in enumerate(fit['records']):
            path=folder/record['path'];assert sha(path)==record['sha256'];pool=np.load(path,allow_pickle=False);assert record['epoch']==epoch
            if epoch==0:
                assert np.array_equal(pool['orders'],initial) and np.array_equal(pool['maps'],initial_maps) and np.array_equal(pool['initial_proposal_seeds'],initial_rng) and np.array_equal(pool['rng_after'],initial_rng)
                assert np.array_equal(pool['bestorders'],initial) and np.array_equal(pool['bestmaps'],initial_maps) and np.array_equal(pool['ancestry'],np.arange(8192))
            else:
                old=15*math.exp(math.log(.5/15)*(epoch-1)/128);new=15*math.exp(math.log(.5/15)*epoch/128);u=float(rng.random());seeds=rng.integers(1,2**32,size=8192,dtype=np.uint32);parents,weights=resample(previous['fresh_scores'][:,0],old,new,u)
                assert abs(float(pool['old_temperature'])-old)<1e-12 and abs(float(pool['new_temperature'])-new)<1e-12 and float(pool['resample_u'])==u
                assert np.array_equal(pool['parents'],parents) and np.max(np.abs(pool['weights']-weights))<1e-12
                assert np.array_equal(pool['rng_before'],seeds) and np.array_equal(pool['rng_after'],jump(seeds,basis));coverage['full_particle_rng_budgets']+=8192
                assert np.array_equal(pool['ancestry'],previous['ancestry'][parents]) and np.array_equal(pool['accepted_before'],previous['accepted_after'][parents]);assert np.all(pool['accepted_after']>=pool['accepted_before']);increase=pool['accepted_after']-pool['accepted_before'];assert np.all(increase.sum(axis=1)<=10000);accepted=int(increase.sum());assert accepted==record['accepted_moves'];total_accepted+=accepted
                assert record['unique_parents']==len(set(parents.tolist())) and abs(record['effective_sample_size']-1/np.sum(weights**2))<1e-6
            assert record['unique_ancestors']==len(set(pool['ancestry'].tolist())) and np.max(np.abs(pool['fresh_scores']-pool['accumulated_totals']))<1e-5
            ix=int(np.argmax(pool['fresh_scores'][:,1]));value=float(pool['fresh_scores'][ix,1]);assert value==record['max_fresh_best'] and float(pool['fresh_scores'][:,0].max())==record['max_fresh_current']
            if winner is None or value>winner[0]:winner=(value,epoch,ix)
            samples=np.unique(np.r_[np.linspace(0,8191,8,dtype=int),ix])
            for row in samples:
                for typ,col in [('current',0),('best',1)]:
                    q=pool['orders' if typ=='current' else 'bestorders'][row];key=pool['maps' if typ=='current' else 'bestmaps'][row];text,_=literal(inp['raw_prefixes'],q,key);checked=scalar(text,quad,p);assert abs(checked-pool['fresh_scores'][row,col])<1e-6;coverage['literal_sample_prefix_cells']+=679;coverage['sampled_stage_profiles']+=1
            previous={key:pool[key].copy() for key in ['fresh_scores','ancestry','accepted_after']};final={key:pool[key].copy() for key in ['orders','maps','bestorders','bestmaps','fresh_scores']}
        assert total_accepted==fit['accepted_moves'];sel=fit['selected'];assert (sel['training_total'],sel['epoch'],sel['particle'])==winner
        final_scores=physical_scores(inp['raw_prefixes'],np.vstack([final['orders'],final['bestorders']]),np.vstack([final['maps'],final['bestmaps']]),quad,p);assert np.max(np.abs(final_scores-np.r_[final['fresh_scores'][:,0],final['fresh_scores'][:,1]]))<1e-6;coverage['all_final_profiles']+=16384
        selected=np.load(folder/f'epoch{sel["epoch"]:03d}.npz',allow_pickle=False);evaluation=validation(r,source,prep,quad,p,alphabet,selected,inp['raw_prefixes'])
        trueprefix=[row[:c] for row,c in zip(source['plain'],prep['cuts'])];truesuffix=[row[c:] for row,c in zip(source['plain'],prep['cuts'])]
        details.append(dict(case=name,**evaluation,true_training_total=scalar(trueprefix,quad,p),true_suffix_total=scalar(truesuffix,quad,p),final_unique_ancestors=fit['records'][-1]['unique_ancestors'],selected_epoch=sel['epoch'],selected_particle=sel['particle'],selected_key_sha256=sel['key_sha256'],seconds=r['elapsed_seconds']))
        print('AUDITED',name,evaluation['correct'],flush=True)
    assert index['both_passed']==all(v['recovery_gate'] for v in details)
    folder=OUT/'plant0';r=read(folder/'result.json');s=read(folder/'source.json');sel=r['fit']['selected'];pool=np.load(folder/f'epoch{sel["epoch"]:03d}.npz',allow_pickle=False);inp=read(folder/'input.json');m=np.load(inp['model_npz'],allow_pickle=False);negatives=[]
    for damage in ['winner','suffix_score','payload']:
        bad=copy.deepcopy(r);badsource=copy.deepcopy(s)
        if damage=='winner':bad['fit']['selected']['mapping'][0]=(bad['fit']['selected']['mapping'][0]+1)%27
        if damage=='suffix_score':bad['evaluation']['suffix_total']+=1
        if damage=='payload':badsource['raw_rows'][0][0]=(badsource['raw_rows'][0][0]+1)%83
        try:validation(bad,badsource,prep,m['quad_scores'],m['unigrams'],alphabet,pool,inp['raw_prefixes'])
        except AssertionError:negatives.append(damage)
        else:raise AssertionError('Accepted damaged '+damage)
    result=dict(status='PASS',details=details,coverage=dict(coverage),negative_checks=negatives,index_sha256=sha(OUT/'index.json'),preparation_sha256=sha(OUT/'preparation.json'),code_sha256=sha(HERE/'check_recovery.py'),scope='All stage winners+8spread samples current/best, ALLfinal16384profiles perfit, ALLparticle RNG budgets/resampling/ancestry/bindings, true/frozenwhole source decoding. Not all rejected moves/allintermediate profile scores/globalopt. Audit written with first failure known.')
    (OUT/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
