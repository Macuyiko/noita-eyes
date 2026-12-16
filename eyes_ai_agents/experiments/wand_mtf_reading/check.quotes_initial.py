import collections,functools,hashlib,json,math,random,re,string,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
ALPHA=string.ascii_lowercase+string.digits+' '
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def transform(rows,initial,encode=False):
    result={}
    for name,row in rows.items():
        positions={card:slot for slot,card in enumerate(initial)};out=[]
        for value in row:
            card=next(card for card,slot in positions.items() if slot==value) if encode else value
            rank=positions[card];out.append(card if encode else rank)
            positions={c:0 if c==card else slot+1 if slot<rank else slot for c,slot in positions.items()}
        result[name]=out
    return result
def main():
    r=json.loads((P/'result.json').read_text());assert r['terminal']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    prior=json.loads((ROOT/'experiments/wand_name_table/report.json').read_text());tables=[]
    for member in prior['members']:
        path=ROOT/'experiments/wand_name_table'/member['cache_file'];assert sha(path)==member['sha256']
        source=path.read_text(encoding='utf-8');table=re.search(r'gun_names\s*=\s*\{(.*?)\}',source,re.S)
        names=re.findall(r'"([^"\r\n]*)"',table.group(1));assert names==member['tables'][0]['strings'];tables.append(names)
    assert tables[0]==tables[1]==tables[2]==r['names'] and len(set(tables[0]))==83
    initial=sorted(range(83),key=lambda i:(tables[0][i].casefold(),i));assert initial==r['initial_deck'] and digest(initial)==r['initial_key_sha256']
    data=(ROOT/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf-8-sig');a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',data,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',data,re.M)
    body=unicodedata.normalize('NFC',data[a.end():b.start()]).lower();body=re.sub(' +',' ',''.join(c if c in ALPHA[:-1] else ' ' for c in body)).strip();values=[ALPHA.index(c) for c in body];train=values[:7*len(values)//10]
    assert r['model']['normalized_sha256']==hashlib.sha256(body.encode()).hexdigest() and r['model']['alphabet']==ALPHA
    cs={k:collections.Counter(tuple(train[i:i+k]) for i in range(len(train)-k+1)) for k in range(1,5)}
    ctx={k:collections.Counter(tuple(train[i:i+k-1]) for i in range(len(train)-k+1)) for k in range(2,5)}
    p1=np.array([(cs[1][(v,)]+.5)/(len(train)+.5*37) for v in range(37)])
    @functools.lru_cache(None)
    def prob(word):
        if len(word)==1:return p1[word[0]]
        return (cs[len(word)][word]+20*prob(word[1:]))/(ctx[len(word)][word[:-1]]+20)
    arrays=[]
    for k in range(2,5):
        arr=np.zeros((37,)*k,float)
        for word,count in cs[k].items():arr[word]=count
        arrays.append(arr)
    c2,c3,c4=arrays;p2=(c2+20*p1[None,:])/(c2.sum(-1)[:,None]+20);p3=(c3+20*p2[None,:,:])/(c3.sum(-1)[:,:,None]+20);p4=(c4+20*p3[None,:,:,:])/(c4.sum(-1)[:,:,:,None]+20)
    assert r['model']['model_sha256']==hashlib.sha256(np.log(p4).ravel().astype('<f8').tobytes()+p1.astype('<f8').tobytes()).hexdigest()
    def score(segments):
        total=[v for row in segments for v in row];counts=collections.Counter(total)
        markov=sum(math.log(prob(tuple(row[i:i+4]))) for row in segments for i in range(len(row)-3));prior=-sum(n*math.log(n/(len(total)*p1[v])) for v,n in counts.items())
        return {'total':markov+prior,'markov':markov,'monogram_prior':prior,'chars':len(total),'windows':sum(len(row)-3 for row in segments),'per_character':(markov+prior)/len(total)}
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    rng=random.Random(337000)
    for _ in range(16):
        ranks={name:[rng.randrange(83) for _ in row[1:]] for name,row in rows.items()}
        assert transform(transform(ranks,initial,True),initial)==ranks
    reserve=values[8*len(values)//10:];cases=[]
    for i,plant in enumerate(r['plants']):
        offset=(i+1)*len(reserve)//3;assert offset==plant['offset'];at=offset;plain={}
        for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1];at+=len(row)-1
        assert plain==plant['plaintext'];counts=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in counts}
        while sum(groups.values())<82:
            v=max(groups,key=lambda v:(counts[v]/(groups[v]+1),-v));groups[v]+=1
        rng=random.Random(337001+i);labels=list(range(1,83));rng.shuffle(labels);mapping=[0]*83;pools={};at=0
        for v in sorted(groups):
            pools[v]=labels[at:at+groups[v]];at+=groups[v]
            for rank in pools[v]:mapping[rank]=v
        ranks={name:[rng.choice(pools[v]) for v in text] for name,text in plain.items()};encoded=transform(ranks,initial,True);raw={name:[rng.randrange(83)]+vs for name,vs in encoded.items()}
        assert mapping==plant['mapping'] and digest(mapping)==plant['key_sha256'] and raw==plant['raw'] and digest(raw)==plant['input_sha256'] and ranks==plant['ranks']
        assert all([mapping[v] for v in ranks[name]]==text for name,text in plain.items())
        assert transform({name:row[1:] for name,row in raw.items()},initial)==ranks
        correct=sum(sum(a==b for a,b in zip(plant['fit']['decoded'][name][2*len(raw[name])//3-1:],true[2*len(raw[name])//3-1:])) for name,true in plain.items());assert correct==plant['reserve_correct']
        cases.append((f'plant{i}',ranks,plant['fit'],337100+10*i))
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    for label,raw,seed in [('actual',rows,337500),('control',control,337600)]:
        ranks=transform({name:row[1:] for name,row in raw.items()},initial);assert ranks==r[label]['ranks']
        assert transform(ranks,initial,True)=={name:row[1:] for name,row in raw.items()};cases.append((label,ranks,r[label],seed))
    for label,ranks,fit,seed in cases:
        assert fit['status']=='HEURISTIC_CANDIDATE' and all(v!=0 for row in ranks.values() for v in row)
        prefix=[row[:2*(len(row)+1)//3-1] for row in ranks.values()];suffix=[row[2*(len(row)+1)//3-1:] for row in ranks.values()]
        assert sum(map(len,prefix))==679 and sum(map(len,suffix))==348
        freeze=fit['freeze'];assert freeze==json.loads((P/f'{label}.freeze.json').read_text()) and digest(ranks)==freeze['input_sha256'] and len(freeze['restarts'])==8
        for i,restart in enumerate(freeze['restarts']):
            key=restart['mapping'];assert restart['seed']==seed+i and len(key)==83 and all(0<=v<37 for v in key)
            assert abs(score([[key[v] for v in row] for row in prefix])['total']-restart['score'])<1e-6
        best=max(freeze['restarts'],key=lambda x:x['score']);assert freeze['mapping']==best['mapping'] and abs(freeze['score']-best['score'])<1e-6
        key=freeze['mapping'];assert digest(key)==freeze['key_sha256'];decoded={name:[key[v] for v in row] for name,row in ranks.items()};assert decoded==fit['decoded'] and fit['texts']=={name:''.join(ALPHA[v] for v in vs) for name,vs in decoded.items()}
        for what,segments in [('train_score',prefix),('suffix_score',suffix)]:
            expected=score([[key[v] for v in row] for row in segments])
            for field,value in expected.items():assert abs(value-fit[what][field])<1e-6
    out={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'fits':4,'restart_maps':32,'codec_fixture_cells':16*1027,
         'scope':'Independent cached literal/order/source/Counter-model/hash/inverse-positioncodec/carriers/allretainedmaps/scalars/freeze/fulltext audit; not all optimization proposals/global optimum/history authentication.'}
    (P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
