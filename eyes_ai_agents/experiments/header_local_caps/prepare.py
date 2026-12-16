import hashlib,json,random
from collections import Counter
from pathlib import Path
from encoding import assignment,build
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    assert not (P/'inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];full=list(actual.values());lengths=list(map(len,full));assert sum(lengths)==1036;sources=[]
    for j,K in enumerate((26,37)):
        rng=random.Random(181001+j);q=rng.sample(list(range(83)),83);zero=q[0];q=[(r-zero)%83 for r in q];C=[q.index(r) for r in range(83)];S=sorted(rng.sample(list(range(83)),K));raw=[];plain=[]
        for n in lengths:h=rng.randrange(83);codes=[rng.choice(S) for _ in range(n-1)];raw.append([h]+[C[(p+q[h]+t)%83] for t,p in enumerate(codes)]);plain.append(codes)
        rename=list(range(83));random.Random(181101+j).shuffle(rename);conj=[0]*83
        for c in range(83):conj[rename[c]]=q[c]
        gauge=conj[0];conj=[(r-gauge)%83 for r in conj];renamed=[[rename[c] for c in row] for row in raw]
        for rows,key in ((raw,q),(renamed,conj)):
            prefix=[r[:2*len(r)//3] for r in rows];ctx=build(prefix);values=assignment(ctx,prefix,key,set(S));assert all(any(values[abs(l)]==(l>0) for l in clause) for clause in ctx['clauses'])
        sources.append({'seed':181001+j,'K':K,'q':q,'C':C,'S':S,'raw':raw,'body_codes':plain,'rename':rename,'conjugate_raw':renamed,'conjugate_q':conj,'key_sha256':digest([q,S]),'conjugate_key_sha256':digest([conj,S]),'body_sha256':digest(plain)})
    prior=ROOT/'experiments/fixed_top_iv/inputs.json';assert sha(prior)=='908250d37afa8acd8155a513688f2ecea29916a14611acce4b23f506053eec51';controls=json.loads(prior.read_text())['controls'][:2];masks=json.loads((ROOT/'results/conditional_gap.json').read_text())['mask_fixed_indices']
    for control in controls:
        assert control['admitted']
        for name,row,new in zip(actual,full,control['rows']):
            cut=2*len(row)//3;assert row[0]==new[0] and Counter(row[:cut])==Counter(new[:cut]) and Counter(row[cut:])==Counter(new[cut:])
            assert all(row[t]==new[t] for t in masks[name]);a={};b={};assert [a.setdefault(x,len(a)) for x in row]==[b.setdefault(x,len(b)) for x in new]
    globalmap=list(range(83));random.Random(181501).shuffle(globalmap);out={'names':list(actual),'lengths':lengths,'sources':sources,'controls':[{'name':'matched'+str(j),'prior_name':c['name'],'raw':c['rows'],'raw_sha256':digest(c['rows'])} for j,c in enumerate(controls)],'global_map':globalmap,'actual_sha256':digest(full),'global_raw':[[globalmap[c] for c in row] for row in full],'seconds':90,'cap':37,'n':83,'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',ROOT/'results/conditional_gap.json',prior,P.parent/'header_rank_phase/audit.json',P/'setup.py',P/'copy_map.json',P.parent/'header_rank_sat/audit.json',P/'PROTOCOL.md',P/'encoding.py',P/'worker.py',P/'process.py',Path(__file__),P/'preflight.py',P/'preflight.json')},'scope':'Prefix SAT-witness capability only; source key truth supplied to preparer, not worker. No exact-key recovery/UNSAT proof or meaning.'};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'sources':2,'related_views':4,'known_key_clause_checks':4*len(ctx['clauses']),'raw_symbols':1036,'prefix_body':679,'suffix':348}))
if __name__=='__main__':main()
