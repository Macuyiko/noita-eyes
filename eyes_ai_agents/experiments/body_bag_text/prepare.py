import hashlib,importlib.util,json,random,sys
from collections import Counter,defaultdict
from pathlib import Path
import numba,numpy as np
from engine import anneal,pool_valid
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.language import build_model,monogram_table,score_segments,windows,digest
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
solver=module('solver',P.parent/'bag_partition/solve.py');bag=module('bag',P.parent/'bag_partition/check.py')
def prefix(full):return [row[1:2*len(row)//3] for row in full]
def layout(rows):
    ns=np.array(list(map(len,rows)),np.int64);return np.array([v for row in rows for v in row],np.int64),np.r_[0,np.cumsum(ns)[:-1]].astype(np.int64),ns
def initialize(pools,r):
    letters=list(range(26));random.Random(170700+r).shuffle(letters);key=np.empty(83,np.int64)
    for pool,c in zip(pools,letters):
        for v in pool:key[v]=c
    return key
def main():
    assert not (P/'inputs.json').exists();assert sha(P/'engine.py')==sha(P.parent/'bag_text_recovery/engine.py') and sha(P/'worker.py')==sha(P.parent/'bag_text_recovery/worker.py')
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);full=list(actual.values());lengths=list(map(len,full));assert sum(lengths)==1036 and sum(map(len,prefix(full)))==679;model=build_model('en_letters');reserved=model['values'][8*len(model['values'])//10:];sources=[]
    for j,offset in enumerate((36000,37500)):
        plain=reserved[offset:offset+1027].tolist();assert len(plain)==1027;freq=Counter(plain);groups=[1]*26
        while sum(groups)<83:c=max(range(26),key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
        rng=random.Random(172001+j);labels=list(range(83));rng.shuffle(labels);pools=[];F=[-1]*83;at=0
        for c,L in enumerate(groups):
            pool=sorted(labels[at:at+L]);at+=L;pools.append(pool)
            for v in pool:F[v]=c
        raw=[];texts=[];phases=[];at=0
        for n in lengths:
            seq=plain[at:at+n-1];at+=n-1;row=[rng.randrange(83)];queues=[];ts=[]
            for pool in pools:perm=rng.sample(pool,len(pool));t=rng.randrange(len(pool));queues.append(perm[:t]);ts.append(t)
            for c in seq:
                if not queues[c]:queues[c]=rng.sample(pools[c],len(pools[c]))
                row.append(queues[c].pop(0))
            raw.append(row);texts.append(seq);phases.append(ts)
        rename=list(range(83));random.Random(172101+j).shuffle(rename);conjF=[-1]*83
        for v in range(83):conjF[rename[v]]=F[v]
        sources.append({'seed':172001+j,'offset':offset,'groups':groups,'pools':pools,'F':F,'raw':raw,'plain_body':texts,'phases':phases,'external_headers':[row[0] for row in raw],'rename':rename,'conjugate_raw':[[rename[v] for v in row] for row in raw],'conjugate_F':conjF,'key_sha256':digest([F,phases]),'plain_body_sha256':digest(texts)})
    maskpath=ROOT/'results/conditional_gap.json';assert sha(maskpath)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';masks=json.loads(maskpath.read_text())['mask_fixed_indices'];H={row[0] for row in full};controls=[]
    for j in range(16):
        seed=int.from_bytes(hashlib.sha256(f'N172|matched|{j}'.encode()).digest()[:4],'big')&0x7fffffff;rng=random.Random(seed);perms={};rows=[]
        for name,row in actual.items():
            cut=2*len(row)//3;A=Counter(row[:cut]);B=Counter(row[cut:]);fixed=H|{row[t] for t in masks[name]};groups=defaultdict(list);perm=list(range(83))
            for v in range(83):
                if v not in fixed:groups[(A[v],B[v])].append(v)
            for _,members in sorted(groups.items()):
                for a,b in zip(members,rng.sample(members,len(members))):perm[a]=b
            out=[perm[v] for v in row];assert out[0]==row[0] and Counter(out[1:cut])==Counter(row[1:cut]) and Counter(out[cut:])==B;rows.append(out);perms[name]=perm
        controls.append({'name':'matched'+str(j),'seed':seed,'rows':rows,'permutations':perms,'changed_cells':sum(a!=b for row,out in zip(full,rows) for a,b in zip(row,out)),'raw_sha256':digest(rows)})
    np.savez_compressed(P/'model.npz',quad=model['quad_scores'],p1=model['unigrams'],mono=monogram_table(679,model['unigrams']));limits={'states':50000,'new_predicates':200000,'queries':10000000,'seconds':120};cases=[]
    for j,source in enumerate(sources):
        for kind in ('original','conjugate'):
            rows=source['raw'] if kind=='original' else source['conjugate_raw'];training=prefix(rows);part=solver.solve(training,83,26,limits);assert part['status']=='SAT';bag.validate(part,training,83,26,not part['nodes']);raw,starts,ns=layout(training);path=P/f'plant{j}_{kind}.npz';np.savez_compressed(path,raw=raw,starts=starts,lengths=ns,grams=windows(training),counts=np.bincount(raw,minlength=83));cases.append({'name':f'plant{j}_{kind}','input_npz':path.name,'input_sha256':sha(path),'partition':part})
    fixtures=[];rng=random.Random(170800)
    for j in range(1024):
        n=3+j%5;A=2+j%3;key=[rng.randrange(A) for _ in range(n)];rows=[[rng.randrange(n) for _ in range(8)] for _ in range(2)];raw,starts,ns=layout(rows);answers=[bool(pool_valid(np.array(key,np.int64),c,raw,starts,ns)) for c in range(A)];assert answers==[not any(v==c for v in key) or all(bag.phase_sets(rows,{v for v in range(n) if key[v]==c})) for c in range(A)];fixtures.append({'key':key,'rows':rows,'answers':answers})
    z=np.load(P/cases[0]['input_npz']);initial=initialize(cases[0]['partition']['pools'],0);trace=anneal(initial,z['raw'],z['starts'],z['lengths'],z['grams'],z['counts'],model['quad_scores'],monogram_table(679,model['unigrams']),256,170850,True);np.savez_compressed(P/'trace.npz',initial=initial,best_score=np.array(trace[0]),best_key=trace[1],final_score=np.array(trace[2]),final_key=trace[3],attempts=trace[4],outcomes=trace[5],trials=trace[6],states=trace[7],flags=trace[8],values=trace[9])
    sanity=model['values'][7*len(model['values'])//10:7*len(model['values'])//10+1027];segments=[];at=0
    for n in lengths:segments.append(sanity[at:at+n-1]);at+=n-1
    true=score_segments(segments,model)['total'];constants=[score_segments([[c]*(n-1) for n in lengths],model)['total'] for c in range(26)];rng=np.random.RandomState(170860);sample=[rng.choice(26,n-1,p=model['unigrams']) for n in lengths];assert true>max(constants+[score_segments(sample,model)['total']])
    mutant=[[(row[0]+1)%83]+row[1:] for row in full];assert prefix(mutant)==prefix(full);wrong=[2*(n-1)//3 for n in lengths];correct=[2*n//3-1 for n in lengths];assert wrong!=correct
    deps=[ROOT/'data/corpus.json',maskpath,P/'PROTOCOL.md',Path(__file__),P/'engine.py',P.parent/'bag_partition/solve.py',P.parent/'bag_partition/check.py',P.parent/'homophonic_language/language.py',P.parent/'homophonic_language/check.py',P.parent/'homophonic_language/resources/en.txt'];out={'coordinates':'full[1:floor(2*n/3)); body b=fullpos-1','names':names,'lengths':lengths,'actual_full_sha256':digest(full),'sources':sources,'cases':cases,'controls':controls,'fixtures':fixtures,'coordinate_checks':{'correct_prefix_lengths':correct,'wrong_bodycut_lengths':wrong,'header_mutation_invariant':True},'model':{'alphabet':model['alphabet'],'normalized_sha256':model['normalized_sha256'],'model_sha256':model['model_sha256'],'npz_sha256':sha(P/'model.npz'),'sanity_true':true,'sanity_best_constant':max(constants)},'trace_sha256':sha(P/'trace.npz'),'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in deps},'runtime':{'numpy':np.__version__,'numba':numba.__version__},'restarts':8,'proposals':250000,'seconds':600};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'sources':2,'cases':4,'controls_changed_cells':[c['changed_cells'] for c in controls],'trace_attempts':trace[4].tolist(),'trace_outcomes':trace[5].tolist(),'body_prefix_cells':679,'body_suffix_cells':348}))
if __name__=='__main__':main()
