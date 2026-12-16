import array,copy,hashlib,importlib.util,itertools,json,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_scalar',P.parent/'progressive_assignment/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def profiles(rows,n):
    size=len(rows);H=[[[0]*n for _ in rows] for _ in rows];N=copy.deepcopy(H)
    for m in range(size):
        for k in range(m+1,size):
            counts=[];positions=[]
            for row in (rows[m],rows[k]):
                bins=[0]*n;byvalue={}
                for t,c in enumerate(row):bins[t%n]+=1;byvalue.setdefault(c,[]).append(t)
                counts.append(bins);positions.append(byvalue)
            for d in range(n):N[m][k][d]=sum(counts[0][t]*counts[1][(t+d)%n] for t in range(n))
            for c in positions[0].keys()&positions[1].keys():
                for t in positions[0][c]:
                    for u in positions[1][c]:H[m][k][(u-t)%n]+=1
            for d in range(n):N[k][m][(-d)%n]=N[m][k][d];H[k][m][(-d)%n]=H[m][k][d]
    W=[[[n*H[m][k][d]-N[m][k][d] for d in range(n)] for k in range(size)] for m in range(size)]
    return H,N,W

def score(W,B):return sum(W[m][k][(B[m]-B[k])%len(W[0][0])] for m in range(len(B)) for k in range(m+1,len(B)))

def grid(W,B,i,j):
    n=len(W[0][0]);others=[k for k in range(len(B)) if k not in (i,j)];constant=sum(W[k][l][(B[k]-B[l])%n] for k,l in itertools.combinations(others,2));U=[sum(W[i][k][(a-B[k])%n] for k in others) for a in range(n)];V=[sum(W[j][k][(a-B[k])%n] for k in others) for a in range(n)]
    values=[constant+U[a]+V[b]+W[i][j][(a-b)%n] for a in range(n) for b in range(n)];buf=array.array('q',values)
    if sys.byteorder!='little':buf.byteswap()
    return values,hashlib.sha256(buf.tobytes()).hexdigest()

def tiny(cases):
    assert len(cases)==16;cells=0
    for c in cases:
        _,_,W=profiles(c['rows'],5);values,_=grid(W,c['beta'],1,2)
        assert values==[v for row in c['grid'] for v in row]
        for a,b in itertools.product(range(5),repeat=2):assert values[a*5+b]==score(W,[0,a,b]);cells+=1
        assert c['plant']==[[c['plant_C'][(t+c['plant_beta'][m])%5] for t in range(10)] for m in range(3)];_,_,W=profiles(c['plant'],5);maximum=max(score(W,[0,a,b]) for a,b in itertools.product(range(5),repeat=2));keys=[[0,a,b] for a,b in itertools.product(range(5),repeat=2) if score(W,[0,a,b])==maximum];assert keys==[c['plant_beta']] and maximum==c['plant_max_score'];cells+=25
    return cells

def sources(src):
    cells=0
    for j,pair in enumerate(src['sources']):
        s=pair['original'];rng=random.Random(161001+j);q=list(range(83));rng.shuffle(q);off=q[0];q=[(v-off)%83 for v in q];B=[rng.randrange(83) for _ in src['lengths']];off=B[0];B=[(v-off)%83 for v in B];S=sorted(rng.sample(range(83),[26,37,26,37][j]));assert [s['q'],s['beta'],s['S']]==[q,B,S] and s['seed']==161001+j;C=sorted(range(83),key=lambda c:q[c])
        for m,length in enumerate(src['lengths']):
            wheel=C[B[m]:]+C[:B[m]];row=[];codes=[];last=None
            for _ in range(length):
                p=rng.choice([p for p in S if wheel[p]!=last]);last=wheel[p];row.append(last);codes.append(p);wheel=wheel[1:]+wheel[:1]
            assert row==s['raw'][m] and codes==s['codes'][m]
        rename=list(range(83));random.Random(161100+j).shuffle(rename);conj=pair['conjugate'];Q=[0]*83
        for c in range(83):Q[rename[c]]=q[c]
        off=Q[0];Q=[(v-off)%83 for v in Q]
        assert conj['rename_seed']==161100+j and conj['rename']==rename and conj['q']==Q and conj['beta']==B and conj['S']==sorted((p-off)%83 for p in S) and conj['raw']==[[rename[c] for c in row] for row in s['raw']] and conj['codes']==[[(p-off)%83 for p in row] for row in s['codes']]
        for key in (s,conj):
            assert key['key_sha256']==h.digest([key['q'],key['beta'],key['S']]) and [len(row) for row in key['raw']]==src['lengths'];C=sorted(range(83),key=lambda c:key['q'][c])
            for m,row in enumerate(key['raw']):
                wheel=C[key['beta'][m]:]+C[:key['beta'][m]]
                for t,c in enumerate(row):assert wheel[key['codes'][m][t]]==c;wheel=wheel[1:]+wheel[:1];cells+=1
                assert all(a!=b for a,b in zip(row,row[1:]))
    return cells

def verify(f,inp,cache,progress=False):
    assert set(inp)=={'n','prefixes','fit_seed','restarts','sweeps','seconds'} and (inp['n'],inp['fit_seed'],inp['restarts'],inp['sweeps'],inp['seconds'])==(83,161,64,16,600) and sum(map(len,inp['prefixes']))==688
    H,N,W=profiles(inp['prefixes'],83);assert f['H']==H and f['N']==N and f['weights']==W and f['status']=='COMPLETE_PHASE_BUDGET' and f['blocks']==28672 and f['grid_cells']==197521408 and len(f['restarts'])==64 and f['seconds']<600;rng=random.Random(161);pairs=list(itertools.combinations(range(1,9),2));blocks=0
    for ix,r in enumerate(f['restarts']):
        B=[0]+([0]*8 if ix==0 else [rng.randrange(83) for _ in range(8)]);assert r['restart']==ix and r['initial']==B and len(r['trace'])==448
        for j,t in enumerate(r['trace']):
            i,k=pairs[j%28];assert t['pair']==[i,k] and t['before_pair']==[B[i],B[k]];key=(tuple(B),i,k)
            if key not in cache:
                G,digest=grid(W,B,i,k);maximum=max(G);chosen=(B[i],B[k]) if G[83*B[i]+B[k]]==maximum else divmod(G.index(maximum),83);cache[key]=(digest,maximum,chosen)
            digest,maximum,chosen=cache[key];assert t['grid_sha256']==digest and t['score']==maximum and t['after_pair']==list(chosen);B[i],B[k]=chosen;blocks+=1
        assert r['beta']==B and r['score']==score(W,B)
        if progress and ix%16==0:print(json.dumps({'audit_restart':ix,'unique_grids':len(cache),'blocks':blocks}),flush=True)
    selected=min(f['restarts'],key=lambda x:(-x['score'],x['beta']));assert f['selected']=={'beta':selected['beta'],'score':selected['score']} and blocks==28672
    return W

def main():
    src=json.loads((P/'sources.json').read_text())
    for key,path in {'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','engine_sha256':P/'engine.py','source_helper_sha256':P.parent/'progressive_joint_recovery/prepare.py','corpus_sha256':ROOT/'data/corpus.json'}.items():assert src[key]==sha(path)
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(row) for row in actual.values()];tinycells=tiny(src['preflight']);cells=sources(src);summary=[];cache={};payload=[];prior=None
    for kind in ('original','conjugate'):
        ip=P/('0_'+kind+'_input.json');fp=P/('0_'+kind+'_fit.json');inp=json.loads(ip.read_text());f=json.loads(fp.read_text());truth=src['sources'][0][kind];assert inp['prefixes']==[row[:2*len(row)//3] for row in truth['raw']] and f['input_sha256']==sha(ip) and f['engine_sha256']==sha(P/'engine.py') and f['worker_sha256']==sha(P/'worker.py');W=verify(f,inp,cache,True)
        if prior:assert f['H']==prior['H'] and f['N']==prior['N'] and f['weights']==prior['weights'] and f['restarts']==prior['restarts'] and f['selected']==prior['selected']
        prior=f;B=f['selected']['beta'];T=truth['beta'];true_score=score(W,T);prefix_hits_selected=sum(f['H'][m][k][(B[m]-B[k])%83] for m,k in itertools.combinations(range(9),2));prefix_hits_truth=sum(f['H'][m][k][(T[m]-T[k])%83] for m,k in itertools.combinations(range(9),2))
        # Keep suffix positions in the original coordinate system, not reset clocks.
        shifted=[]
        for row in truth['raw']:
            cut=2*len(row)//3;shifted.append([(t,c) for t,c in enumerate(row) if t>=cut])
        def suffix_score(beta):
            hits=opportunities=0
            for m,k in itertools.combinations(range(9),2):
                for t,c in shifted[m]:
                    for u,d in shifted[k]:
                        if (t+beta[m]-u-beta[k])%83==0:opportunities+=1;hits+=c==d
            return {'hits':hits,'opportunities':opportunities,'score':83*hits-opportunities}
        summary.append({'kind':kind,'selected_beta':B,'true_beta':T,'coordinates_correct_including_anchor':sum(a==b for a,b in zip(B,T)),'gate':B==T,'selected_prefix_score':f['selected']['score'],'true_prefix_score':true_score,'selected_prefix_aligned_hits':prefix_hits_selected,'true_prefix_aligned_hits':prefix_hits_truth,'strict_counterexample_to_truth_maximizing_score':f['selected']['score']>true_score,'selected_suffix':suffix_score(B),'true_suffix':suffix_score(T),'seconds':f['seconds'],'selected_beta_sha256':h.digest(B),'true_beta_sha256':h.digest(T),'input_sha256':sha(ip),'fit_sha256':sha(fp)});payload.append((f,inp))
    assert not all(s['gate'] for s in summary)
    for j in range(1,4):
        for kind in ('original','conjugate'):assert not (P/(str(j)+'_'+kind+'_fit.json')).exists()
    damages=0;f,inp=payload[0]
    for mode in range(3):
        bad=copy.deepcopy(f)
        if mode==0:bad['weights'][0][1][0]+=1
        elif mode==1:bad['restarts'][0]['initial'][0]=1
        else:bad['restarts'][0]['trace'][0]['grid_sha256']='0'*64
        try:verify(bad,inp,cache)
        except AssertionError:damages+=1
    assert damages==3
    out={'status':'FAILED_FIRST_PHASE_PAIR_SURROGATE_COUNTEREXAMPLE' if all(s['strict_counterexample_to_truth_maximizing_score'] for s in summary) else 'FAILED_FIRST_PHASE_PAIR','summaries':summary,'audited_blocks':57344,'audited_grid_cells_with_exact_state_reuse':395042816,'unique_scalar_grids':len(cache),'source_physical_cells':cells,'tiny_literal_grid_and_plant_cases':tinycells,'exact_renaming_invariance':True,'damage_cases':damages,'actual_fits':0,'remaining_fits_unrun':6,'sources_sha256':sha(P/'sources.json'),'engine_sha256':sha(P/'engine.py'),'worker_sha256':sha(P/'worker.py'),'checker_sha256':sha(Path(__file__)),'independent_scalar_helper_sha256':sha(P.parent/'progressive_assignment/check.py'),'scope':'Strict score counterexample on one fresh source and exact relabelling, not independent replications, full-key recovery, global optimizer proof, cipher exclusion or actual Eyes evidence.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
