"""Bind four exposed matched cases and only their permitted partial-key fields."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cases():
    specifications=[('N80plant0','experiments/interior_recency/results/plant_0/truth.json',
                     'experiments/interior_long_probe/results/input.json','experiments/interior_long_probe/results/result.json')]
    specifications += [(f'N81plant{i}',f'experiments/aligned_interior/results/plant_{i}.json',
                        f'experiments/aligned_interior/results/aligned_{i}/input.json',
                        f'experiments/aligned_interior/results/aligned_{i}/result.json') for i in [1,2,3]]
    result=[]
    for name,truth_path,input_path,result_path in specifications:
        truth=json.loads((ROOT/truth_path).read_text());old=json.loads((ROOT/input_path).read_text())
        original=json.loads((ROOT/result_path).read_text());fit=original['fit']
        assert fit['status']=='UNKNOWN' and fit['key'] is None
        assert len(set(c for row in old['rows'] for c in row))==83
        key=truth['key'];deck=key['deck'][::-1] if key['depth']>41 else key['deck']
        depth=82-key['depth'] if key['depth']>41 else key['depth'];H=deck[depth]
        prefixes=[row[:len(part)] for row,part in zip(truth['rows'],old['rows'])];assert prefixes==old['rows']
        result.append({'name':name,'rows':truth['rows'],'truth':truth,'prefixes':prefixes,
                       'alignments':old.get('alignments',[]),'seed':old['seed'],'H':H,'left':sorted(deck[:depth]),
                       'baseline_proto_sha256':fit['model_proto_text_sha256'],
                       'source_paths':[truth_path,input_path,result_path],
                       'source_hashes':{p:sha(ROOT/p) for p in [truth_path,input_path,result_path]}})
    return result


def payload(c,mode):
    return {'rows':c['prefixes'],'n':83,'cap':26,'alignments':c['alignments'],'seed':c['seed'],
            'H':c['H'],'left':c['left'] if mode=='HB' else None,'wall':600,'workers':1,
            'baseline_proto_sha256':c['baseline_proto_sha256']}
