"""Known-key encoder/CNF checks only; no native fit or actual CNF."""
import hashlib,json,random
from pathlib import Path
from encoding import assignment,build,dimacs
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    assert not (P/'known_inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];lengths=list(map(len,actual.values()));assert sum(lengths)==1036;sources=[]
    for j,K in enumerate((26,37)):
        rng=random.Random(179001+j);q=rng.sample(list(range(83)),83);zero=q[0];q=[(r-zero)%83 for r in q];C=[q.index(r) for r in range(83)];S=sorted(rng.sample(list(range(83)),K));raw=[];codes=[]
        for n in lengths:
            h=rng.randrange(83);p=[rng.choice(S) for _ in range(n-1)];row=[h]+[C[(s+q[h]+t)%83] for t,s in enumerate(p)];raw.append(row);codes.append(p)
        rename=list(range(83));random.Random(179101+j).shuffle(rename);conj=[0]*83
        for c in range(83):conj[rename[c]]=q[c]
        gauge=conj[0];conj=[(r-gauge)%83 for r in conj];renamed=[[rename[c] for c in row] for row in raw];views=[]
        for kind,rows,key in (('original',raw,q),('conjugate',renamed,conj)):
            prefix=[r[:2*len(r)//3] for r in rows];assert sum(len(r)-1 for r in prefix)==679;ctx=build(prefix);values=assignment(ctx,prefix,key,set(S));assert all(any(values[abs(l)]==(l>0) for l in c) for c in ctx['clauses']);name=f'plant{j}_{kind}';path=P/(name+'.known.cnf');path.write_bytes(dimacs(ctx));views.append({'name':name,'raw':rows,'q':key,'key_sha256':digest([key,S]),'prefix':prefix,'cnf_sha256':sha(path),'cnf_file':path.name,'variables':ctx['variables'],'clauses':len(ctx['clauses']),'positive_assignment':[i for i in range(1,len(values)) if values[i]],'scope':'Supplied known-key CNF assignment, NOT native recovery or decision calibration.'})
        sources.append({'seed':179001+j,'K':K,'q':q,'C':C,'S':S,'raw':raw,'body_codes':codes,'rename':rename,'views':views,'key_sha256':digest([q,S]),'body_sha256':digest(codes)})
    out={'status':'KNOWN_KEY_ENCODING_CHECK_ONLY','lengths':lengths,'actual_corpus_sha256':sha(ROOT/'data/corpus.json'),'sources':sources,'native_source_fits':0,'actual_fits':0,'controls_fits':0,'gate':'NOT_RUN_RUNTIME_PREFLIGHT_FAILED','unrun':['plant0_original','plant0_conjugate','plant1_original','plant1_conjugate','target','global','matched0','matched1'],'code_sha256':sha(Path(__file__)),'encoding_sha256':sha(P/'encoding.py')};(P/'known_inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'views':4,'clauses_per_view':sources[0]['views'][0]['clauses'],'variables':sources[0]['views'][0]['variables'],'native_fits':0,'gate':out['gate']}))
if __name__=='__main__':main()
