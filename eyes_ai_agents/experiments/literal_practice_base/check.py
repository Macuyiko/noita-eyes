import collections,hashlib,json,math,random,re,string,sys,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def codec(rows,encode=False):
    results={}
    for name,row in rows.items():
        positions={c:c for c in range(83)};out=[]
        for value in row:
            positions={c:((p-78)*28)%83 for c,p in positions.items()}
            top=next(c for c,p in positions.items() if p==0)
            observed=next(c for c,p in positions.items() if p==value) if encode else value
            selector=positions[observed];out.append(observed if encode else selector)
            positions[top]=selector;positions[observed]=0
        results[name]=out
    return results
def main():
    r=json.loads((P/'result.json').read_text());assert r['terminal']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    source=json.loads((P/'receipt.json').read_text());post=json.loads((P/'receipt.post_definition.json').read_text());assert post['objects'][:3]==source['objects'] and len(post['objects'])==4
    for obj in post['objects']:
        p=P/'source'/obj['file'];assert sha(p)==obj['sha256'] and len(p.read_bytes())==obj['bytes'] and obj['status']==200
    oracle=(P/'source/file0.rs.txt').read_text();domain=(P/'source/file1.rs.txt').read_text();definition=(P/'source/file3.rs.txt').read_text();spec=(ROOT/'experiments/public_gctak_method/source/file2.rs.txt').read_text()
    assert 'compose_permutations(p2, p1)' in oracle and 'spec.base.get(image).copied()' in domain and 'for &image in inner' in definition
    assert 'LYMM_DEFAULT_SHIFT: usize = 26' in spec and 'LYMM_DEFAULT_DECIMATION: usize = 3' in spec
    rotation=[(i+26)%83 for i in range(83)];decimation=[3*i%83 for i in range(83)];base=[decimation[rotation[i]] for i in range(83)]
    assert base==r['base']==[(3*i+78)%83 for i in range(83)] and digest(base)==r['base_key_sha256'] and base.index(0)==57
    # Independent source-formula P_j evaluation matches the position-map oracle.
    for selector in range(83):
        sigma=list(range(83));sigma[0],sigma[selector]=sigma[selector],sigma[0]
        perm=[base[sigma[i]] for i in range(83)]
        assert codec({'A':[selector]},True)['A']==[perm[0]]
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    rng=random.Random(341000)
    for _ in range(16):
        values={name:[rng.randrange(83) for _ in row[1:]] for name,row in rows.items()}
        assert codec(codec(values,True))==values
    m=model('en');assert {k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']}==r['model']
    # Score via scalar ngram and character Counters, not optimizer caches.
    def score(segments):
        grams=collections.Counter(tuple(row[i:i+4]) for row in segments for i in range(len(row)-3));size=m['size'];q=m['quad_scores']
        markov=math.fsum(count*float(q[((a*size+b)*size+c)*size+d]) for (a,b,c,d),count in grams.items())
        counts=collections.Counter(v for row in segments for v in row);length=sum(counts.values());prior=-math.fsum(count*math.log(count/(length*float(m['unigrams'][v]))) for v,count in counts.items())
        return {'total':markov+prior,'markov':markov,'monogram_prior':prior,'chars':length,'windows':sum(grams.values()),'per_character':(markov+prior)/length}
    reserve=m['values'][8*len(m['values'])//10:].tolist();cases=[]
    for index,plant in enumerate(r['plants']):
        at=(index+1)*len(reserve)//3;assert at==plant['offset'];plain={}
        for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1];at+=len(row)-1
        assert plain==plant['plaintext'];counts=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in counts}
        while sum(groups.values())<82:
            v=max(groups,key=lambda v:(counts[v]/(groups[v]+1),-v));groups[v]+=1
        rng=random.Random(341001+index);labels=[v for v in range(83) if v!=57];rng.shuffle(labels);mapping=[0]*83;pools={};at=0
        for v in sorted(groups):
            pools[v]=labels[at:at+groups[v]];at+=groups[v]
            for j in pools[v]:mapping[j]=v
        selectors={name:[rng.choice(pools[v]) for v in text] for name,text in plain.items()};body=codec(selectors,True);raw={name:[rng.randrange(83)]+vs for name,vs in body.items()}
        assert selectors==plant['selectors'] and mapping==plant['mapping'] and digest(mapping)==plant['key_sha256'] and raw==plant['raw'] and digest(raw)==plant['input_sha256']
        assert codec({name:row[1:] for name,row in raw.items()})==selectors
        correct=sum(sum(a==b for a,b in zip(plant['fit']['decoded'][name][2*len(raw[name])//3-1:],text[2*len(raw[name])//3-1:])) for name,text in plain.items());assert correct==plant['reserve_correct']
        cases.append((f'plant{index}',selectors,plant['fit'],341100+10*index))
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    for label,data,seed in [('actual',rows,341500),('control',control,341600)]:
        selectors=codec({name:row[1:] for name,row in data.items()});assert selectors==r[label]['selectors'] and codec(selectors,True)=={name:row[1:] for name,row in data.items()};cases.append((label,selectors,r[label],seed))
    for label,selectors,fitted,seed in cases:
        assert fitted['status']=='HEURISTIC_CANDIDATE' and all(v!=57 for row in selectors.values() for v in row)
        prefix=[row[:2*(len(row)+1)//3-1] for row in selectors.values()];suffix=[row[2*(len(row)+1)//3-1:] for row in selectors.values()];assert sum(map(len,prefix))==679 and sum(map(len,suffix))==348
        freeze=fitted['freeze'];assert freeze==json.loads((P/f'{label}.freeze.json').read_text()) and freeze['input_sha256']==digest(selectors) and len(freeze['restarts'])==8
        for i,restart in enumerate(freeze['restarts']):
            key=restart['mapping'];assert restart['seed']==seed+i and len(key)==83 and all(0<=v<37 for v in key)
            assert abs(score([[key[v] for v in row] for row in prefix])['total']-restart['score'])<1e-6
        best=max(freeze['restarts'],key=lambda x:x['score']);selected=[x for x in freeze['restarts'] if x['mapping']==freeze['mapping']];assert selected and abs(freeze['score']-selected[0]['score'])<1e-6 and abs(selected[0]['score']-best['score'])<1e-6 and freeze['key_sha256']==digest(freeze['mapping'])
        key=freeze['mapping'];decoded={name:[key[v] for v in row] for name,row in selectors.items()};assert decoded==fitted['decoded'] and fitted['texts']=={name:''.join(m['alphabet'][v] for v in row) for name,row in decoded.items()}
        for field,segments in [('train_score',prefix),('suffix_score',suffix)]:
            values=score([[key[v] for v in row] for row in segments])
            for k,v in values.items():assert abs(v-fitted[field][k])<1e-6
    out={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'post_definition_receipt_sha256':sha(P/'receipt.post_definition.json'),'fits':4,'restart_maps':32,'codec_fixture_cells':16432,
         'scope':'Independent source-composition anchors/base formula/inverseposition codec/source-carriers/allretainedmap scalar Counter scores/selection/freezes/fulltext; shared pinned LM builder/tables, not stochastic trajectories/global optimum/creator linkage.'}
    (P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
