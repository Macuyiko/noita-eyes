from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus

def output(name):
    lines=(HERE/(name+'.out')).read_text().splitlines()
    return [int(x) for x in lines[0].split()], tuple(map(int,lines[1].split())) if len(lines)>1 else ()

def rows(tag):
    rr=[list(map(int,l.split())) for l in (HERE/(tag+'.in')).read_text().splitlines()]
    assert all(len(r)==r[0]+1 for r in rr)
    return [r[1:] for r in rr]

def physical(key, word, s):
    deck=key[:]
    out=[]
    for h in word:
        out.append(deck[h])
        p=[deck[(i+s)%83] for i in range(83)]
        if h==0:
            p=p[26::-1]+p[27:]
        deck=p
    return out

def inferred(key,ct,s,k):
    deck=list(key);word=[]
    for c in ct:
        h=deck.index(c)
        assert h<k
        word.append(h)
        old=deck
        deck=[old[(i+s)%83] for i in range(83)]
        if h==0:deck[:27]=reversed(deck[:27])
    assert physical(list(key),word,s)==ct
    return word

trigger=ROOT/'experiments/r3_trigger_domains'
prior=[tuple(map(int,line.split())) for line in (trigger/'frontier.out').read_text().splitlines()]
assert rows('eyes')==[r[1:] for r in load_corpus().values()]
settings={s for i,s,k,next_width in prior if i==0 and next_width<=27<=k}
assert settings=={35,36,47,48}
report=dict(controls={},eyes={},wide={})
for s in sorted(settings):
    actual,_=output(f'eyes{s}')
    reverse,_=output(f'reverse{s}')
    assert actual[1]==reverse[1]==0
    report['eyes'][s]=[actual[2],reverse[2]]
    plant=json.loads((HERE/f'plant{s}.json').read_text())
    seq=rows(f'plant{s}')
    assert seq==[physical(plant['key'],w,s) for w in plant['words']]
    result,key=output(f'plant{s}')
    assert result[1]==1 and sorted(key)==list(range(83))
    decoded=[inferred(key,r,s,27) for r in seq]
    report['controls'][s]=dict(nodes=result[2],exact_key=list(key)==plant['key'],
        exact_inputs=decoded==plant['words'],
        different_inputs=sum(x!=y for a,b in zip(decoded,plant['words']) for x,y in zip(a,b)),
        different_triggers=sum((x==0)!=(y==0) for a,b in zip(decoded,plant['words']) for x,y in zip(a,b)),
        key_sha256=hashlib.sha256(bytes(key)).hexdigest())
for s,k in (map(int,l.split()) for l in (HERE/'wide.jobs').read_text().splitlines()):
    stat,key=output(f'wide{s}')
    if stat[1]==1:
        assert sorted(key)==list(range(83))
        for r in rows('eyes'):
            inferred(key,r,s,k)
    report['wide'][s]=dict(width=k,status=stat[1],nodes=stat[2])
for s in (44,45,47):
    stat,key=output(f'strong{s}')
    assert stat[1] in (0,-1)
    report['wide'][s]['followup']=stat[1:]
for s in (44,45,47):
    stat,_=output(f'cap32{s}')
    report['wide'][s]['width32']=stat[1:]
    if s!=47:
        stat,_=output(f'cap37_{s}')
        report['wide'][s]['width37']=stat[1:]
assert set(report['wide'])=={s for i,s,k,h in prior if i==0 and h<=k}
assert all(v['status']==0 or v.get('width32',[-1])[0]==0 for v in report['wide'].values())
report['ambiguity']=json.loads((HERE/'ambiguity.json').read_text())
assert (HERE/'matching.out').read_text().strip()=='512 enumerated matching cases PASS'
files=[p for p in HERE.iterdir() if p.suffix in ('.cpp','.py','.jobs','.in','.out','.json') and p.name not in ('registration.json','result.json')]
files.extend([trigger/'sweep.cpp',trigger/'frontier.out',ROOT/'data/corpus.json'])
report['sha256']={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
report['coordinates']='zero-based header-inclusive half-open'
(HERE/'result.json').write_text(json.dumps(report,indent=2))
print(report['eyes'],report['controls'],report['wide'])



