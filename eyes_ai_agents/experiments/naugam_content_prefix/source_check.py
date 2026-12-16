import hashlib,json,random
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    config=json.loads((HERE/'config.json').read_bytes());raw=json.loads((ROOT/'data/corpus.json').read_bytes());src=json.loads((HERE/'source.json').read_bytes())
    assert src['seed']==config['seed']==904000 and src['parameter']==config['source_parameter']==[83,33,8,37]
    rng=random.Random(904000);body=[[rng.randrange(37)for _ in range(len(raw['full'][name])-1)]for name in raw['names']]
    alphabet=config['alphabets'][0]
    a=[alphabet.index(c)for c in 'this is the ']+[rng.randrange(37)for _ in range(12)]
    b=[alphabet.index(c)for c in 'there'];c=b+[rng.randrange(37)for _ in range(4)];d=c+[rng.randrange(37)for _ in range(11)]
    for i in range(3):body[i][:24]=a
    for i in range(3,9):body[i][:5]=b
    for i in [4,6,7,8]:body[i][:9]=c
    for i in [6,7,8]:body[i][:20]=d
    key=list(range(83));rng.shuffle(key)
    assert key==src['key'] and body==[word[1:]for word in src['words']]
    assert len(set(src['nonce_heads']))==9 and src['nonce_heads']==[word[0]for word in src['words']]
    for word,extent in zip(src['words'],src['protected_extents']):
        # Root-origin arrays, rotating explicitly; check the published nonce
        # placement without copying the producer's stationary simulation.
        root=list(range(83));root=root[-8:]+root[:-8];Q=set()
        for h in word[1:1+extent]:
            Q.add(root[h]);j=(h+33)%83;root[h],root[j]=root[j],root[h];root=root[-8:]+root[:-8]
        assert word[0]not in Q and(word[0]+33)%83 not in Q
    record=dict(status='PASS',seed=904000,root_and_all1027_body_inputs_regenerated=True,nonce_protection_verified=True,
                source_sha256=sha(HERE/'source.json'),config_sha256=sha(HERE/'config.json'),checker_sha256=sha(HERE/'source_check.py'))
    (HERE/'source_audit.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
