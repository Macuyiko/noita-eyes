import hashlib,importlib.util,json,random,sys
from collections import Counter
from pathlib import Path
import numba,numpy as np
from engine import anneal,pool_valid
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.language import build_model,monogram_table,score_segments,windows,digest
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
partition=module('partition',P.parent/'bag_partition/solve.py');bagcheck=module('bagcheck',P.parent/'bag_partition/check.py')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def layout(rows):
    ns=np.array(list(map(len,rows)),np.int64);starts=np.r_[0,np.cumsum(ns)[:-1]].astype(np.int64);return np.array([v for row in rows for v in row],np.int64),starts,ns
def initial(pools,r):
    letters=list(range(26));random.Random(170700+r).shuffle(letters);key=np.empty(83,np.int64)
    for pool,c in zip(pools,letters):
        for v in pool:key[v]=c
    return key
def main():
    assert sha(P/'engine.py')==sha(P.parent/'bag_language/engine.py') and sha(P/'worker.py')==sha(P.parent/'bag_language/worker.py')
    assert not (P/'inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);lengths=list(map(len,actual.values()));model=build_model('en_letters');reserved=model['values'][8*len(model['values'])//10:];sources=[]
    for j,offset in enumerate((30000,31500)):
        plain=reserved[offset:offset+1036].tolist();assert len(plain)==1036;freq=Counter(plain);groups=[1]*26
        while sum(groups)<83:c=max(range(26),key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
        rng=random.Random(171001+j);labels=list(range(83));rng.shuffle(labels);pools=[];F=[0]*83;at=0
        for c,L in enumerate(groups):
            pool=sorted(labels[at:at+L]);pools.append(pool);at+=L
            for v in pool:F[v]=c
        raw=[];phases=[];texts=[];at=0
        for n in lengths:
            seq=plain[at:at+n];at+=n;queues=[];ts=[];out=[]
            for pool in pools:perm=rng.sample(pool,len(pool));t=rng.randrange(len(pool));queues.append(perm[:t]);ts.append(t)
            for c in seq:
                if not queues[c]:queues[c]=rng.sample(pools[c],len(pools[c]))
                out.append(queues[c].pop(0))
            raw.append(out);texts.append(seq);phases.append(ts)
        rename=list(range(83));random.Random(171101+j).shuffle(rename);conjF=[0]*83
        for v in range(83):conjF[rename[v]]=F[v]
        sources.append({'seed':171001+j,'offset':offset,'groups':groups,'pools':pools,'F':F,'raw':raw,'plain':texts,'phases':phases,'rename':rename,'conjugate_raw':[[rename[v] for v in row] for row in raw],'conjugate_F':conjF,'key_sha256':digest([F,phases]),'plain_sha256':digest(texts)})
    np.savez_compressed(P/'model.npz',quad=model['quad_scores'],p1=model['unigrams'],mono=monogram_table(688,model['unigrams']));limits={'states':50000,'new_predicates':200000,'queries':10000000,'seconds':120};cases=[]
    for j,p in enumerate(sources):
        for kind in ('original','conjugate'):
            full=p['raw'] if kind=='original' else p['conjugate_raw'];prefix=[row[:2*len(row)//3] for row in full];init=partition.solve(prefix,83,26,limits);assert init['status']=='SAT';bagcheck.validate(init,prefix,83,26,True);raw,starts,ns=layout(prefix);path=P/f'plant{j}_{kind}.npz';np.savez_compressed(path,raw=raw,starts=starts,lengths=ns,grams=windows(prefix),counts=np.bincount(raw,minlength=83));cases.append({'name':f'plant{j}_{kind}','input_npz':path.name,'input_sha256':sha(path),'partition':init})
    rng=random.Random(170800);fixtures=[]
    for j in range(1024):
        n=3+j%5;A=2+j%3;key=[rng.randrange(A) for _ in range(n)];rows=[[rng.randrange(n) for _ in range(8)] for _ in range(2)];raw,starts,ns=layout(rows);answers=[bool(pool_valid(np.array(key,np.int64),c,raw,starts,ns)) for c in range(A)];expected=[not any(v==c for v in key) or all(bagcheck.phase_sets(rows,{v for v in range(n) if key[v]==c})) for c in range(A)];assert answers==expected;fixtures.append({'key':key,'rows':rows,'answers':answers})
    first=cases[0];z=np.load(P/first['input_npz']);startkey=initial(first['partition']['pools'],0);trace=anneal(startkey,z['raw'],z['starts'],z['lengths'],z['grams'],z['counts'],model['quad_scores'],monogram_table(688,model['unigrams']),256,170850,True);np.savez_compressed(P/'trace.npz',initial=startkey,best_score=np.array(trace[0]),best_key=trace[1],final_score=np.array(trace[2]),final_key=trace[3],attempts=trace[4],outcomes=trace[5],trials=trace[6],states=trace[7],flags=trace[8],values=trace[9]);assert sum(trace[4])==sum(trace[5])==256
    # Same generic sanity criterion as N06, no target inputs.
    sanity=model['values'][7*len(model['values'])//10:7*len(model['values'])//10+1036];segments=[];at=0
    for n in lengths:segments.append(sanity[at:at+n]);at+=n
    true=score_segments(segments,model)['total'];constants=[score_segments([[c]*n for n in lengths],model)['total'] for c in range(26)];unigram_rng=np.random.RandomState(170860);sample=[unigram_rng.choice(26,n,p=model['unigrams']) for n in lengths];assert true>max(constants+[score_segments(sample,model)['total']])
    deps=[ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'prepare.py',P/'engine.py',P.parent/'bag_partition/solve.py',P.parent/'bag_partition/check.py',P.parent/'homophonic_language/language.py',P.parent/'homophonic_language/check.py',P.parent/'homophonic_language/resources/en.txt'];out={'names':names,'lengths':lengths,'sources':sources,'cases':cases,'fixtures':fixtures,'model':{'alphabet':model['alphabet'],'normalized_sha256':model['normalized_sha256'],'model_sha256':model['model_sha256'],'npz_sha256':sha(P/'model.npz'),'sanity_true':true,'sanity_best_constant':max(constants)},'trace_sha256':sha(P/'trace.npz'),'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in deps},'runtime':{'numpy':np.__version__,'numba':numba.__version__},'restarts':8,'proposals':250000,'seconds':600};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'prepared_cases':len(cases),'fixtures':1024,'trace_attempts':trace[4].tolist(),'trace_outcomes':trace[5].tolist(),'runtime':out['runtime']}))
if __name__=='__main__':main()
