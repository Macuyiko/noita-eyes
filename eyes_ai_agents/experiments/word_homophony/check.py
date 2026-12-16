import collections,hashlib,importlib.util,json,math,random
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
digest=lambda o:hashlib.sha256(canonical(o)).hexdigest()
helper=R/'experiments/multiplicative_reset/check.py';previous=json.loads((helper.parent/'check.json').read_bytes());assert sha(helper)==previous['checker_sha256']
spec=importlib.util.spec_from_file_location('independent_counter_model',helper);audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

def lexicon(values,alphabet,expected):
    training=values[:7*len(values)//10];text=''.join(alphabet[c] for c in training);counts=collections.Counter(text.split(' '));assert '' not in counts and dict(counts)==expected['word_counts'] and digest(counts)==expected['word_counts_sha256']
    n=sum(counts.values());alpha=1/(1+sum(len(w)*c for w,c in counts.items())/n);assert abs(alpha-expected['alpha'])<1e-15
    prefixes={''}
    for w in counts:
        for i in range(1,len(w)+1):prefixes.add(w[:i])
    prefixes=sorted(prefixes);lookup={w:i for i,w in enumerate(prefixes)};edges=np.full((len(prefixes),36),-1,dtype=np.int64);terminal=np.full(len(prefixes),-math.inf)
    for word,i in lookup.items():
        for c in range(36):
            if word+alphabet[c] in lookup:edges[i,c]=lookup[word+alphabet[c]]
        if word in counts:terminal[i]=math.log(.9*counts[word]/n)
    assert hashlib.sha256(edges.astype('<i8').tobytes()+terminal.astype('<f8').tobytes()).hexdigest()==expected['trie_sha256']
    proposals=sorted(w for w in counts if 1<=len(w)<=12);assert proposals==expected['proposal_words']
    freq=collections.Counter(training);p=[(freq[c]+.5)/(len(training)+.5*37) for c in range(37)];normalized=[v/sum(p[:36]) for v in p[:36]]
    def lexical(parts):
        result=0.
        for part in parts:
            tokens=''.join(alphabet[c] for c in part).split(' ')
            for word in tokens:
                log_fallback=math.log(.1*alpha)+len(word)*math.log1p(-alpha)+sum(math.log(normalized[alphabet.index(c)]) for c in word)
                dictionary=math.log(.9*counts[word]/n) if word in counts else -math.inf;high=max(dictionary,log_fallback);result+=high+math.log1p(math.exp(min(dictionary,log_fallback)-high))
        return result
    return counts,lexical

def fixture(source,shape,names,values,index):
    assert source['seed']==369001+index and source['offset_final20percent']==27000+3000*index;at=8*len(values)//10+source['offset_final20percent'];plain={}
    for n in names:
        length=len(shape[n])-1;plain[n]=values[at:at+length];at+=length;assert plain[n]==source['plaintext'][n] and len(plain[n])==length
    counts=collections.Counter(c for row in plain.values() for c in row);allocation={c:2 for c in counts}
    while sum(allocation.values())<83:
        c=max(allocation,key=lambda c:(counts[c]/(allocation[c]+1),-c));allocation[c]+=1
    rng=random.Random(source['seed']);labels=rng.sample(range(83),83);key=[None]*83;at=0
    for c in sorted(allocation):
        for label in labels[at:at+allocation[c]]:key[label]=c
        at+=allocation[c]
    assert key==source['key'] and digest(key)==source['key_sha256'];pools={c:[label for label in labels if key[label]==c] for c in allocation};raw={}
    for n in names:
        row=[rng.randrange(83)]
        for c in plain[n]:row.append(rng.choice([v for v in pools[c] if v!=row[-1]]))
        raw[n]=row;assert all(a!=b for a,b in zip(row,row[1:])) and [key[v] for v in row[1:]]==plain[n]
    assert raw==source['raw'] and len({v for row in raw.values() for v in row[1:2*len(row)//3]})==source['prefix_coverage']
    return sum(map(len,raw.values()))

def valid(key):return len(key)==83 and all(0<=v<37 for v in key)

def main():
    r=json.loads((P/'result.json').read_bytes());assert r['terminal']
    for filename,digest_value in r['hashes'].items():assert sha(R/filename)==digest_value
    alphabet,values,charscore=audit.language('en',r['model']);counts,lexical=lexicon(values,alphabet,r['lexical'])
    def score(parts):
        character=charscore(parts);word=lexical(parts);total=character['total']+word
        return dict(total=total,character=character['total'],lexical=word,chars=character['chars'],per_character=total/character['chars'])
    def same(a,b):
        assert set(a)==set(b)
        for k in a:assert abs(a[k]-b[k])<1e-6,(k,a[k],b[k])
    assert len(r['preflight']['objectives'])==32 and len(r['preflight']['word_assignments'])==16
    for f in r['preflight']['objectives']:
        assert valid(f['key']);same(score([[f['key'][v] for v in row] for row in f['raw']]),f['score'])
    for f in r['preflight']['word_assignments']:
        assignments=collections.defaultdict(set)
        for v,c in zip(f['types'],f['text']):assignments[v].add(alphabet.index(c))
        if any(len(cs)>1 for cs in assignments.values()):assert f['answer'] is None
        else:
            expected=f['key'][:]
            for v,cs in assignments.items():expected[v]=next(iter(cs))
            assert f['answer']==expected
    corpus=json.loads((R/'data/corpus.json').read_bytes());names=corpus['names'];shape={n:corpus['full'][n] for n in names};assert sum(map(len,shape.values()))==1036 and len(r['plants'])==2
    cells=sum(fixture(source,shape,names,values,i) for i,source in enumerate(r['plants']))
    ci=json.loads((R/'experiments/omission_actual/inputs.json').read_bytes());control=dict(zip(names,next(x['full'] for x in ci['cases'] if x['name']=='control')));c3=lambda rows:collections.Counter(tuple(row[i:i+3]) for row in rows.values() for i in range(1,2*len(row)//3-2));assert c3(shape)!=c3(control)
    gate=all(x['passed'] for x in r['profiles'][:2]);assert r['gate']==gate and len(r['profiles'])==(4 if gate else 2);cases=[(f'plant{i}',{n:source['raw'][n] for n in names},369100+10*i) for i,source in enumerate(r['plants'])]
    if gate:cases.extend([('actual',shape,369500),('control',control,369600)])
    maps=0;stats=[0]*7;diagnostics=[];actual=[]
    for index,(entry,(name,raw,seed)) in enumerate(zip(r['profiles'],cases)):
        assert entry['name']==name;f=entry['fit'];assert f['status']=='HEURISTIC_CANDIDATE' and f['name']==name
        prefix=[raw[n][1:2*len(raw[n])//3] for n in names];suffix=[raw[n][2*len(raw[n])//3:] for n in names];assert sum(map(len,prefix))==679 and sum(map(len,suffix))==348
        freeze=f['freeze'];assert freeze==json.loads((P/(name+'.frozen.json')).read_bytes()) and len(freeze['runs'])==8
        for j,run in enumerate(freeze['runs']):
            assert run['seed']==seed+j and len(run['checkpoint_keys'])==len(run['checkpoint_scores'])==25
            s=run['stats'];assert len(s)==7 and sum(s[:3])==250000 and 0<=s[3]<=s[2] and s[6]==250000-s[3] and s[4]<=s[0]+s[1] and s[5]<=s[2]-s[3]
            stats=[a+b for a,b in zip(stats,s)]
            for key,value in [(run['key'],run['score']),(run['final_key'],run['final_score'])]+list(zip(run['checkpoint_keys'],run['checkpoint_scores'])):
                assert valid(key);measured=score([[key[v] for v in row] for row in prefix])['total'];assert abs(value-measured)<1e-6 and run['score']>=value-1e-6;maps+=1
            assert run['final_key']==run['checkpoint_keys'][-1] and abs(run['final_score']-run['checkpoint_scores'][-1])<1e-6
        key=freeze['key'];assert valid(key) and digest(key)==freeze['key_sha256'] and key in [x['key'] for x in freeze['runs']];training=score([[key[v] for v in row] for row in prefix]);assert abs(training['total']-freeze['score'])<1e-6 and training['total']>=max(x['score'] for x in freeze['runs'])-1e-6
        same(training,f['train_score']);same(score([[key[v] for v in row] for row in suffix]),f['reserve_score']);decoded={n:[key[v] for v in raw[n][1:]] for n in names};assert decoded==f['decoded'] and f['texts']=={n:''.join(alphabet[c] for c in row) for n,row in decoded.items()}
        if index<2:
            source=r['plants'][index];correct=sum(a==b for n,row in raw.items() for a,b in zip(decoded[n][2*len(row)//3-1:],source['plaintext'][n][2*len(row)//3-1:]));assert entry['reserved_correct']==correct and entry['passed']==(correct>=314);truekey=source['key'];diagnostics.append(dict(name=name,reserved_correct=correct,total=348,passed=entry['passed'],prefix_coverage=source['prefix_coverage'],post_selection_true_training_score=score([[truekey[v] for v in row] for row in prefix]),selected_training_score=training))
        else:actual.append(dict(name=name,reserve=f['reserve_score'],untrained_types=sorted(set(range(83))-{v for row in prefix for v in row})))
    receipt=dict(status='PASS',fits=len(cases),preflight_objectives=32,preflight_word_assignments=16,fixture_raw_cells=cells,retained_maps_checked=maps,proposal_stats=stats,gate=gate,diagnostics=diagnostics,actual=actual,result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)),counter_helper_sha256=sha(helper))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
