import hashlib,json,random
from pathlib import Path
import numpy,scipy
from engine import preflight
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def generate(lengths,seed,K):
    rng=random.Random(seed);q=list(range(83));rng.shuffle(q);offset=q[0];q=[(v-offset)%83 for v in q];beta=[rng.randrange(83) for _ in lengths];offset=beta[0];beta=[(v-offset)%83 for v in beta];S=sorted(rng.sample(range(83),K));C=[q.index(v) for v in range(83)];raw=[];codes=[]
    for m,length in enumerate(lengths):
        row=[];plain=[]
        for t in range(length):
            allowed=[p for p in S if not row or C[(p+beta[m]+t)%83]!=row[-1]];p=rng.choice(allowed);plain.append(p);row.append(C[(p+beta[m]+t)%83])
        raw.append(row);codes.append(plain)
    return {'seed':seed,'q':q,'beta':beta,'S':S,'raw':raw,'codes':codes,'key_sha256':digest([q,beta,S])}
def conjugate(source,seed):
    rename=list(range(83));random.Random(seed).shuffle(rename);q=[source['q'][rename.index(c)] for c in range(83)];offset=q[0];q=[(v-offset)%83 for v in q];beta=source['beta'][:];S=sorted((s-offset)%83 for s in source['S']);raw=[[rename[c] for c in row] for row in source['raw']];codes=[[(p-offset)%83 for p in row] for row in source['codes']];return {'rename_seed':seed,'rename':rename,'q':q,'beta':beta,'S':S,'raw':raw,'codes':codes,'key_sha256':digest([q,beta,S])}
def main():
    tiny=preflight();corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(corpus);lengths=[len(v) for v in corpus.values()];assert sum(lengths)==1036;sources=[]
    for i,K in enumerate([26,37,26,37]):s=generate(lengths,153001+i,K);sources.append({'original':s,'conjugate':conjugate(s,153100+i)})
    for i,pair in enumerate(sources):
        for kind,s in pair.items():
            inp={'n':83,'cap':37,'prefixes':[row[:2*len(row)//3] for row in s['raw']],'fit_seed':153,'restarts':2,'cycles':4,'seconds':600};(P/(str(i)+'_'+kind+'_input.json')).write_text(json.dumps(inp,indent=2)+'\n')
    out={'names':names,'lengths':lengths,'sources':sources,'preflight':tiny,'corpus_sha256':sha(ROOT/'data/corpus.json'),'protocol_sha256':sha(P/'PROTOCOL.md'),'engine_sha256':sha(P/'engine.py'),'scalar_helper_sha256':sha(P.parent/'progressive_assignment/engine.py'),'prepare_sha256':sha(Path(__file__)),'numpy':numpy.__version__,'scipy':scipy.__version__};(P/'sources.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'tiny_cases':len(tiny),'sources':8,'numpy':numpy.__version__,'scipy':scipy.__version__}))
if __name__=='__main__':main()
