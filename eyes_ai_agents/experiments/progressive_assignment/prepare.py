import hashlib,json,random
from pathlib import Path
import numpy,scipy
from engine import preflight,digest
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def generate(lengths,seed,K):
    n=83;rng=random.Random(seed);q=list(range(n));rng.shuffle(q);offset=q[0];q=[(v-offset)%n for v in q];beta=[rng.randrange(n) for _ in lengths];offset=beta[0];beta=[(v-offset)%n for v in beta];S=sorted(rng.sample(range(n),K));C=[q.index(v) for v in range(n)];raw=[];codes=[]
    for m,length in enumerate(lengths):
        row=[];plain=[]
        for t in range(length):
            allowed=[p for p in S if not row or C[(p+beta[m]+t)%n]!=row[-1]];p=rng.choice(allowed);plain.append(p);row.append(C[(p+beta[m]+t)%n])
        raw.append(row);codes.append(plain)
    return {'seed':seed,'q':q,'beta':beta,'S':S,'raw':raw,'codes':codes,'key_sha256':digest([q,beta,S])}
def conjugate(source,seed):
    rename=list(range(83));random.Random(seed).shuffle(rename);q=[source['q'][rename.index(c)] for c in range(83)];offset=q[0];q=[(v-offset)%83 for v in q];beta=source['beta'][:];S=sorted((s-offset)%83 for s in source['S']);raw=[[rename[c] for c in row] for row in source['raw']];codes=[[(p-offset)%83 for p in row] for row in source['codes']];return {'rename_seed':seed,'rename':rename,'q':q,'beta':beta,'S':S,'raw':raw,'codes':codes,'key_sha256':digest([q,beta,S])}
def main():
    cases=preflight();corpus=json.loads((ROOT/'data/corpus.json').read_text());names=list(corpus['full']);lengths=[len(corpus['full'][name]) for name in names];assert sum(lengths)==1036;sources=[]
    for i,K in enumerate([26,37,26,37]):sources.append({'original':generate(lengths,151001+i,K)})
    for i,s in enumerate(sources):s['conjugate']=conjugate(s['original'],151100+i)
    for i,s in enumerate(sources):
        for kind,source in s.items():
            inp={'n':83,'cap':37,'prefixes':[row[:2*len(row)//3] for row in source['raw']],'fit_seed':151,'restarts':8,'sweeps':32,'seconds':300};assert sum(map(len,inp['prefixes']))==688;(P/(str(i)+'_'+kind+'_input.json')).write_text(json.dumps(inp,indent=2)+'\n')
    out={'corpus_sha256':sha(ROOT/'data/corpus.json'),'protocol_sha256':sha(P/'PROTOCOL.md'),'prepare_sha256':sha(Path(__file__)),'engine_sha256':sha(P/'engine.py'),'numpy':numpy.__version__,'scipy':scipy.__version__,'names':names,'lengths':lengths,'preflight':cases,'sources':sources};(P/'sources.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'preflight_cases':len(cases),'sources':8,'numpy':numpy.__version__,'scipy':scipy.__version__,'input_prefix_cells':688,'source_full_cells_each':1036}))
if __name__=='__main__':main()
