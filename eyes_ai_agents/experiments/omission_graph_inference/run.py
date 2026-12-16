import collections,hashlib,json,random,sys,time
from pathlib import Path
import numpy as np
import numba
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.omission_graph_inference.engine import anneal,valid
from experiments.omission_graph_inference.order import reconstruct,physical
from experiments.omission_graph_inference.validators import graph,tiny_order_checks,trace_audit
from experiments.polyphonic_viterbi.reference import decode as reference
from experiments.numeric_middle_deck.run import model
from experiments.homophonic_language.language import monogram_table
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def arrays(rows):return np.array([c for row in rows for c in row],dtype=np.int64),np.array([0]+list(np.cumsum(list(map(len,rows)))),dtype=np.int64)

def plant(plain,seed):
    counts=collections.Counter(c for row in plain for c in row);groups={c:1 for c in counts}
    while sum(groups.values())<82:
        c=max(groups,key=lambda c:(counts[c]/(groups[c]+1),-c));groups[c]+=1
    rng=random.Random(seed);ranks=list(range(82));rng.shuffle(ranks);F=[0]*83;pools={};at=0
    for c in sorted(groups):
        pools[c]=ranks[at:at+groups[c]];at+=groups[c]
        for rank in pools[c]:F[rank]=c
    C=list(range(83));rng.shuffle(C);rows=[];codes=[]
    for text in plain:
        previous=None;row=[];rr=[]
        for ch in text:
            rank=rng.choice(pools[ch]);available=C if previous is None else [c for c in C if c!=previous]
            previous=available[rank];row.append(previous);rr.append(rank)
        rows.append(row);codes.append(rr)
    assert physical(rows,C,F)==plain
    q={c:i for i,c in enumerate(C)};pairs=[v for c in range(83) for v in (F[q[c]],F[q[c]-1])]
    return dict(seed=seed,C=C,F=F,rows=rows,codes=codes,plaintext=plain,pairs=pairs,key_sha256=sha(dump([C,F])),input_sha256=sha(dump(rows)),plaintext_sha256=sha(dump(plain)),reading_sha256=sha(dump(pairs)))

def fit(rows,m,seed,label):
    training=[r[:2*len(r)//3] for r in rows];raw,starts=arrays(training);mono=monogram_table(len(raw),m['unigrams']);profiles=[];started=time.monotonic()
    for restart in range(4):
        if time.monotonic()-started>=600:break
        out=anneal(raw,starts,m['quad_scores'],mono,m['unigrams'],100000,seed+restart,False)
        key=out[1].tolist();initial=out[3].tolist()
        assert graph(key)==graph(initial)==dict(odd=[],connected=True)
        decoded=reference(training,key,m['quad_scores'],m['size'],m['unigrams']);assert abs(decoded['total']-out[0])<1e-6
        profiles.append(dict(seed=seed+restart,key=key,key_sha256=sha(dump(key)),score=decoded['total'],initial=initial,initial_sha256=sha(dump(initial)),stats=out[2].tolist(),proposals=100000))
        print(label,'restart',restart+1,'score',round(out[0],3),flush=True)
    output=dict(status='HEURISTIC_CANDIDATE' if len(profiles)==4 else 'UNKNOWN_INCOMPLETE',restarts=profiles,seconds=time.monotonic()-started)
    if profiles:
        selected=max(range(len(profiles)),key=lambda j:profiles[j]['score']);key=profiles[selected]['key']
        prediction=reference(training,key,m['quad_scores'],m['size'],m['unigrams'])['decoded']
        reconstruction=reconstruct(training,prediction,[key[t:t+2] for t in range(0,166,2)])
        full=reference(rows,key,m['quad_scores'],m['size'],m['unigrams'])['decoded']
        output.update(selected=selected,key=key,key_sha256=profiles[selected]['key_sha256'],training_prediction=prediction,relaxed_decoded=full,reconstruction=reconstruction)
        if reconstruction['status']=='SAT':
            w=reconstruction['witness'];assert physical(training,w['C'],w['F'])==prediction
            output['physical_decoded']=physical(rows,w['C'],w['F'])
    return output

def correct(decoded,plain):return sum(sum(a==b for a,b in zip(row[2*len(row)//3:],truth[2*len(truth)//3:])) for row,truth in zip(decoded,plain))

def main():
    assert not (P/'result.json').exists()
    cb=(ROOT/'data/corpus.json').read_bytes();rows=list(json.loads(cb)['full'].values());lengths=list(map(len,rows));assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(lengths)==1036
    tiny=tiny_order_checks()
    fixtures=[([0]*164+[1,1],False),([0]*164+[0,1],False),([0,1,1,2,2,0]+[0]*160,True),([0]*166,True)]
    for key,expected in fixtures:assert bool(valid(np.array(key,dtype=np.int64),3))==expected
    models={lang:model(lang) for lang in ('en','fi')}
    priorpath=ROOT/'experiments/polyphonic_pair_blocks/result.json';priorraw=priorpath.read_bytes();prior=json.loads(priorraw)
    plants={lang:[plant(p['plaintext'],302001+1000*li+i) for i,p in enumerate(prior['plants'][lang])] for li,lang in enumerate(('en','fi'))}
    assert all(list(map(len,p['rows']))==lengths for pp in plants.values() for p in pp)
    deps=[P/'PLAN.md',P/'run.py',P/'engine.py',P/'order.py',P/'validators.py',ROOT/'experiments/polyphonic_viterbi/engine.py',ROOT/'experiments/polyphonic_viterbi/reference.py',ROOT/'experiments/polyphonic_pair_blocks/audit_helpers.py',ROOT/'experiments/numeric_middle_deck/run.py',ROOT/'experiments/homophonic_language/language.py']
    result=dict(corpus_sha256=sha(cb),prior_sha256=sha(priorraw),versions=dict(numpy=np.__version__,numba=numba.__version__),dependencies={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in deps},tiny=tiny,sources={lang:{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']} for lang,m in models.items()},plants=plants,fits={},actual_fits={},terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save()
    tr=[r[:2*len(r)//3] for r in plants['en'][0]['rows']];raw,starts=arrays(tr);m=models['en']
    out=anneal(raw,starts,m['quad_scores'],monogram_table(688,m['unigrams']),m['unigrams'],256,302850,True)
    np.savez_compressed(P/'trace.npz',bestscore=out[0],bestkey=out[1],stats=out[2],initial=out[3],initial_score=out[4],trialkeys=out[5],statekeys=out[6],scores=out[7],draws=out[8],temps=out[9],flags=out[10],meta=out[11])
    result['trace_audit']=trace_audit(P/'trace.npz',tr,m,'en');save();print('TRACE AND TINY CHECKS PASS; INPUTS FROZEN',flush=True)
    for li,(lang,m) in enumerate(models.items()):
        fm={k:m[k] for k in ('quad_scores','unigrams','size','alphabet')};result['fits'][lang]=[]
        for i,p in enumerate(plants[lang]):
            fitted=fit(p['rows'],fm,303900+10000*li+100*i,lang+'plant'+str(i))
            fitted['relaxed_suffix_correct']=correct(fitted['relaxed_decoded'],p['plaintext'])
            if 'physical_decoded' in fitted:fitted['physical_suffix_correct']=correct(fitted['physical_decoded'],p['plaintext'])
            result['fits'][lang].append(fitted);save();print(lang,i,'relaxed',fitted['relaxed_suffix_correct'],'physical',fitted.get('physical_suffix_correct'),'ORDER',fitted['reconstruction']['status'],flush=True)
        admitted=all(f['status']=='HEURISTIC_CANDIDATE' and f['reconstruction']['status']=='SAT' and f['physical_suffix_correct']>=.9*348 for f in result['fits'][lang]);result['actual_fits'][lang]=dict(admitted=admitted);save()
        if admitted:
            cr=(ROOT/'experiments/omission_actual/inputs.json').read_bytes();assert sha(cr)=='72d7c97ed01c1af3fdcad315c558a1fcfc04cb551a8540309b52258e5688ff28'
            ctrl=next(c['full'] for c in json.loads(cr)['cases'] if c['name']=='control');result['control_sha256']=sha(cr)
            for name,data in [('actual',rows),('control',list(ctrl.values()))]:result['actual_fits'][lang][name]=fit(data,fm,304500+10000*li+(100 if name=='control' else 0),lang+name);save()
    result['terminal']=True;save();print('ALL GRAPH-CONTEXT FITS TERMINAL',flush=True)
if __name__=='__main__':main()
