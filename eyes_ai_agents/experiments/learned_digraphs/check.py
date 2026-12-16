import bisect,collections,hashlib,itertools,json,math,random,re,string,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    r=json.loads((P/'result.json').read_text());assert r['terminal']
    for path,h in r['hashes'].items():assert sha(ROOT/path)==h
    path=ROOT/'experiments/homophonic_language/resources/en.txt';lines=path.read_text(encoding='utf-8-sig').splitlines();begin=next(i for i,v in enumerate(lines) if v.startswith('*** START OF '));end=next(i for i,v in enumerate(lines) if v.startswith('*** END OF '));alphabet=string.ascii_lowercase+string.digits+' ';body=unicodedata.normalize('NFC','\n'.join(lines[begin+1:end])).lower();body=re.sub(' +',' ',''.join(c if c in alphabet[:-1] else ' ' for c in body)).strip();values=np.array([alphabet.index(c) for c in body],np.int64);train=values[:7*len(values)//10];n=37
    assert r['model']['alphabet']==alphabet and r['model']['source_sha256']==sha(path) and r['model']['normalized_sha256']==hashlib.sha256(body.encode()).hexdigest()
    counters=[collections.Counter(zip(*(train[i:] for i in range(k)))) for k in range(1,5)];tables=[]
    for k,c in enumerate(counters,1):
        a=np.zeros((n,)*k)
        for key,count in c.items():a[key]=count
        tables.append(a)
    p1=(tables[0]+.5)/(len(train)+.5*n);p2=(tables[1]+20*p1[None,:])/(tables[1].sum(axis=-1)[:,None]+20);p3=(tables[2]+20*p2[None,:,:])/(tables[2].sum(axis=-1)[:,:,None]+20);p4=(tables[3]+20*p3[None,:,:,:])/(tables[3].sum(axis=-1)[:,:,:,None]+20);quad=np.log(p4).ravel();assert hashlib.sha256(quad.astype('<f8').tobytes()+p1.astype('<f8').tobytes()).hexdigest()==r['model']['model_sha256']
    weights=(tables[1].ravel()+.5);weights/=weights.sum();assert weights.tolist()==r['pair_weights'] and hashlib.sha256(weights.astype('<f8').tobytes()).hexdigest()==r['pair_weights_sha256']
    def score(rows):
        grams=collections.Counter(tuple(row[i:i+4]) for row in rows for i in range(len(row)-3));counts=collections.Counter(c for row in rows for c in row);length=sum(counts.values());markov=math.fsum(count*float(quad[((a*n+b)*n+c)*n+d]) for (a,b,c,d),count in grams.items());prior=-math.fsum(count*math.log(count/(length*float(p1[c]))) for c,count in counts.items());return {'total':markov+prior,'markov':markov,'monogram_prior':prior,'chars':length,'windows':sum(grams.values()),'per_character':(markov+prior)/length}
    for f in r['preflight']:
        old=f['before_key'];new=old[:]
        for i,v in zip(f['indices'],f['new']):new[i]=v
        a=score([[old[v] for v in row] for row in f['rows']]);b=score([[new[v] for v in row] for row in f['rows']]);assert abs(a['total']-f['before_score'])<1e-6 and abs(b['total']-f['after_score'])<1e-6 and abs((b['total']-a['total'])-f['delta'])<1e-6
        changed=set(f['indices']);touched=sum(any(v in changed for v in row[i:i+4]) for row in f['rows'] for i in range(len(row)-3));assert touched==f['touched']
    shape=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,shape.values()))==1036
    for index,plant in enumerate(r['plants']):
        assert plant['seed']==346001+index;rng=random.Random(plant['seed']);pairs=[];cumulative=list(itertools.accumulate(weights));total=cumulative[-1]
        while len(pairs)<83:
            v=bisect.bisect(cumulative,rng.random()*total,0,len(cumulative)-1)
            if v not in pairs:pairs.append(v)
        assert pairs==plant['pairs'];key=[v for pair in pairs for v in divmod(pair,n)];assert key==plant['key'] and digest(key)==plant['key_sha256'];bodies={};plain={}
        for name,row in shape.items():
            context=[36,36,36];last=-1;out=[];text=[]
            for _ in range(len(row)-1):
                logs=[]
                for label,pair in enumerate(pairs):
                    a,b=divmod(pair,n);x,y,z=context[-3:];logs.append(-math.inf if label==last else float(quad[((x*n+y)*n+z)*n+a]+quad[((y*n+z)*n+a)*n+b]))
                peak=max(logs);cum=list(itertools.accumulate(math.exp(v-peak) for v in logs));label=bisect.bisect(cum,rng.random()*cum[-1],0,len(cum)-1);a,b=divmod(pairs[label],n);out.append(label);text.extend([a,b]);context.extend([a,b]);last=label
            bodies[name]=out;plain[name]=text
        raw={name:[rng.randrange(83)]+row for name,row in bodies.items()};assert raw==plant['raw'] and plain==plant['plaintext'] and digest(raw)==plant['input_sha256'];assert all([key[2*v+j] for v in row for j in [0,1]]==plain[name] for name,row in bodies.items());assert len({v for row in bodies.values() for v in row})==plant['full_coverage'] and len({v for row in raw.values() for v in row[1:2*len(row)//3]})==plant['prefix_coverage']
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(shape,next(c['full'] for c in ci['cases'] if c['name']=='control')));profiles=[('plant0',r['plants'][0]['raw'],346100),('plant1',r['plants'][1]['raw'],346110),('actual',shape,346500),('control',control,346600)];assert [e['label'] for e in r['profiles']]==[v[0] for v in profiles];diagnosis=[]
    for index,(entry,(label,raw,seed)) in enumerate(zip(r['profiles'],profiles)):
        assert entry['input_sha256']==digest(raw);f=entry['result'];assert f['status']=='HEURISTIC_CANDIDATE';freeze=f['freeze'];assert freeze==json.loads((P/(label+'.freeze.json')).read_text()) and freeze['input_sha256']==digest(raw);assert len(freeze['runs'])==8;prefix=[[2*v+j for v in row[1:2*len(row)//3] for j in [0,1]] for row in raw.values()];suffix=[[2*v+j for v in row[2*len(row)//3:] for j in [0,1]] for row in raw.values()];assert sum(map(len,prefix))==1358 and sum(map(len,suffix))==696
        for i,run in enumerate(freeze['runs']):
            key=run['key'];assert run['seed']==seed+i and run['nominal_proposals']==250000 and len(key)==166 and all(0<=v<37 for v in key) and len({tuple(key[2*j:2*j+2]) for j in range(83)})==83;scalar=score([[key[v] for v in row] for row in prefix])['total'];assert abs(scalar-run['score'])<1e-6 and abs(scalar-run['scalar_score'])<1e-6
        selected=max(freeze['runs'],key=lambda run:run['score']);assert freeze['key']==selected['key'] and freeze['score']==selected['score'] and freeze['key_sha256']==digest(freeze['key']);key=freeze['key'];decoded={name:[key[2*v+j] for v in row[1:] for j in [0,1]] for name,row in raw.items()};assert decoded==f['decoded'] and f['texts']=={name:''.join(alphabet[v] for v in row) for name,row in decoded.items()}
        for field,segments in [('train_score',prefix),('reserve_score',suffix)]:
            measured=score([[key[v] for v in row] for row in segments])
            for k,v in measured.items():assert abs(v-f[field][k])<1e-6
        if index<2:
            true=r['plants'][index]['plaintext'];correct=sum(a==b for name,row in raw.items() for a,b in zip(decoded[name][2*(2*len(row)//3-1):],true[name][2*(2*len(row)//3-1):]));blocks=sum(decoded[name][2*i:2*i+2]==true[name][2*i:2*i+2] for name,row in raw.items() for i in range(2*len(row)//3-1,len(row)-1));assert correct==entry['reserve_characters_correct'] and blocks==entry['reserve_blocks_correct'];truekey=r['plants'][index]['key'];diagnosis.append({'label':label,'post_selection_no_refit':True,'true_training_score':score([[truekey[v] for v in row] for row in prefix])['total'],'selected_training_score':freeze['score']})
    c3=lambda data:collections.Counter(tuple(row[i:i+3]) for row in data.values() for i in range(1,2*len(row)//3-2));assert c3(shape)!=c3(control)
    out={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'fits':4,'retained_maps':32,'nominal_proposals':8000000,'preflight_delta_checks':128,'decoded_actual_control_characters':4108,'post_selection_diagnostics':diagnosis,'scope':'Independent Counter model tables/source normalization/pair weights/generator randomness/all retained maps/full scores/freezes/full texts/coordinate checks; not every stochastic proposal, global optimum or normalized restricted-codebook likelihood.'};(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
