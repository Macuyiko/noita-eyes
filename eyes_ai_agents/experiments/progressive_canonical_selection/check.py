import copy,hashlib,importlib.util,json,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_native',P.parent/'progressive_fourier_oracle/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def preflight(pf):
    cells=h.preflight(pf['native']);rng=random.Random(163900);cases=0
    for c in pf['canonical_cases']:
        rows=[[rng.randrange(5) for _ in range(7)] for _ in range(2)];q=[0]+rng.sample(list(range(1,5)),4);B=[0,rng.randrange(5)];assert c['rows']==rows and c['q']==q and c['beta']==B;observed={p for row in h.h.codes(rows,q,B,5) for p in row}
        for mask,key in enumerate(c['canonical'],1):
            S=[v for v in range(5) if mask>>v&1];T=[v for v in S if v in observed];assert key=={'errors':h.h.cost(rows,q,B,set(S),5),'K':len(T),'q':q,'beta':B,'S':T} and h.h.cost(rows,q,B,set(T),5)==key['errors'];cases+=1
    assert cases==496;return cells,cases

def sources(src):
    cells=0;coverage=[]
    for j,pair in enumerate(src['sources']):
        s=pair['original'];rng=random.Random(163001+j);q=list(range(83));rng.shuffle(q);off=q[0];q=[(v-off)%83 for v in q];B=[rng.randrange(83) for _ in src['lengths']];off=B[0];B=[(v-off)%83 for v in B];S=sorted(rng.sample(range(83),[26,37,26,37][j]));assert [s['q'],s['beta'],s['S']]==[q,B,S] and s['seed']==163001+j;C=sorted(range(83),key=lambda c:q[c])
        for m,length in enumerate(src['lengths']):
            wheel=C[B[m]:]+C[:B[m]];row=[];codes=[];last=None
            for _ in range(length):
                p=rng.choice([p for p in S if wheel[p]!=last]);last=wheel[p];row.append(last);codes.append(p);wheel=wheel[1:]+wheel[:1]
            assert row==s['raw'][m] and codes==s['codes'][m]
        rename=list(range(83));random.Random(163100+j).shuffle(rename);conj=pair['conjugate'];Q=[0]*83
        for c in range(83):Q[rename[c]]=q[c]
        off=Q[0];Q=[(v-off)%83 for v in Q];assert conj['rename_seed']==163100+j and conj['rename']==rename and conj['q']==Q and conj['beta']==B and conj['S']==sorted((p-off)%83 for p in S) and conj['raw']==[[rename[c] for c in row] for row in s['raw']] and conj['codes']==[[(p-off)%83 for p in row] for row in s['codes']]
        for key in (s,conj):
            assert key['key_sha256']==h.h.digest([key['q'],key['beta'],key['S']]) and [len(row) for row in key['raw']]==src['lengths'];C=sorted(range(83),key=lambda c:key['q'][c])
            for m,row in enumerate(key['raw']):
                wheel=C[key['beta'][m]:]+C[:key['beta'][m]]
                for t,c in enumerate(row):assert wheel[key['codes'][m][t]]==c;wheel=wheel[1:]+wheel[:1];cells+=1
                assert all(a!=b for a,b in zip(row,row[1:]))
            coverage.append(len({c for row in key['raw'] for c in row[:2*len(row)//3]}))
    return cells,coverage

def canonical(f,inp):
    for arm,a in f['arms'].items():
        candidates=[]
        for p in a['profiles']:
            key=p['winner'];counts={}
            for row in h.h.codes(inp['prefixes'],key['q'],inp['beta'],83):
                for v in row:counts[v]=counts.get(v,0)+1
            T=[v for v in key['S'] if counts.get(v,0)>0];new=dict(key,S=T,K=len(T));assert new['errors']==sum(count for v,count in counts.items() if v not in T)==key['errors'];candidates.append(new)
        index=min(range(len(candidates)),key=lambda i:h.h.order(candidates[i]));assert f['canonical_selection'][arm]=={'profile_index':index,'selected':candidates[index],'candidate_count':1517}

def main():
    j=int(sys.argv[1]);assert 0<=j<4;src=json.loads((P/'sources.json').read_text())
    for key,path in {'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','engine_sha256':P/'engine.py','source_helper_sha256':P.parent/'progressive_joint_recovery/prepare.py','native_helper_sha256':P.parent/'progressive_fourier_oracle/engine.py','assignment_helper_sha256':P.parent/'progressive_assignment/engine.py','corpus_sha256':ROOT/'data/corpus.json'}.items():assert src[key]==sha(path)
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(row) for row in actual.values()]
    for kind in ('original','conjugate'):assert (P/(str(j)+'_'+kind+'_fit.json')).exists()
    # Earlier-pair gates are authoritative before later-pair evaluation.
    for i in range(j):assert json.loads((P/(str(i)+'_audit.json')).read_text())['Fourier_pair_gate']
    plantcells,tinycases=preflight(src['preflight']);cells,coverage=sources(src);summary=[];certificates={};payload=[]
    for kind in ('original','conjugate'):
        ip=P/(str(j)+'_'+kind+'_input.json');fp=P/(str(j)+'_'+kind+'_fit.json');inp=json.loads(ip.read_text());f=json.loads(fp.read_text());truth=src['sources'][j][kind];assert inp['prefixes']==[row[:2*len(row)//3] for row in truth['raw']] and inp['beta']==truth['beta'] and f['input_sha256']==sha(ip) and f['engine_sha256']==sha(P/'engine.py') and f['worker_sha256']==sha(P/'worker.py');certificates[kind]=h.verify(f,inp,True);canonical(f,inp);payload.append((f,inp))
        for arm,a in f['canonical_selection'].items():
            key=a['selected'];decoded=h.h.codes(truth['raw'],key['q'],key['beta'],83);pre=suf=0
            for row,want in zip(decoded,truth['codes']):
                cut=2*len(row)//3;pre+=sum(a==b for a,b in zip(row[:cut],want[:cut]));suf+=sum(a==b for a,b in zip(row[cut:],want[cut:]))
            exact=key['q']==truth['q'] and key['S']==truth['S'];native=f['arms'][arm]['profiles'][a['profile_index']]['winner'];summary.append({'kind':kind,'arm':arm,'prefix_errors':key['errors'],'effective_K':key['K'],'declared_K':native['K'],'true_K':len(truth['S']),'q_correct':sum(a==b for a,b in zip(key['q'],truth['q'])),'prefix_codes_correct':pre,'suffix_codes_correct':suf,'gate':exact and suf==348,'ORACLE_beta_supplied':True,'seconds_native_whole_worker':f['seconds'],'selected_key_sha256':h.h.digest([key['q'],key['beta'],key['S']]),'input_sha256':sha(ip),'fit_sha256':sha(fp)})
    passed=all(s['gate'] for s in summary if s['arm']=='Fourier')
    if not passed:
        for i in range(j+1,4):
            for kind in ('original','conjugate'):assert not (P/(str(i)+'_'+kind+'_fit.json')).exists()
    damages=0;f,inp=payload[0]
    for mode in range(3):
        bad=copy.deepcopy(f);wrong=copy.deepcopy(inp);key=bad['canonical_selection']['Fourier']['selected']
        if mode==0:key['S'].pop();key['K']-=1
        elif mode==1:key['q'][0],key['q'][1]=key['q'][1],key['q'][0]
        else:wrong['prefixes'][0].append(0)
        try:
            assert sum(map(len,wrong['prefixes']))==688;canonical(bad,wrong)
        except AssertionError:damages+=1
    assert damages==3;dp=P/(str(j)+'_dual_certificates.json');dp.write_text(json.dumps(certificates,indent=2)+'\n')
    out={'status':'PASS_SUPPLIED_PHASE_PAIR' if passed else 'FAILED_SUPPLIED_PHASE_PAIR','pair_index':j,'Fourier_pair_gate':passed,'summaries':summary,'ORACLE_beta_supplied':True,'actual_fits':0,'remaining_workers_unrun':2*(3-j),'last_assignment_duals':6068,'dual_inequalities':6068*82*82,'native_assignments':194176,'source_physical_cells':cells,'prefix_label_coverage':coverage,'canonical_fixture_cases':tinycases,'native_tiny_fixtures':32,'supplied_key_plant_cells':plantcells,'damage_cases':damages,'sources_sha256':sha(P/'sources.json'),'checker_sha256':sha(Path(__file__)),'independent_native_helper_sha256':sha(P.parent/'progressive_fourier_oracle/check.py'),'engine_sha256':sha(P/'engine.py'),'worker_sha256':sha(P/'worker.py'),'dual_certificates_sha256':sha(dp),'scope':'Fresh prefix-only canonical selection, oracle TRUE phases supplied. Same-source ablation and equivalent renaming, not blind key recovery/statistical replications/cipher evidence. All saved last assignment duals checked, not earlier sweeps or global optimum.'};(P/(str(j)+'_audit.json')).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
