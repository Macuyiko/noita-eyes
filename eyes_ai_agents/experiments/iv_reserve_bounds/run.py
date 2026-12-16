import hashlib,importlib.util,itertools,json,math,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
digest=lambda x:hashlib.sha256(pack(x)).hexdigest()
spec=importlib.util.spec_from_file_location('fixed_codec',ROOT/'experiments/fixed_top_iv/codec.py');codec=importlib.util.module_from_spec(spec);spec.loader.exec_module(codec)

def physical(C,h,a,selectors):
    D=C[:];i=D.index(h);D[0],D[i]=D[i],D[0];out=[h];tokens=[];m=len(C)-1
    for t,s in enumerate(selectors):
        tokens.append(C[1+(s-1-a*t)%m]);out.append(D[s]);D[0],D[s]=D[s],D[0]
        old=D[1:];D[1:]=[old[(j-a)%m] for j in range(m)]
    return out,tokens

def bounds(rows,u):
    streams=[codec.decode(row,u) for row in rows];times={x:set() for x in range(83) if x!=u}
    for row,s in zip(rows,streams):
        for t,x in enumerate(s[:2*len(row)//3-1]):times[x].add(t)
    coverage=sorted(x for x,T in times.items() if T);classes={}
    for g in (1,2,41,82):
        L=82//g;counts={x:len({t%L for t in T}) for x,T in times.items()};x=min(counts,key=lambda x:(-counts[x],x));lo=max((len(coverage)+L-1)//L,counts[x])
        classes[str(g)]={'orbit_length':L,'coverage_lower_bound':(len(coverage)+L-1)//L,'temporal_lower_bound':counts[x],'witness_token':x,'witness_times':sorted(times[x]),'lower_bound':lo,'status':'EXCLUDED_BOUND' if lo>30 else 'UNKNOWN'}
    return {'head':u,'full_streams_sha256':digest(streams),'prefix_coverage':coverage,'classes':classes,'stride_lower_bounds':[classes[str(math.gcd(a,82))]['lower_bound'] for a in range(82)],'stride_status':[classes[str(math.gcd(a,82))]['status'] for a in range(82)]}

def main():
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads((ROOT/'data/corpus.json').read_text());names=corpus['names'];rows=[corpus['full'][n] for n in names];lengths=list(map(len,rows));assert sum(lengths)==1036
    receipt=hashlib.sha256();cases=cells=0
    for n in range(2,6):
        for C0 in itertools.permutations(range(n)):
            C=list(C0)
            for h in range(n):
                for a in range(n-1):
                    for ss in itertools.product(range(1,n),repeat=3):
                        full,tokens=physical(C,h,a,ss);assert codec.decode(full,C[0],n)==tokens
                        receipt.update(pack([C,h,a,list(ss),full,tokens])+b'\n');cases+=1;cells+=3
    units=[v for v in range(82) if math.gcd(v,82)==1];conjugacy=[]
    for a in range(82):
        g=math.gcd(a,82);b=0 if g==82 else g;v=next(v for v in units if v*a%82==b);assert all((v*((q+a*t)%82))%82==(v*q+b*t)%82 for q in range(82) for t in range(82));conjugacy.append([a,g,v,b])
    plants=[]
    for k in range(32):
        rng=random.Random(183001+k);C=list(range(83));rng.shuffle(C);a=(0,1,2,41)[k%4];S=sorted(rng.sample(range(1,83),30));rr=[];selectors=[]
        for N in lengths:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];raw,tokens=physical(C,h,a,ss);assert codec.decode(raw,C[0])==tokens;rr.append(raw);selectors.append(ss)
        b=bounds(rr,C[0]);assert b['stride_lower_bounds'][a]<=30
        plants.append({'seed':183001+k,'deck':C,'stride':a,'selectors':S,'rows':rr,'selected_ranks':selectors,'key_sha256':digest([C,a,S]),'true_head_bounds':b})
    # All mechanics and supplied-key gates completed before target/control bounds.
    source=json.loads((ROOT/'experiments/finnish_fixed_top/inputs.json').read_text());assert len(source['controls'])==16 and all(c['admitted'] for c in source['controls'])
    rng=random.Random(183999);pi=list(range(83));rng.shuffle(pi);datasets=[('actual',rows)]+[(c['name'],c['rows']) for c in source['controls']]+[('global',[ [pi[x] for x in row] for row in rows])]
    results=[]
    for label,rr in datasets:
        heads=[bounds(rr,u) for u in range(83)];summary={str(g):{'excluded_heads':sum(h['classes'][str(g)]['status']=='EXCLUDED_BOUND' for h in heads),'lower_range':[min(h['classes'][str(g)]['lower_bound'] for h in heads),max(h['classes'][str(g)]['lower_bound'] for h in heads)]} for g in (1,2,41,82)}
        results.append({'name':label,'rows_sha256':digest(rr),'heads':heads,'summary':summary})
        print(label,summary,flush=True)
    out={'status':'COMPLETE_N183_NECESSARY_BOUNDS','coordinates':'full[1:floor(2*n/3)); t=fullpos-1','full_cells':1036,'prefix_cells':679,'suffix_unused':348,'tiny_cases':cases,'tiny_cells':cells,'tiny_receipt_sha256':receipt.hexdigest(),'conjugacy':conjugacy,'plants':plants,'global_permutation':pi,'results':results,'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',ROOT/'experiments/fixed_top_iv/codec.py',ROOT/'experiments/finnish_fixed_top/inputs.json',P/'PROTOCOL.md',P/'run.py')}}
    (P/'report.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8');print('Mechanics:',cases,cells,receipt.hexdigest(),flush=True)
if __name__=='__main__':main()
