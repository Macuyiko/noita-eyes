import collections,hashlib,importlib.util,json,math,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
digest=lambda o:hashlib.sha256(canonical(o)).hexdigest()
helper=R/'experiments/word_homophony/check.py';old=json.loads((helper.parent/'check.json').read_bytes());assert sha(helper)==old['checker_sha256']
spec=importlib.util.spec_from_file_location('counter_lexical_audit',helper);audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

def fixture(source,shape,names,values,index):
    assert source['seed']==371001+index and source['offset_final20percent']==33000+3000*index;at=8*len(values)//10+source['offset_final20percent'];plain={}
    for n in names:
        length=len(shape[n])-1;plain[n]=values[at:at+length];at+=length;assert source['plaintext'][n]==plain[n] and len(plain[n])==length
    rng=random.Random(source['seed']);key=[None]*166;pools={}
    for phase in (0,1):
        count=collections.Counter(c for row in plain.values() for i,c in enumerate(row,1) if i%2==phase);groups={c:2 for c in count}
        while sum(groups.values())<83:
            c=max(groups,key=lambda c:(count[c]/(groups[c]+1),-c));groups[c]+=1
        labels=rng.sample(range(83),83);at=0
        for c in sorted(groups):
            pools[phase,c]=labels[at:at+groups[c]];at+=groups[c]
            for label in pools[phase,c]:key[2*label+phase]=c
    assert key==source['key'] and digest(key)==source['key_sha256'];raw={}
    for n in names:
        row=[rng.randrange(83)]
        for i,c in enumerate(plain[n],1):row.append(rng.choice([v for v in pools[i%2,c] if v!=row[-1]]))
        raw[n]=row;assert [key[2*v+i%2] for i,v in enumerate(row) if i]==plain[n] and all(a!=b for a,b in zip(row,row[1:]))
    assert raw==source['raw'] and source['prefix_coverage']==len({2*v+i%2 for row in raw.values() for i,v in enumerate(row) if 1<=i<2*len(row)//3})
    return sum(map(len,raw.values()))

def main():
    r=json.loads((P/'result.json').read_bytes());assert r['terminal']
    for path,h in r['hashes'].items():assert sha(R/path)==h
    alphabet,values,character=audit.audit.language('en',r['model']);_,lexical=audit.lexicon(values,alphabet,r['lexical'])
    def score(parts):
        c=character(parts);w=lexical(parts);return dict(total=c['total']+w,character=c['total'],lexical=w,chars=c['chars'],per_character=(c['total']+w)/c['chars'])
    def equal(a,b):
        assert set(a)==set(b)
        for k in a:assert abs(a[k]-b[k])<1e-6
    words=r['lexical']['proposal_words'];grouped=[i for length in range(1,13) for i,w in enumerate(words) if len(w)==length];bounds=[0]
    for length in range(1,13):bounds.append(bounds[-1]+sum(len(w)==length for w in words))
    assert r['grouped']==grouped and r['group_bounds']==bounds and sorted(grouped)==list(range(len(words)))
    assert len(r['preflight'])==2;vector_scores=0;invalid_scores=0;identical_scores=0
    for f in r['preflight']:
        key=f['key'];assert len(key)==166 and all(0<=c<37 for c in key);parts=f['raw'];flat=[v for row in parts for v in row];length=f['length'];start=f['start'];base=score([[key[v] for v in row] for row in parts])['total'];assert abs(base-f['scores'][0])<1e-6;expected=[base];states=[key];invalid=identical=scored=0
        for wi in grouped[bounds[length-1]:bounds[length]]:
            target=' '+words[wi]+' ';assigned=collections.defaultdict(set)
            for v,c in zip(flat[start:start+length+2],target):assigned[v].add(alphabet.index(c))
            if any(len(cs)>1 for cs in assigned.values()):expected.append(None);invalid+=1;continue
            trial=key[:]
            for v,cs in assigned.items():trial[v]=next(iter(cs))
            if trial==key:expected.append(None);identical+=1;continue
            value=score([[trial[v] for v in row] for row in parts])['total'];expected.append(value);states.append(trial);scored+=1
        assert len(expected)==len(f['scores'])
        for a,b in zip(expected,f['scores']):
            if a is None:assert b is None
            else:assert b is not None and abs(a-b)<1e-6
        assert (invalid,identical,scored)==(f['invalid'],f['identical'],f['scored']);assert abs(max(v for v in expected if v is not None)-f['best'])<1e-6 and f['bestkey'] in states and abs(score([[f['bestkey'][v] for v in row] for row in parts])['total']-f['best'])<1e-6;vector_scores+=scored+1;invalid_scores+=invalid;identical_scores+=identical
    corpus=json.loads((R/'data/corpus.json').read_bytes());names=corpus['names'];shape={n:corpus['full'][n] for n in names};assert sum(map(len,shape.values()))==1036 and len(r['plants'])==2
    physical=sum(fixture(s,shape,names,values,i) for i,s in enumerate(r['plants']))
    folder=R/'experiments/orientation_words';control=json.loads((folder/'control.json').read_bytes());receipt=json.loads((folder/'check.json').read_bytes());previous=json.loads((folder/'result.json').read_bytes());assert control['status']=='ADMITTED' and receipt['status']=='PASS' and receipt['control_changed_cells']==363 and sha(folder/'check.py')==receipt['checker_sha256'] and sha(folder/'result.json')==receipt['result_sha256']
    for path,h in previous['hashes'].items():assert sha(R/path)==h
    for n in names:
        before=shape[n];after=control['raw'][n];cut=2*len(before)//3
        for x,y,start in [(before,after,0),(before[:cut],after[:cut],0),(before[cut:],after[cut:],cut)]:
            a=[2*v+(start+i)%2 for i,v in enumerate(x)];b=[2*v+(start+i)%2 for i,v in enumerate(y)];assert collections.Counter(a)==collections.Counter(b) and collections.Counter(zip(a,a[1:]))==collections.Counter(zip(b,b[1:]))
    gate=all(e['passed'] for e in r['profiles'][:2]);assert r['gate']==gate and len(r['profiles'])==(4 if gate else 2)
    cases=[(f'plant{i}',{n:s['raw'][n] for n in names},371100+10*i) for i,s in enumerate(r['plants'])]
    if gate:cases.extend([('actual',shape,371500),('control',{n:control['raw'][n] for n in names},371600)])
    maps=0;stats=[0]*9;diagnostics=[];actual=[]
    for index,(entry,(name,raw,seed)) in enumerate(zip(r['profiles'],cases)):
        assert entry['name']==name;f=entry['fit'];assert f['status']=='HEURISTIC_CANDIDATE' and f['name']==name;types={n:[2*v+i%2 for i,v in enumerate(raw[n])] for n in names};prefix=[row[1:2*len(row)//3] for row in types.values()];suffix=[row[2*len(row)//3:] for row in types.values()];assert sum(map(len,prefix))==679 and sum(map(len,suffix))==348
        freeze=f['freeze'];assert freeze==json.loads((P/(name+'.frozen.json')).read_bytes()) and len(freeze['runs'])==8
        for j,run in enumerate(freeze['runs']):
            assert run['seed']==seed+j and len(run['sweep_keys'])==len(run['sweep_scores'])==16;s=run['stats'];assert len(s)==9 and s[0]==200000 and 0<=s[1]<=s[0] and s[2]==144 and s[3]<=144*max(bounds[i+1]-bounds[i] for i in range(12)) and s[4]+s[5]+s[6]==s[3] and 0<=s[7]<=144 and s[8]==s[0]+s[4];stats=[a+b for a,b in zip(stats,s)]
            for key,value in [(run['key'],run['score']),(run['final_key'],run['final_score'])]+list(zip(run['sweep_keys'],run['sweep_scores'])):
                assert len(key)==166 and all(0<=c<37 for c in key);measured=score([[key[v] for v in row] for row in prefix])['total'];assert abs(measured-value)<1e-6 and run['score']>=value-1e-6;maps+=1
            assert run['final_key']==run['sweep_keys'][-1] and abs(run['final_score']-run['sweep_scores'][-1])<1e-6
        key=freeze['key'];assert digest(key)==freeze['key_sha256'] and key in [x['key'] for x in freeze['runs']];training=score([[key[v] for v in row] for row in prefix]);assert abs(training['total']-freeze['score'])<1e-6 and training['total']>=max(x['score'] for x in freeze['runs'])-1e-6;equal(training,f['train_score']);equal(score([[key[v] for v in row] for row in suffix]),f['reserve_score']);decoded={n:[key[v] for v in types[n][1:]] for n in names};assert decoded==f['decoded'] and f['texts']=={n:''.join(alphabet[c] for c in row) for n,row in decoded.items()}
        if index<2:
            source=r['plants'][index];correct=sum(a==b for n,row in raw.items() for a,b in zip(decoded[n][2*len(row)//3-1:],source['plaintext'][n][2*len(row)//3-1:]));assert entry['reserved_correct']==correct and entry['passed']==(correct>=314);truekey=source['key'];diagnostics.append(dict(name=name,reserved_correct=correct,total=348,passed=entry['passed'],prefix_coverage=source['prefix_coverage'],true_training_score_after_selection=score([[truekey[v] for v in row] for row in prefix]),selected_training_score=training))
        else:actual.append(dict(name=name,reserve=f['reserve_score']))
    result=dict(status='PASS',full_candidate_vectors=2,finite_vector_scores=vector_scores,invalid_vector_choices=invalid_scores,duplicate_noop_choices=identical_scores,fixture_raw_cells=physical,fits=len(cases),retained_maps_checked=maps,proposal_stats=stats,gate=gate,diagnostics=diagnostics,actual=actual,result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)),counter_lexical_helper_sha256=sha(helper),reused_control_audit_sha256=sha(folder/'check.json'))
    (P/'check.json').write_bytes(json.dumps(result,indent=2).encode()+b'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
