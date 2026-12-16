import hashlib
import json
import random
import subprocess
from pathlib import Path
from check import HERE,ROOT,replay
image='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
docker=['docker','run','--rm','--cpus=16','--mount',f'type=bind,source={HERE},target=/work','-w','/work','--entrypoint']
subprocess.run(docker+['g++',image,'-O3','-std=c++17','-pthread','search.cpp','-o','search'],check=True)
data=json.loads((ROOT/'data/corpus.json').read_text())['full']
rows=[r[:50 if i<2 else 6] for i,r in enumerate(data.values())]
reference=json.loads((ROOT/'experiments/naugam_ordinary_reunion/comparison.json').read_text())
records={}
def emit(key,word):
    result=[]
    deck=key.copy()
    for h in word:
        result.append(deck[h])
        j=(h+33)%83
        deck[j],deck[h]=deck[h],deck[j]
        deck=deck[-8:]+deck[:-8]
    return result

for policy in ['equal','different']:
    info=reference[policy]
    rng=random.Random(1009)
    planted=list(range(83))
    rng.shuffle(planted)
    keys=info['inputs'].copy()
    other=rng.sample(sorted(set(range(41))-{w[0] for w in keys}),7)
    A,B=[[rng.randrange(41) for _ in range(3)] for _ in range(2)]
    keys=keys+[[h]+keys[0][1:3]+(A if i==0 else B) for i,h in enumerate(other)]
    source=[emit(planted,w) for w in keys]
    damaged=planted.copy()
    swaps=rng.sample(range(83),16)
    for a,b in zip(swaps[::2],swaps[1::2]):
        damaged[a],damaged[b]=damaged[b],damaged[a]
    for label,seed,targets in [('control',damaged,source),('actual',info['key'],rows)]:
        tag=label+'_'+policy
        inp=' '.join(map(str,seed))+'\n'+''.join(' '.join(map(str,[len(r)]+r))+'\n' for r in targets)
        (HERE/(tag+'.in')).write_text(inp)
        proc=subprocess.run(docker+['/work/search',image,tag+'.in',str(int(policy=='different'))],capture_output=True,check=True,text=True,timeout=180)
        first,second=proc.stdout.splitlines()
        value,initial,*key=map(int,first.split())
        rec=dict(value=value,initial=initial,key=key,key_sha256=hashlib.sha256(bytes(key)).hexdigest(),proposals=list(map(int,second.split())),input_sha256=hashlib.sha256((HERE/(tag+'.in')).read_bytes()).hexdigest())
        if value==0:
            words=[replay(key,r) for r in targets]
            assert all(emit(key,w)==r for w,r in zip(words,targets))
            diff=[t for t in range(37,50) if words[0][t]!=words[1][t]]
            assert bool(diff)==(policy=='different')
            rec.update(words=words,disagreements=diff)
            if label=='actual':
                rec['first_illegal_raw']=[len(replay(key,r)) for r in data.values()]
        records[tag]=rec
        (HERE/'repair.json').write_text(json.dumps(records,indent=2))
        print(tag,initial,value,sum(rec['proposals']),rec.get('disagreements'),flush=True)
        if value and label=='control':
            break
