import hashlib,importlib.util,json
from pathlib import Path
import numpy,scipy
from engine import preflight
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('source_generator',P.parent/'progressive_joint_recovery/prepare.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def main():
    assert not (P/'sources.json').exists();pf=preflight();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);lengths=[len(row) for row in actual.values()];assert sum(lengths)==1036;sources=[]
    for j,K in enumerate([26,37,26,37]):s=h.generate(lengths,159001+j,K);sources.append({'original':s,'conjugate':h.conjugate(s,159100+j)})
    for j,pair in enumerate(sources):
        for kind,s in pair.items():
            inp={'n':83,'cap':37,'prefixes':[row[:2*len(row)//3] for row in s['raw']],'fit_seed':159,'restarts':2,'cycles':4,'seconds':600};assert sum(map(len,inp['prefixes']))==688;(P/(str(j)+'_'+kind+'_input.json')).write_text(json.dumps(inp,indent=2)+'\n')
    out={'sources':sources,'names':names,'lengths':lengths,'preflight':pf,'protocol_sha256':sha(P/'PROTOCOL.md'),'prepare_sha256':sha(Path(__file__)),'engine_sha256':sha(P/'engine.py'),'source_helper_sha256':sha(P.parent/'progressive_joint_recovery/prepare.py'),'joint_helper_sha256':sha(P.parent/'progressive_joint_recovery/engine.py'),'assignment_helper_sha256':sha(P.parent/'progressive_assignment/engine.py'),'corpus_sha256':sha(ROOT/'data/corpus.json'),'numpy':numpy.__version__,'scipy':scipy.__version__};(P/'sources.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'sources':8,'tiny':len(pf),'numpy':numpy.__version__,'scipy':scipy.__version__}))
if __name__=='__main__':main()
