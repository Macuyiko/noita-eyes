import bisect,collections,hashlib,itertools,json,math,random,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    r=json.loads((P/'result.json').read_text());assert r['terminal']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    oldpath=ROOT/'experiments/learned_digraphs/result.json';assert sha(oldpath)=='b32b8ab40b74e6da91af2218ed69bab20ad5938a88a1594ddfa60cd2adfb91e4';old=json.loads(oldpath.read_text());prior=json.loads((ROOT/'experiments/learned_digraphs/check.json').read_text());assert prior['status']=='PASS' and prior['result_sha256']==sha(oldpath) and prior['checker_sha256']==sha(ROOT/'experiments/learned_digraphs/check.py')=='e3a3be3f185b20bb55d9ffd30d7ae37e7de68c753ebb9cbf300fc4185c3f5f6a'
    for name,h in old['hashes'].items():assert sha(ROOT/name)==h
    m=model('en');assert r['model']==old['model']=={k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']};assert r['pair_weights']==old['pair_weights'];quad=m['quad_scores'];p=m['unigrams'];n=37;alphabet=m['alphabet'];weights=r['pair_weights']
    def score(rows):
        grams=collections.Counter(tuple(row[i:i+4]) for row in rows for i in range(len(row)-3));counts=collections.Counter(v for row in rows for v in row);length=sum(counts.values());markov=math.fsum(count*float(quad[((a*n+b)*n+c)*n+d]) for (a,b,c,d),count in grams.items());prior=-math.fsum(count*math.log(count/(length*float(p[c]))) for c,count in counts.items());return {'total':markov+prior,'markov':markov,'monogram_prior':prior,'chars':length,'windows':sum(grams.values()),'per_character':(markov+prior)/length}
    def expand(rows):return [[2*v+j for v in row for j in [0,1]] for row in rows]
    def valid(key):return len(key)==166 and all(0<=v<37 for v in key) and len({tuple(key[2*j:2*j+2]) for j in range(83)})==83
    finite=0
    for f in r['preflight']:
        key=f['key'];assert valid(key);rows=expand(f['raw']);before=score([[key[v] for v in row] for row in rows])['total'];label=f['label'];owners={tuple(key[2*j:2*j+2]):j for j in range(83)};count=0
        for pair,delta in enumerate(f['deltas']):
            chars=divmod(pair,n)
            if chars in owners and owners[chars]!=label:assert delta is None;continue
            trial=key[:];trial[2*label:2*label+2]=chars;after=score([[trial[v] for v in row] for row in rows])['total'];assert delta is not None and abs(after-before-delta)<1e-6;count+=1
        assert count==f['evaluated']==1287;finite+=count
    shape=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,shape.values()))==1036
    for index,plant in enumerate(r['plants']):
        assert plant['seed']==347001+index;rng=random.Random(plant['seed']);pairs=[];cumulative=list(itertools.accumulate(weights))
        while len(pairs)<83:
            v=bisect.bisect(cumulative,rng.random()*cumulative[-1],0,len(cumulative)-1)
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
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(shape,next(c['full'] for c in ci['cases'] if c['name']=='control')));data=[('plant0',r['plants'][0]['raw'],347100),('plant1',r['plants'][1]['raw'],347110),('actual',shape,347500),('control',control,347600)];assert [e['label'] for e in r['profiles']]==[d[0] for d in data];sweep_checks=0;diagnosis=[]
    for index,(e,(label,raw,seed)) in enumerate(zip(r['profiles'],data)):
        assert e['input_sha256']==digest(raw);f=e['result'];assert f['status']=='HEURISTIC_CANDIDATE';freeze=f['freeze'];assert freeze==json.loads((P/(label+'.freeze.json')).read_text()) and freeze['input_sha256']==digest(raw);assert len(freeze['runs'])==8;prefix=expand([row[1:2*len(row)//3] for row in raw.values()]);suffix=expand([row[2*len(row)//3:] for row in raw.values()]);assert sum(map(len,prefix))==1358 and sum(map(len,suffix))==696
        for i,run in enumerate(freeze['runs']):
            assert run['seed']==seed+i and run['evaluated']==16*83*1287 and 0<=run['changed']<=16*83 and len(run['sweep_keys'])==len(run['sweep_scores'])==16
            for key,s in [(run['key'],run['score']),(run['final_key'],run['final_score'])]+list(zip(run['sweep_keys'],run['sweep_scores'])):
                assert valid(key);measured=score([[key[v] for v in row] for row in prefix])['total'];assert abs(measured-s)<1e-6 and run['score']>=s-1e-6
            assert run['final_key']==run['sweep_keys'][-1] and abs(run['final_score']-run['sweep_scores'][-1])<1e-6;sweep_checks+=16
        selected=max(freeze['runs'],key=lambda v:v['score']);key=freeze['key'];assert key==selected['key'] and freeze['score']==selected['score'] and freeze['key_sha256']==digest(key);decoded={name:[key[2*v+j] for v in row[1:] for j in [0,1]] for name,row in raw.items()};assert decoded==f['decoded'] and f['texts']=={name:''.join(alphabet[v] for v in row) for name,row in decoded.items()}
        for field,segments in [('train_score',prefix),('reserve_score',suffix)]:
            measured=score([[key[v] for v in row] for row in segments])
            for k,v in measured.items():assert abs(v-f[field][k])<1e-6
        if index<2:
            truth=r['plants'][index]['plaintext'];correct=sum(a==b for name,row in raw.items() for a,b in zip(decoded[name][2*(2*len(row)//3-1):],truth[name][2*(2*len(row)//3-1):]));blocks=sum(decoded[name][2*i:2*i+2]==truth[name][2*i:2*i+2] for name,row in raw.items() for i in range(2*len(row)//3-1,len(row)-1));assert correct==e['reserve_characters_correct'] and blocks==e['reserve_blocks_correct'];truekey=r['plants'][index]['key'];diagnosis.append({'label':label,'post_selection_no_refit':True,'true_training_score':score([[truekey[v] for v in row] for row in prefix])['total'],'selected_training_score':freeze['score']})
    c3=lambda rows:collections.Counter(tuple(row[i:i+3]) for row in rows.values() for i in range(1,2*len(row)//3-2));assert c3(shape)!=c3(control)
    audit={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'prior_independent_LM_audit_sha256':sha(ROOT/'experiments/learned_digraphs/check.json'),'full_conditional_vectors':2,'finite_conditional_scores_checked':finite,'invalid_choices_checked':2*82,'best_final_maps_checked':64,'sweep_maps_checked':sweep_checks,'valid_pair_scores_evaluated':4*8*16*83*1287,'post_selection_diagnostics':diagnosis,'scope':'Independent Counter rescoring/full conditional vectors/source-pool RNG/retained best-final-sweep keys/selection/freezes/fulltexts/coordinates; LM table identity bound to N346independent full-table audit. Not all heatbath draws/conditional vectors or global optimum.'};(P/'check.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
