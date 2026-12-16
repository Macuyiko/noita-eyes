import hashlib,itertools,json,random,sys
from collections import Counter,defaultdict
from pathlib import Path
import numba,numpy as np
from codec import decode,encode
from engine import anneal
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.language import build_model,monogram_table,score_segments,windows,digest
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def physical(C,p,positions):
    deck=C[:];full=[deck[p]]
    for r in positions:assert r!=p;full.append(deck[r]);deck[p],deck[r]=deck[r],deck[p]
    return full
def initial(p1,r):return np.array(random.Random(173700+r).choices(range(26),weights=p1,k=83),np.int64)
def main():
    assert not (P/'inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);full=list(actual.values());lengths=list(map(len,full));assert sum(lengths)==1036;tinywords=0;tinycells=0
    for n in range(2,6):
        for C0 in itertools.permutations(range(n)):
            C=list(C0)
            for p in range(n):
                for positions in itertools.product([r for r in range(n) if r!=p],repeat=4):
                    raw=physical(C,p,positions);codes=[C[r] for r in positions];assert decode(raw,n)==codes and encode(C[p],codes,n)==raw and all(a!=b for a,b in zip(raw,raw[1:]));tinywords+=1;tinycells+=4
    assert (tinywords,tinycells)==(161668,646672)
    try:decode([0,0],3);assert False
    except ValueError:pass
    try:encode(1,[1],3);assert False
    except ValueError:pass
    known=[]
    for j in range(16):
        rng=random.Random(173300+j);C=rng.sample(list(range(83)),83);rows=[];positions=[];globalmap=rng.sample(list(range(83)),83);perms=[]
        for n in lengths:
            h=rng.randrange(83);p=C.index(h);rs=[rng.choice([r for r in range(83) if r!=p]) for _ in range(n-1)];raw=physical(C,p,rs);codes=[C[r] for r in rs];assert decode(raw)==codes and encode(h,codes)==raw;others=[v for v in range(83) if v!=h];images=rng.sample(others,len(others));perm=list(range(83))
            for a,b in zip(others,images):perm[a]=b
            assert decode([globalmap[v] for v in raw])==[globalmap[v] for v in codes] and decode([perm[v] for v in raw])==[perm[v] for v in codes];rows.append(raw);positions.append(rs);perms.append(perm)
        known.append({'seed':173300+j,'C':C,'rows':rows,'physical_selectors':positions,'global_map':globalmap,'per_panel_maps':perms})
    model=build_model('en_letters');reserved=model['values'][8*len(model['values'])//10:];sources=[]
    for j,offset in enumerate((42000,43500)):
        text=reserved[offset:offset+1027].tolist();assert len(text)==1027;freq=Counter(text);groups=[2]*26
        while sum(groups)<83:c=max(range(26),key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
        rng=random.Random(173001+j);labels=list(range(83));rng.shuffle(labels);F=[-1]*83;pools=[];at=0
        for c,L in enumerate(groups):
            pool=sorted(labels[at:at+L]);at+=L;pools.append(pool)
            for v in pool:F[v]=c
        C=rng.sample(list(range(83)),83);H=[F[c] for c in C];raw=[];plain=[];carriers=[];selectors=[];at=0
        for n in lengths:
            seq=text[at:at+n-1];at+=n-1;h=rng.randrange(83);p=C.index(h);codes=[rng.choice([x for x in pools[c] if x!=h]) for c in seq];rs=[C.index(x) for x in codes];row=physical(C,p,rs);assert decode(row)==codes and encode(h,codes)==row;raw.append(row);plain.append(seq);carriers.append(codes);selectors.append(rs)
        rename=list(range(83));random.Random(173101+j).shuffle(rename);conjF=[-1]*83
        for v in range(83):conjF[rename[v]]=F[v]
        sources.append({'seed':173001+j,'offset':offset,'groups':groups,'pools':pools,'F':F,'C':C,'H':H,'raw':raw,'plain_body':plain,'carriers':carriers,'physical_selectors':selectors,'rename':rename,'conjugate_raw':[[rename[v] for v in row] for row in raw],'conjugate_F':conjF,'normalized_key_sha256':digest(F),'physical_key_sha256':digest([C,H]),'plain_body_sha256':digest(plain)})
    actualcodes=[decode(row) for row in full];maskpath=ROOT/'results/conditional_gap.json';assert sha(maskpath)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';masks=json.loads(maskpath.read_text())['mask_fixed_indices'];controls=[];seen={digest(full)}
    for j in range(16):
        seed=int.from_bytes(hashlib.sha256(f'N173|joint|{j}'.encode()).digest()[:4],'big')&0x7fffffff;rng=random.Random(seed);rows=[];perms={};common={};conflict=False
        for (name,row),codes in zip(actual.items(),actualcodes):
            cut=2*len(row)//3;A=Counter(row[:cut]);B=Counter(row[cut:]);U=Counter(codes[:cut-1]);V=Counter(codes[cut-1:]);fixed={row[0]}|{row[t] for t in masks[name]}|{codes[t-1] for t in masks[name] if t>0};groups=defaultdict(list);perm=list(range(83))
            for v in range(83):
                if v not in fixed:groups[(A[v],B[v],U[v],V[v])].append(v)
            for _,members in sorted(groups.items()):
                for a,b in zip(members,rng.sample(members,len(members))):perm[a]=b
            out=[perm[v] for v in row];newcodes=decode(out);assert newcodes==[perm[v] for v in codes] and out[0]==row[0] and Counter(newcodes[:cut-1])==U and Counter(newcodes[cut-1:])==V and Counter(out[:cut])==A and Counter(out[cut:])==B
            for a,b in zip(row,out):
                if a in common and common[a]!=b:conflict=True
                common[a]=b
            rows.append(out);perms[name]=perm
        changed=sum(a!=b for row,out in zip(full,rows) for a,b in zip(row,out));h=digest(rows);global_equivalent=not conflict and len(set(common.values()))==len(common);reason='IDENTITY' if changed==0 else ('DUPLICATE' if h in seen else ('GLOBAL_EQUIVALENCE' if global_equivalent else None));seen.add(h);controls.append({'name':'joint'+str(j),'seed':seed,'rows':rows,'permutations':perms,'changed_cells':changed,'raw_sha256':h,'admitted':reason is None,'skip_reason':reason})
    np.savez_compressed(P/'model.npz',quad=model['quad_scores'],p1=model['unigrams'],mono=monogram_table(679,model['unigrams']));cases=[]
    def case(name,rows):
        carriers=[decode(row[:2*len(row)//3]) for row in rows];assert all(codes==decode(row)[:2*len(row)//3-1] for row,codes in zip(rows,carriers));ns=np.array(list(map(len,carriers)),np.int64);x=np.array([v for row in carriers for v in row],np.int64);assert len(x)==679;path=P/(name+'.npz');np.savez_compressed(path,carriers=x,starts=np.r_[0,np.cumsum(ns)[:-1]].astype(np.int64),lengths=ns,grams=windows(carriers),counts=np.bincount(x,minlength=83));cases.append({'name':name,'input_npz':path.name,'input_sha256':sha(path)})
    for j,source in enumerate(sources):
        case(f'plant{j}_original',source['raw']);case(f'plant{j}_conjugate',source['conjugate_raw'])
    case('target',full)
    for c in controls:
        if c['admitted']:case(c['name'],c['rows'])
    z=np.load(P/cases[0]['input_npz']);start=initial(model['unigrams'],0);trace=anneal(start,z['grams'],z['counts'],model['quad_scores'],monogram_table(679,model['unigrams']),256,173850,True);np.savez_compressed(P/'trace.npz',initial=start,best_score=np.array(trace[0]),best_key=trace[1],final_score=np.array(trace[2]),final_key=trace[3],attempts=trace[4],outcomes=trace[5],trials=trace[6],states=trace[7],flags=trace[8],values=trace[9])
    sanity=model['values'][7*len(model['values'])//10:7*len(model['values'])//10+1027];parts=[];at=0
    for n in lengths:parts.append(sanity[at:at+n-1]);at+=n-1
    true=score_segments(parts,model)['total'];constants=[score_segments([[c]*(n-1) for n in lengths],model)['total'] for c in range(26)];rng=np.random.RandomState(173860);unigram=[rng.choice(26,n-1,p=model['unigrams']) for n in lengths];assert true>max(constants+[score_segments(unigram,model)['total']])
    deps=[ROOT/'data/corpus.json',maskpath,P/'PROTOCOL.md',Path(__file__),P/'codec.py',P/'engine.py',P.parent/'homophonic_language/language.py',P.parent/'homophonic_language/check.py',P.parent/'homophonic_language/resources/en.txt'];out={'names':names,'lengths':lengths,'coordinates':'full[1:floor(2*n/3)); carrier body b=fullpos-1; state continuous at suffix','actual_full_sha256':digest(full),'actual_carriers':actualcodes,'mechanics':{'tiny_words':tinywords,'tiny_body_cells':tinycells,'forbidden_cases':2,'known':known},'sources':sources,'controls':controls,'cases':cases,'model':{'alphabet':model['alphabet'],'normalized_sha256':model['normalized_sha256'],'model_sha256':model['model_sha256'],'npz_sha256':sha(P/'model.npz'),'sanity_true':true,'sanity_best_constant':max(constants)},'trace_sha256':sha(P/'trace.npz'),'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in deps},'runtime':{'numpy':np.__version__,'numba':numba.__version__},'restarts':8,'proposals':250000,'seconds':600};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'mechanics_words':tinywords,'mechanics_cells':tinycells,'joint_controls_admitted':sum(c['admitted'] for c in controls),'control_changes':[c['changed_cells'] for c in controls],'case_count':len(cases),'trace_attempts':trace[4].tolist(),'trace_outcomes':trace[5].tolist()}))
if __name__=='__main__':main()
