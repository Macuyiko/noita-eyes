import hashlib,itertools,json,random,sys
from collections import Counter,defaultdict
from pathlib import Path
import numba,numpy as np
from codec import base,decode,encode
from engine import anneal
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.language import build_model,monogram_table,score_segments,windows,digest
MODES=('fi_letters','fi_space');sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def physical(C,h,rs):
    D=C[:];j=C.index(h);D[0],D[j]=D[j],D[0];raw=[h]
    for r in rs:assert r!=0;raw.append(D[r]);D[0],D[r]=D[r],D[0]
    return raw
def tau(x,u,h):return h if x==u else (u if x==h else x)
def oracle(full,plain,part):
    bs=[base(row) for row in full];good=[]
    for u in range(83):
        mapping={};ok=True
        for raw,b,text in zip(full,bs,plain):
            cut=2*len(raw)//3-1 if part=='prefix' else len(b)
            for t,x in enumerate(b[:cut]):
                c=raw[0] if x==u else x
                if c in mapping and mapping[c]!=text[t]:ok=False;break
                mapping[c]=text[t]
            if not ok:break
        if ok:good.append(u)
    return good
def main():
    assert not (P/'inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);full=list(actual.values());lengths=list(map(len,full));assert sum(lengths)==1036;words=0
    for n in range(2,6):
        for C in itertools.permutations(range(n)):
            for iv in range(n):
                for rs in itertools.product(range(1,n),repeat=4):
                    raw=physical(list(C),C[iv],rs);codes=[C[r] for r in rs];assert decode(raw,C[0],n)==codes and encode(C[0],C[iv],codes,n)==raw;words+=1
    assert words==161668
    try:base([0,0],3);assert False
    except ValueError:pass
    try:encode(1,0,[1],3);assert False
    except ValueError:pass
    known=[]
    for j in range(16):
        rng=random.Random(182300+j);C=rng.sample(list(range(83)),83);u=C[0];glob=rng.sample(list(range(83)),83);rows=[];rsall=[];perms=[]
        for n in lengths:
            h=rng.randrange(83);rs=[rng.randrange(1,83) for _ in range(n-1)];raw=physical(C,h,rs);codes=[C[r] for r in rs];assert decode(raw,u)==codes and encode(u,h,codes)==raw and decode([glob[v] for v in raw],glob[u])==[glob[v] for v in codes];others=[v for v in range(83) if v!=h];images=rng.sample(others,len(others));perm=list(range(83))
            for a,b in zip(others,images):perm[a]=b
            assert decode([perm[v] for v in raw],u)==[tau(perm[tau(x,u,h)],u,h) for x in codes];rows.append(raw);rsall.append(rs);perms.append(perm)
        known.append({'seed':182300+j,'C':C,'rows':rows,'physical_selectors':rsall,'global_map':glob,'per_panel_maps':perms})
    models={mode:build_model(mode) for mode in MODES};sources={};modelmeta={};traces={}
    for mi,mode in enumerate(MODES):
        model=models[mode];A=model['size'];reserved=model['values'][8*len(model['values'])//10:];ss=[]
        for j,offset in enumerate((12000,13500)):
            plain=reserved[offset:offset+1027].tolist();assert len(plain)==1027,'UNKNOWN_UNAVAILABLE_SOURCE_NO_REPLACEMENT';freq=Counter(plain);rng=random.Random(182001+10000*mi+j);C=rng.sample(list(range(83)),83);u=C[0];labels=[v for v in range(83) if v!=u];rng.shuffle(labels);groups=[2]*A
            while sum(groups)<82:c=max(range(A),key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
            F=[-1]*83;pools=[];at=0
            for c,L in enumerate(groups):
                pool=sorted(labels[at:at+L]);at+=L;pools.append(pool)
                for v in pool:F[v]=c
            H=[F[v] for v in C];raw=[];texts=[];carriers=[];selectors=[];at=0
            for n in lengths:
                text=plain[at:at+n-1];at+=n-1;h=rng.randrange(83);xs=[rng.choice(pools[c]) for c in text];rs=[C.index(x) for x in xs];row=physical(C,h,rs);assert decode(row,u)==xs and encode(u,h,xs)==row and all(a!=b for a,b in zip(row,row[1:]));raw.append(row);texts.append(text);carriers.append(xs);selectors.append(rs)
            rename=list(range(83));random.Random(182101+10000*mi+j).shuffle(rename);conjF=[-1]*83
            for v in range(83):conjF[rename[v]]=F[v]
            pref=oracle(raw,texts,'prefix');whole=oracle(raw,texts,'full');assert u in pref and u in whole;ss.append({'seed':182001+10000*mi+j,'offset':offset,'C':C,'u':u,'F':F,'H':H,'groups':groups,'pools':pools,'raw':raw,'plain_body':texts,'carriers':carriers,'physical_selectors':selectors,'rename':rename,'conjugate_u':rename[u],'conjugate_F':conjF,'conjugate_raw':[[rename[v] for v in row] for row in raw],'prefix_knowntext_head_oracle':pref,'full_knowntext_head_oracle':whole,'normalized_key_sha256':digest([u,[None if v==u else F[v] for v in range(83)]]),'physical_key_sha256':digest([C,H]),'plain_body_sha256':digest(texts)})
        sources[mode]=ss;mp=P/(mode+'_model.npz');np.savez_compressed(mp,quad=model['quad_scores'],p1=model['unigrams'],mono=monogram_table(679,model['unigrams']));sanity=model['values'][7*len(model['values'])//10:7*len(model['values'])//10+1027];parts=[];at=0
        for n in lengths:parts.append(sanity[at:at+n-1]);at+=n-1
        value=score_segments(parts,model)['total'];constants=[score_segments([[c]*(n-1) for n in lengths],model)['total'] for c in range(A)];rng=np.random.RandomState(182860+10000*mi);unigram=[rng.choice(A,n-1,p=model['unigrams']) for n in lengths];assert value>max(constants+[score_segments(unigram,model)['total']]);modelmeta[mode]={'alphabet':model['alphabet'],'normalized_sha256':model['normalized_sha256'],'model_sha256':model['model_sha256'],'npz_path':mp.name,'npz_sha256':sha(mp),'sanity_true':value,'sanity_best_constant':max(constants)}
    bs=[base(row) for row in full];maskpath=ROOT/'results/conditional_gap.json';assert sha(maskpath)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';masks=json.loads(maskpath.read_text())['mask_fixed_indices'];controls=[];seen={digest(full)}
    for j in range(16):
        seed=int.from_bytes(hashlib.sha256(f'N182|joint|{j}'.encode()).digest()[:4],'big')&0x7fffffff;rng=random.Random(seed);rows=[];perms={};common={};conflict=False
        for (name,row),b in zip(actual.items(),bs):
            cut=2*len(row)//3;A=Counter(row[:cut]);B=Counter(row[cut:]);U=Counter(b[:cut-1]);V=Counter(b[cut-1:]);fixed={row[0]}|{row[t] for t in masks[name]}|{b[t-1] for t in masks[name] if t>0};groups=defaultdict(list);perm=list(range(83))
            for v in range(83):
                if v not in fixed:groups[(A[v],B[v],U[v],V[v])].append(v)
            for _,members in sorted(groups.items()):
                for a,z in zip(members,rng.sample(members,len(members))):perm[a]=z
            out=[perm[v] for v in row];nb=base(out);assert nb==[perm[v] for v in b] and out[0]==row[0] and Counter(out[:cut])==A and Counter(out[cut:])==B and Counter(nb[:cut-1])==U and Counter(nb[cut-1:])==V
            for u in range(83):
                oldc=[row[0] if x==u else x for x in b];newc=[row[0] if x==u else x for x in nb];assert Counter(oldc[:cut-1])==Counter(newc[:cut-1]) and Counter(oldc[cut-1:])==Counter(newc[cut-1:]) and all(oldc[t-1]==newc[t-1] for t in masks[name] if t>0)
            for a,z in zip(row,out):
                if a in common and common[a]!=z:conflict=True
                common[a]=z
            rows.append(out);perms[name]=perm
        changed=sum(a!=b for row,out in zip(full,rows) for a,b in zip(row,out));hh=digest(rows);glob=not conflict and len(set(common.values()))==len(common);reason='IDENTITY' if changed==0 else ('DUPLICATE' if hh in seen else ('GLOBAL_EQUIVALENCE' if glob else None));seen.add(hh);controls.append({'name':'joint'+str(j),'seed':seed,'rows':rows,'permutations':perms,'changed_cells':changed,'raw_sha256':hh,'admitted':reason is None,'skip_reason':reason})
    geometries={}
    def geometry(name,rows):
        baseprefix=[base(row[:2*len(row)//3]) for row in rows];assert all(b==base(row)[:2*len(row)//3-1] for row,b in zip(rows,baseprefix));ns=np.array(list(map(len,baseprefix)),np.int64);carriers=[];grams=[];counts=[]
        for u in range(83):
            rr=[[row[0] if b==u else b for b in bb] for row,bb in zip(rows,baseprefix)];flat=np.array([v for r in rr for v in r],np.int64);assert len(flat)==679 and u not in flat;carriers.append(flat);grams.append(windows(rr));counts.append(np.bincount(flat,minlength=83))
        path=P/(name+'.npz');np.savez_compressed(path,base=np.array([v for row in baseprefix for v in row],np.int64),headers=np.array([row[0] for row in rows],np.int64),starts=np.r_[0,np.cumsum(ns)[:-1]].astype(np.int64),lengths=ns,carriers_by_head=np.array(carriers),grams_by_head=np.array(grams),counts_by_head=np.array(counts));geometries[name]={'name':name,'path':path.name,'sha256':sha(path)}
    for mode in MODES:
        for j,p in enumerate(sources[mode]):
            geometry(f'{mode}_p{j}_original',p['raw']);geometry(f'{mode}_p{j}_conjugate',p['conjugate_raw'])
    geometry('target',full)
    for c in controls:
        if c['admitted']:geometry(c['name'],c['rows'])
    for mi,mode in enumerate(MODES):
        model=models[mode];z=np.load(P/geometries[f'{mode}_p0_original']['path']);rng=random.Random(182700+10000*mi);u=rng.randrange(83);F=np.array(rng.choices(range(model['size']),weights=model['unigrams'],k=83),np.int64);t=anneal(F,u,z['grams_by_head'],z['counts_by_head'],model['quad_scores'],monogram_table(679,model['unigrams']),512,182850+10000*mi,True);path=P/(mode+'_trace.npz');np.savez_compressed(path,initial=F,initial_head=np.array(u),best_score=np.array(t[0]),best_key=t[1],best_head=np.array(t[2]),final_score=np.array(t[3]),final_key=t[4],final_head=np.array(t[5]),attempts=t[6],outcomes=t[7],trials=t[8],states=t[9],heads=t[10],flags=t[11],values=t[12]);traces[mode]={'path':path.name,'sha256':sha(path),'attempts':t[6].tolist(),'outcomes':t[7].tolist()}
    deps=[ROOT/'data/corpus.json',maskpath,P/'PROTOCOL.md',P/'setup.py',P/'copy_map.json',P.parent/'fixed_top_iv/audit.json',Path(__file__),P/'codec.py',P/'engine.py',P.parent/'homophonic_language/language.py',P.parent/'homophonic_language/check.py',P.parent/'homophonic_language/resources/fi.txt'];out={'modes':list(MODES),'names':names,'lengths':lengths,'coordinates':'full[1:floor(2*n/3)); body b=fullpos-1; continuous state/IV firstcell','actual_full_sha256':digest(full),'actual_base_carriers':bs,'mechanics':{'tiny_words':words,'tiny_body_cells':4*words,'known':known,'forbidden_cases':2},'sources':sources,'models':modelmeta,'controls':controls,'geometries':geometries,'traces':traces,'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in deps},'runtime':{'numpy':np.__version__,'numba':numba.__version__},'restarts':12,'proposals':500000,'seconds':600};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'modes':list(MODES),'mechanics_words':words,'controls_admitted':sum(c['admitted'] for c in controls),'changes':[c['changed_cells'] for c in controls],'source_prefix_head_oracles':{m:[p['prefix_knowntext_head_oracle'] for p in sources[m]] for m in MODES},'traces':traces}))
if __name__=='__main__':main()
