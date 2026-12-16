"""Bounded mechanics validation and retained supplied-key bindings."""
import hashlib
import itertools
import json
import random
from pathlib import Path
import tokens

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def physical(deck,k,row):
    d=list(deck);out=[]
    for c in row:
        i=d.index(c);out.append(i);d.pop(i);d.insert(k,c)
    return out


def main():
    out=HERE/'results';out.mkdir(exist_ok=True)
    assert not (out/'index.json').exists()
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sum(map(len,json.loads(corpus.read_text())['full'].values()))==1036
    cohorts={};cases=0;identities=0
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            for row in itertools.product(range(4),repeat=5):
                ranks,events,patterns=tokens.slots(deck,k,row)
                assert ranks==physical(deck,k,row)
                key=(deck[k],row)
                assert cohorts.setdefault(key,events)==events
                cases+=1;identities+=sum(b is None for b in events)
    assert cases==98304 and len(cohorts)==4096
    print('EXHAUSTIVEPASS98304key-streams/4096H-streamcohorts',flush=True)
    full=[]
    for i in range(8):
        path=ROOT/f'experiments/interior_recency/results/plant_{i}/truth.json'
        c=json.loads(path.read_text());k=c['key']['depth'];deck=c['key']['deck']
        records=[]
        for row,want in zip(c['rows'],c['slots']):
            actual,events,patterns=tokens.slots(deck,k,row)
            assert actual==want==physical(deck,k,row)
            records.append({'events':events,'patterns':patterns,'slots':actual})
        full.append({'index':i,'source':str(path.relative_to(ROOT)),'source_sha256':sha(path),'key_sha256':c['key_sha256'],
                     'records':records,'raw_sha256':c['raw_sha256']})
    base=json.loads((ROOT/full[0]['source']).read_text());conjugations=[]
    for i in range(16):
        number=int.from_bytes(hashlib.sha256(f'N84|20261030|rename|{i}'.encode()).digest()[:8],'big')
        p=random.Random(number).sample(range(83),83);deck=[p[x] for x in base['key']['deck']]
        rows=[[p[x] for x in row] for row in base['rows']];records=[]
        for row,want in zip(rows,base['slots']):
            actual,events,patterns=tokens.slots(deck,base['key']['depth'],row)
            assert actual==want
            records.append({'events':events,'patterns':patterns})
        conjugations.append({'index':i,'permutation':p,'key_sha256':digest(p),'records':records})
    detail={'full_supplied_keys':full,'conjugations':conjugations}
    import gzip
    with (out/'details.json.gz').open('xb') as f:f.write(gzip.compress(json.dumps(detail,sort_keys=True,separators=(',',':')).encode(),mtime=0))
    index={'experiment':'N84','exhaustive_key_streams':cases,'exhaustive_cells':cases*5,
           'identity_events':identities,'fixed_H_cohorts':len(cohorts),'full_supplied_cells':8288,
           'conjugation_cells':16576,'native_calls':0,'actual_key_fits':0,'solution_claim':False,
           'code_hashes':{p:sha(HERE/p) for p in ['PROTOCOL.md','THEOREM.md','tokens.py','run.py']},
           'details_sha256':sha(out/'details.json.gz'),'corpus_sha256':sha(corpus)}
    with (out/'index.json').open('x',encoding='utf-8') as f:json.dump(index,f,indent=2)
    print(json.dumps(index,sort_keys=True),flush=True)


if __name__=='__main__':main()
