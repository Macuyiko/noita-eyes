import hashlib,itertools,json,random,sys
from collections import Counter
from pathlib import Path
import numba,numpy as np
from engine import encode,decode,layout,anneal,prior
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language import run as old
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=old.digest
def plant(model,lengths,mi,index):
    offset=(18000,19500)[index];reserved=model['values'][8*len(model['values'])//10:];values=reserved[offset:offset+1036];assert len(values)==1036,'UNKNOWN_UNAVAILABLE_PASSAGE_NO_REPLACEMENT';plain=list(old.chunks(values,lengths).values());freq=Counter(v for row in plain for v in row);groups=[2 if freq[c] else 0 for c in range(model['size'])];assert sum(groups)<=82
    while sum(groups)<82:c=max(freq,key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
    seed=156001+10000*mi+index;rng=random.Random(seed);labels=list(range(82));rng.shuffle(labels);pools=[];F=[0]*83;at=0
    for c,n in enumerate(groups):
        pool=labels[at:at+n];pools.append(pool)
        for rank in pool:F[rank]=c
        at+=n
    C=list(range(83));rng.shuffle(C);codes=[[rng.choice(pools[c]) for c in row] for row in plain];raw=encode(codes,C);assert decode(raw,C)==codes;rename=list(range(83));random.Random(156100+10000*mi+index).shuffle(rename);renamedC=[rename[c] for c in C];renamed=[[rename[c] for c in row] for row in raw];assert encode(codes,renamedC)==renamed
    return {'seed':seed,'offset':offset,'C':C,'F':F,'groups':groups,'plain':plain,'codes':codes,'raw':raw,'rename':rename,'renamed_C':renamedC,'renamed_raw':renamed,'key_sha256':digest([C,F]),'renamed_key_sha256':digest([renamedC,F]),'raw_sha256':digest(raw),'renamed_raw_sha256':digest(renamed),'full_raw_coverage':len({c for row in raw for c in row}),'prefix_raw_coverage':len({c for row in raw for c in row[:2*len(row)//3]}),'observed_code_labels':len({v for row in codes for v in row})}
def mechanics(lengths):
    tiny=0
    for n in (3,4,5):
        for C in itertools.permutations(range(n)):
            for first in range(n):
                for tail in itertools.product(range(n-1),repeat=2):
                    codes=[[first]+list(tail)];raw=encode(codes,list(C));assert decode(raw,list(C))==codes and all(a!=b for a,b in zip(raw[0],raw[0][1:]));tiny+=1
    fixtures=[]
    for i in range(64):
        rng=random.Random(156700+i);C=list(range(83));rng.shuffle(C);codes=[[(82 if i==0 else rng.randrange(83))]+[rng.randrange(82) for _ in range(n-1)] for n in lengths.values()];raw=encode(codes,C);assert decode(raw,C)==codes;fixtures.append({'seed':156700+i,'first82_forced':i==0,'C':C,'codes_sha256':digest(codes),'raw_sha256':digest(raw)})
    return {'tiny_codewords':tiny,'full_fixtures':fixtures,'full_codec_cells':64*1036}
def main():
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);lengths={k:len(row) for k,row in actual.items()};assert sum(lengths.values())==1036;mech=mechanics(lengths);models={mode:old.build_model(mode) for mode in old.MODES};data={};model_metadata={}
    for mi,(mode,model) in enumerate(models.items()):
        sanity=old.sanity(model,lengths,156800+mi);assert sanity['passed'];data[mode]=[plant(model,lengths,mi,index) for index in range(2)];modelpath=P/(mode+'_model.npz');np.savez_compressed(modelpath,quad=model['quad_scores'],p1=model['unigrams'],mono=old.monogram_table(688,model['unigrams']));model_metadata[mode]={'alphabet':model['alphabet'],'normalized_sha256':model['normalized_sha256'],'model_sha256':model['model_sha256'],'model_npz_sha256':sha(modelpath),'sanity':sanity}
    for mi,mode in enumerate(old.MODES):
        for index,source in enumerate(data[mode]):
            for kind in ('original','conjugate'):
                rows=source['raw'] if kind=='original' else source['renamed_raw'];prefix=[row[:2*len(row)//3] for row in rows];raw,prev,starts,ns,windows,pw,ps=layout(prefix);stem=mode+'_'+str(index)+'_'+kind;npz=P/(stem+'_input.npz');np.savez_compressed(npz,raw=raw,prev=prev,starts=starts,lengths=ns,windows=windows,pw=pw,ps=ps);meta={'input_npz':npz.name,'input_sha256':sha(npz),'model_npz':mode+'_model.npz','model_sha256':sha(P/(mode+'_model.npz')),'fit_seed':156900+10000*mi+100*index,'restarts':16,'proposals':1000000,'seconds':600};(P/(stem+'_input.json')).write_text(json.dumps(meta,indent=2)+'\n')
    first=data['en_space'][0];arrays=layout([row[:2*len(row)//3] for row in first['raw']]);raw,prev,starts,ns,windows,pw,ps=arrays;model=models['en_space'];trace=anneal(raw,prev,windows,pw,ps,model['quad_scores'],old.monogram_table(688,model['unigrams']),model['unigrams'],512,156850,False,True,True);assert sum(trace[3])==512 and all(trace[3]>0) and 0<sum(trace[4])<512
    np.savez_compressed(P/'native_trace.npz',initial_C=trace[5],initial_F=trace[6],initial_score=np.array(trace[7]),best_C=trace[1],best_F=trace[2],best_score=np.array(trace[0]),trial_C=trace[8],trial_F=trace[9],state_C=trace[10],state_F=trace[11],trace_scores=trace[12])
    dependencies=[ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'engine.py',Path(__file__),P.parent/'keyed_rank/run.py',P.parent/'homophonic_language/run.py',P.parent/'homophonic_language/language.py',P.parent/'homophonic_language/check.py',P.parent/'homophonic_language/resources/receipt.json',P.parent/'homophonic_language/resources/en.txt',P.parent/'homophonic_language/resources/fi.txt'];out={'status':'ALL_SOURCES_AND_NATIVE_MECHANICS_READY','names':names,'lengths':list(lengths.values()),'models':model_metadata,'sources':data,'mechanics':mech,'trace_sha256':sha(P/'native_trace.npz'),'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in dependencies},'runtime':{'numpy':np.__version__,'numba':numba.__version__},'actual_fits':0};(P/'sources.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf8');print(json.dumps({'status':out['status'],'tiny_codewords':mech['tiny_codewords'],'full_codec_cells':mech['full_codec_cells'],'source_datasets':16,'trace_attempts':512,'trace_proposals_by_class':trace[3].tolist(),'trace_accepted_by_class':trace[4].tolist(),'runtime':out['runtime']}))
if __name__=='__main__':main()
