"""Full canonical input and controls prepared before any N82 target fit."""
import collections
import hashlib
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
LENGTHS=[99,103,118,102,137,124,119,120,114]
ALIGN=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def main():
    out=HERE/'results';out.mkdir(exist_ok=True)
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    obj=json.loads(corpus.read_text());raw=obj['full'];assert list(raw)==NAMES and list(map(len,raw.values()))==LENGTHS
    assert sum(map(len,raw.values()))==1036
    pinpath=ROOT/'results/conditional_gap.json'
    pins=json.loads(pinpath.read_text())['mask_fixed_indices'];assert sum(map(len,pins.values()))==534
    fixed={n:set(pins[n])|set(range(3)) for n in NAMES}
    for a,s,b,t,length in ALIGN:
        fixed[NAMES[a]].update(range(s,s+length));fixed[NAMES[b]].update(range(t,t+length))
    controls=[]
    for i in range(16):
        number=int.from_bytes(hashlib.sha256(f'N82|20261030|control|{i}'.encode()).digest()[:8],'big')
        rng=random.Random(number);changed={};permutations={}
        for name in NAMES:
            row=raw[name];old=2*len(row)//3;new=len(row)-10
            hist=[collections.Counter(row[:old]),collections.Counter(row[old:new]),collections.Counter(row[new:])]
            forbidden={row[t] for t in fixed[name]};groups={}
            for c in range(83):
                if c not in forbidden:groups.setdefault(tuple(h[c] for h in hist),[]).append(c)
            p=list(range(83))
            for signature,members in sorted(groups.items()):
                for c,y in zip(members,rng.sample(members,len(members))):p[c]=y
            result=[p[c] for c in row];changed[name]=result;permutations[name]=p
            assert sorted(p)==list(range(83))
            assert [collections.Counter(result[:old]),collections.Counter(result[old:new]),collections.Counter(result[new:])]==hist
            assert all(result[t]==row[t] for t in fixed[name])
            assert all(a!=b for a,b in zip(result,result[1:]))
        forward={};inverse={};equivalent=True
        for name in NAMES:
            for a,b in zip(raw[name],changed[name]):
                if forward.setdefault(a,b)!=b or inverse.setdefault(b,a)!=a:equivalent=False
        controls.append({'index':i,'raw':changed,'permutations':permutations,'raw_sha256':digest(changed),
                         'changed_cells':sum(a!=b for n in NAMES for a,b in zip(raw[n],changed[n])),
                         'global_renaming_equivalent':equivalent})
    report={'corpus_sha256':sha(corpus),'source_pin_sha256':sha(pinpath),
            'original_pin_cells':534,'fixed':{n:sorted(v) for n,v in fixed.items()},
            'fixed_cells':sum(map(len,fixed.values())),'controls':controls,
            'unique_raw_controls':len({c['raw_sha256'] for c in controls}),
            'fit_seed':int.from_bytes(hashlib.sha256(b'N82|20261030|fit').digest()[:4],'big')&0x7fffffff,
            'training_cells':946,'suffix_cells':90,'hypothesis_pairs':99,'actual_fit_started':False,
            'code_sha256':sha(__file__),'protocol_sha256':sha(HERE/'PROTOCOL.md')}
    with (out/'preparation.json').open('x',encoding='utf-8') as f:json.dump(report,f,separators=(',',':'))
    print('PREPARED16controls;unique',report['unique_raw_controls'],'fixed cells',report['fixed_cells'],
          'changed range',min(c['changed_cells'] for c in controls),max(c['changed_cells'] for c in controls),flush=True)


if __name__=='__main__':main()
