import collections,hashlib,json,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.wand_mtf_reading import run as readout
readout.P=P # Reuse only fit(); its freezes belong to THIS experiment.
from experiments.numeric_middle_deck.run import model
BASE=[3*(i+26)%83 for i in range(83)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def codec(rows,encode=False):
    result={}
    for name,row in rows.items():
        deck=list(range(83));out=[]
        for value in row:
            deck=[deck[i] for i in BASE];j=value if encode else deck.index(value)
            deck[0],deck[j]=deck[j],deck[0];out.append(deck[0] if encode else j)
        result[name]=out
    return result
def plant(rows,m,index):
    reserve=m['values'][8*len(m['values'])//10:];offset=(index+1)*len(reserve)//3;at=offset;plain={}
    for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[name])==len(row)-1
    counts=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in counts}
    while sum(groups.values())<82:
        v=max(groups,key=lambda v:(counts[v]/(groups[v]+1),-v));groups[v]+=1
    rng=random.Random(341001+index);labels=[j for j in range(83) if j!=57];rng.shuffle(labels);mapping=[0]*83;pools={};at=0
    for v in sorted(groups):
        pools[v]=labels[at:at+groups[v]];at+=groups[v]
        for j in pools[v]:mapping[j]=v
    selectors={name:[rng.choice(pools[v]) for v in text] for name,text in plain.items()};body=codec(selectors,True);raw={name:[rng.randrange(83)]+vs for name,vs in body.items()}
    assert codec(body)==selectors
    return {'offset':offset,'plaintext':plain,'mapping':mapping,'key_sha256':digest(mapping),'selectors':selectors,'raw':raw,'input_sha256':digest(raw)}
def main():
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036;m=model('en')
    rng=random.Random(341000)
    for _ in range(16):
        data={name:[rng.randrange(83) for _ in row[1:]] for name,row in rows.items()};assert codec(codec(data,True))==data
    deps=[ROOT/'data/corpus.json',P/'PLAN.md',Path(__file__),P/'receipt.json',ROOT/'experiments/public_gctak_method/source/file2.rs.txt',ROOT/'experiments/wand_mtf_reading/run.py',ROOT/'experiments/homophonic_language/run.py',ROOT/'experiments/homophonic_language/language.py',ROOT/'experiments/numeric_middle_deck/run.py',ROOT/'experiments/homophonic_language/resources/en.txt',ROOT/'experiments/omission_actual/inputs.json']+list((P/'source').glob('*.txt'))
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'base':BASE,'base_key_sha256':digest(BASE),'model':{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},'plants':[],'actual':None,'control':None}
    def save():(P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    for i in range(2):
        p=plant(rows,m,i);r['plants'].append(p);save();p['fit']=readout.fit(p['selectors'],m,341100+10*i,f'plant{i}')
        p['reserve_correct']=sum(sum(a==b for a,b in zip(p['fit']['decoded'][name][2*len(p['raw'][name])//3-1:],true[2*len(p['raw'][name])//3-1:])) for name,true in p['plaintext'].items());save();print('plant',i,p['reserve_correct'],'/348',flush=True)
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    for label,raw,seed in [('actual',rows,341500),('control',control,341600)]:
        selectors=codec({name:row[1:] for name,row in raw.items()});f=readout.fit(selectors,m,seed,label);f['selectors']=selectors;r[label]=f;save();print(label,f['suffix_score'],flush=True)
        for name,text in f['texts'].items():print(name,text,flush=True)
    r['terminal']=True;save()
if __name__=='__main__':main()
