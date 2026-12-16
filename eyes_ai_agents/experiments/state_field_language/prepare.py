import hashlib,json,random,sys
from collections import Counter
from pathlib import Path
import numpy as np,numba
from engine import anneal
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.language import build_model,monogram_table,windows,score_segments,digest
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def decode(row):
    R=list(range(83));u=row[1];top=u;out=[]
    for c in row[2:]:
        if c==top:raise ValueError('REPEAT')
        x=R[c];out.append(x);R[top]=x;R[c]=u;top=c
    return out
def main():
    assert not (P/'inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);full=list(actual.values());lengths=list(map(len,full));assert sum(lengths)==1036 and {r[1] for r in full}=={66}
    model=build_model('en_letters');reserved=model['values'][8*len(model['values'])//10:];sources=[]
    for j,offset in enumerate((54000,55500)):
        text=reserved[offset:offset+1018].tolist();assert len(text)==1018;freq=Counter(text);groups=[2]*26
        for _ in range(30):c=max(range(26),key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
        rng=random.Random(176001+j);C=rng.sample(list(range(83)),83);u=C[0];labels=[v for v in range(83) if v!=u];rng.shuffle(labels);F=[0]*83;pools=[];at=0
        for c,L in enumerate(groups):
            pool=sorted(labels[at:at+L]);at+=L;pools.append(pool)
            for v in pool:F[v]=c
        raw=[];plain=[];carriers=[];positions=[];at=0
        for n in lengths:
            seq=text[at:at+n-2];at+=n-2;h=rng.randrange(83);codes=[rng.choice(pools[c]) for c in seq];D=C[:];row=[h,u];rs=[]
            for x in codes:
                r=C.index(x);rs.append(r);row.append(D[r]);D[0],D[r]=D[r],D[0]
            assert decode(row)==codes;raw.append(row);plain.append(seq);carriers.append(codes);positions.append(rs)
        rename=list(range(83));random.Random(176101+j).shuffle(rename);conjF=[0]*83
        for v in range(83):conjF[rename[v]]=F[v]
        key=F[:];key[u]=None
        sources.append({'seed':176001+j,'offset':offset,'C':C,'u':u,'groups':groups,'pools':pools,'F':F,'raw':raw,'plain_body':plain,'carriers':carriers,'physical_selectors':positions,'rename':rename,'conjugate_raw':[[rename[v] for v in row] for row in raw],'conjugate_F':conjF,'decoder_key_sha256':digest([u,key]),'physical_key_sha256':digest([C,[F[x] for x in C]]),'plaintext_sha256':digest(plain)})
    prior=ROOT/'experiments/fixed_top_iv/inputs.json';controls=json.loads(prior.read_text())['controls'];assert len(controls)==16 and all(c['admitted'] for c in controls)
    np.savez_compressed(P/'model.npz',quad=model['quad_scores'],p1=model['unigrams'],mono=monogram_table(670,model['unigrams']));cases=[]
    def case(name,rows):
        body=[decode(row[:2*len(row)//3]) for row in rows];ns=np.array(list(map(len,body)),np.int64);x=np.array([v for row in body for v in row],np.int64);assert len(x)==670;path=P/(name+'.npz');np.savez_compressed(path,carriers=x,starts=np.r_[0,np.cumsum(ns)[:-1]].astype(np.int64),lengths=ns,grams=windows(body),counts=np.bincount(x,minlength=83));cases.append({'name':name,'input_npz':path.name,'input_sha256':sha(path)})
    for j,s in enumerate(sources):case(f'plant{j}_original',s['raw']);case(f'plant{j}_conjugate',s['conjugate_raw'])
    case('target',full)
    for c in controls:case(c['name'],c['rows'])
    z=np.load(P/cases[0]['input_npz']);initial=np.array(random.Random(176700).choices(range(26),weights=model['unigrams'],k=83),np.int64);tr=anneal(initial,z['grams'],z['counts'],model['quad_scores'],monogram_table(670,model['unigrams']),256,176850,True)
    np.savez_compressed(P/'trace.npz',initial=initial,best_score=np.array(tr[0]),best_key=tr[1],final_score=np.array(tr[2]),final_key=tr[3],attempts=tr[4],outcomes=tr[5],trials=tr[6],states=tr[7],flags=tr[8],values=tr[9])
    sane=model['values'][7*len(model['values'])//10:7*len(model['values'])//10+1018];parts=[];at=0
    for n in lengths:parts.append(sane[at:at+n-2]);at+=n-2
    true=score_segments(parts,model)['total'];constant=max(score_segments([[c]*(n-2) for n in lengths],model)['total'] for c in range(26));rng=np.random.RandomState(176860);randomscore=score_segments([rng.choice(26,n-2,p=model['unigrams']) for n in lengths],model)['total'];assert true>max(constant,randomscore)
    deps=[ROOT/'data/corpus.json',ROOT/'results/conditional_gap.json',prior,ROOT/'experiments/state_field_framing/audit.json',ROOT/'experiments/state_field_framing/check.py',P/'PROTOCOL.md',Path(__file__),P/'engine.py',P/'worker.py',P.parent/'homophonic_language/language.py',P.parent/'homophonic_language/check.py',P.parent/'homophonic_language/resources/en.txt']
    out={'names':names,'lengths':lengths,'actual_full_sha256':digest(full),'sources':sources,'controls_sha256':digest(controls),'cases':cases,'trace_sha256':sha(P/'trace.npz'),'model':{'alphabet':model['alphabet'],'normalized_sha256':model['normalized_sha256'],'model_sha256':model['model_sha256'],'npz_sha256':sha(P/'model.npz'),'sanity_true':true,'sanity_constant':constant,'sanity_random':randomscore},'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in deps},'runtime':{'numpy':np.__version__,'numba':numba.__version__},'coordinates':'full[2:floor(2*n/3)); b=fullpos-2; continuous state','restarts':8,'proposals':250000,'seconds':600}
    (P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'cases':len(cases),'body':1018,'prefix':670,'suffix':348,'trace_attempts':tr[4].tolist(),'trace_outcomes':tr[5].tolist()}))
if __name__=='__main__':main()
