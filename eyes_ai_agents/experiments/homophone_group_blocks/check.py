"""Independent scalar/source audit. Does not import the producer or optimizer."""
import collections,hashlib,importlib.util,json,math,random,re
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent;ABC='ABCDEFGHIJKLMNOPQRSTUVWXYZ '
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()

def main():
    result=json.loads((H/'result.json').read_bytes());assert result['terminal']
    for path,h in result['hashes'].items():assert sha(R/path)==h
    corpus=json.loads((R/'data/corpus.json').read_bytes());names=corpus['names'];shape={n:corpus['full'][n] for n in names};assert sum(map(len,shape.values()))==1036
    # Reuse only the independently audited raw-glyph physical labelling routine.
    path=R/'experiments/orientation_words/check.py';receipt=json.loads((path.parent/'check.json').read_bytes())
    assert sha(path)==receipt['checker_sha256']
    spec=importlib.util.spec_from_file_location('orientation_physical_audit',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    assert module.physical(shape)==1036
    table=(R/'experiments/azdecrypt_resource/model.bin').read_bytes();assert len(table)==27**5
    assert hashlib.sha256(table).hexdigest()=='04e19874b16b10829113f84b7cf512653af7a8b2b3e0a5738661d93fa7f213a8'
    def score(parts):
        counts=collections.Counter(x for row in parts for x in row);length=sum(counts.values());h=-sum((v/length)*math.log2(v/length) for v in counts.values());total=0;windows=0
        for row in parts:
            for i in range(len(row)-4):
                address=sum(row[i+j]*27**(4-j) for j in range(5));total+=table[address];windows+=1
        return dict(score=total*h/windows,byte_sum=total,windows=windows,entropy=h)
    def same(a,b):
        assert a.keys()==b.keys()
        for k in a:assert abs(a[k]-b[k])<1e-7,(k,a[k],b[k])
    for f in result['warmup_preflight']['objectives']:same(score([[f['key'][v] for v in row] for row in f['rows']]),f['score'])
    assert len(result['warmup_preflight']['objectives'])==32 and len(result['warmup_preflight']['conditionals'])==8
    for record in result['warmup_preflight']['conditionals']:
        fixture=result['warmup_preflight']['objectives'][record['fixture']]
        for c,expected in enumerate(record['scores']):
            key=fixture['key'][:];key[record['type']]=c;actual=score([[key[v] for v in row] for row in fixture['rows']]);assert abs(actual['score']-expected)<1e-7
    assert len(result['group_preflight'])==2
    for fixture,m in zip(result['group_preflight'],[5,7]):
        assert len(fixture['variables'])==m and len(fixture['scores'])==2**m
        a,b=fixture['a'],fixture['b'];base=fixture['key'];best=fixture['scores'][0];selected=0
        for step in range(2**m):
            mask=step^(step>>1);key=base[:]
            for bit,v in enumerate(fixture['variables']):
                assert key[v] in [a,b]
                if mask>>bit&1:key[v]=b if key[v]==a else a
            value=score([[key[v] for v in row] for row in fixture['rows']])['score']
            assert abs(value-fixture['scores'][mask])<1e-7
            if fixture['scores'][mask]>best+1e-10:best=fixture['scores'][mask];selected=mask
        key=base[:]
        for bit,v in enumerate(fixture['variables']):
            if selected>>bit&1:key[v]=b if key[v]==a else a
        assert key==fixture['selected_key'] and selected==fixture['selected_mask'] and abs(best-fixture['score'])<1e-7
    source=R/'experiments/homophonic_language/resources/en.txt';text=source.read_text(encoding='utf-8-sig')
    a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M).end();b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M).start()
    normalized=re.sub(' +',' ',re.sub('[^A-Z]',' ',text[a:b].upper())).strip();values=list(map(ABC.index,normalized))
    assert result['source']==dict(source_sha256=sha(source),normalized_sha256=hashlib.sha256(normalized.encode()).hexdigest(),length=len(values))
    counts=collections.Counter(values[:7*len(values)//10]);denom=7*len(values)//10+13.5
    assert all(abs(result['probabilities'][c]-(counts[c]+.5)/denom)<1e-14 for c in range(27))
    control=json.loads((R/'experiments/orientation_words/control.json').read_bytes());assert control['status']=='ADMITTED'
    protected=module.repeated(shape);assert protected==module.repeated(control['raw']);atoms=0
    changed=0
    for n in names:
        row=shape[n];other=control['raw'][n];assert len(row)==len(other);cut=2*len(row)//3
        changed+=sum(a!=b for a,b in zip(row,other))
        for start,end in [(0,cut),(cut-1,len(row))]:
            proof=next(p for p in control['proof'][n] if p['start']==start)
            atoms+=module.cert(row[start:end],other[start:end],proof,protected)
        assert not any(a==b for a,b in zip(other,other[1:]))
    assert changed==result['control_changed'] and changed>=64
    c5=lambda data:collections.Counter(tuple(2*row[i+j]+(i+j)%2 for j in range(5)) for row in data.values() for i in range(1,2*len(row)//3-4))
    assert c5(shape)!=c5(control['raw'])
    assert len(result['plants'])==2
    for index,p in enumerate(result['plants']):
        assert p['seed']==377001+index and p['offset']==45000+3000*index
        at=8*len(values)//10+p['offset'];plain={}
        for n in names:
            plain[n]=values[at:at+len(shape[n])-1];at+=len(shape[n])-1
        assert plain==p['plaintext']
        rng=random.Random(p['seed']);key=[None]*166;pools={}
        for phase in (0,1):
            freq=collections.Counter(c for n in names for i,c in enumerate(plain[n],1) if i%2==phase);alloc={c:2 for c in freq}
            while sum(alloc.values())<83:
                c=max(alloc,key=lambda c:(freq[c]/(alloc[c]+1),-c));alloc[c]+=1
            labels=rng.sample(range(83),83);cursor=0
            for c in sorted(alloc):
                pool=labels[cursor:cursor+alloc[c]];cursor+=alloc[c];pools[phase,c]=pool
                for v in pool:key[2*v+phase]=c
        assert key==p['key'] and digest(key)==p['key_sha256']
        raw={}
        for n in names:
            row=[rng.randrange(83)]
            for i,c in enumerate(plain[n],1):row.append(rng.choice([v for v in pools[i%2,c] if v!=row[-1]]))
            raw[n]=row;assert [key[2*v+i%2] for i,v in enumerate(row) if i]==plain[n]
        assert raw==p['raw'] and sum(map(len,raw.values()))==1036
    maps=0;gate=True;fitcount=0
    for index,profile in enumerate(result['profiles']):
        name=profile['name'];fit=profile['fit'];assert fit['status']=='HEURISTIC_CANDIDATE'
        if name.startswith('plant'):
            ix=int(name[-1]);raw=result['plants'][ix]['raw'];seed=377100+10*ix
        else:raw=shape if name=='actual' else control['raw'];seed=377500 if name=='actual' else 377600
        prefix=[[2*v+i%2 for i,v in enumerate(raw[n]) if 1<=i<2*len(raw[n])//3] for n in names]
        suffix=[[2*v+i%2 for i,v in enumerate(raw[n]) if i>=2*len(raw[n])//3] for n in names]
        assert sum(map(len,prefix))==679 and sum(map(len,suffix))==348
        def keyscore(k):
            assert len(k)==166 and all(isinstance(c,int) and 0<=c<27 for c in k)
            return score([[k[v] for v in row] for row in prefix])
        f=fit['frozen'];assert json.loads((H/(name+'.frozen.json')).read_bytes())==f
        assert len(f['runs'])==8 and f['input_sha256']==digest(raw)
        block_seed=(377200+10*ix) if name.startswith('plant') else (377700 if name=='actual' else 377800)
        for j,run in enumerate(f['runs']):
            w=run['warmup']
            assert run['seed']==seed+j and run['block_seed']==block_seed+j and w['evaluations']==32*166*27
            retained=[(w['initial'],w['initial_score']),(w['key'],w['score']),(w['final'],w['final_score']),*zip(w['trace_keys'],w['trace_scores']),*zip(run['block_keys'],run['block_scores'])]
            assert len(w['trace_keys'])==len(w['trace_scores'])==32
            assert len(run['block_keys'])==len(run['block_scores'])==len(run['block_evaluations'])==len(run['block_changes'])==4
            for k,s in retained:assert abs(keyscore(k)['score']-s)<1e-7;maps+=1
            assert w['score']>=max(w['trace_scores']+[w['initial_score']])-1e-7
            assert w['trace_keys'][-1]==w['final'] and w['trace_scores'][-1]==w['final_score']
            previous=w['score']
            for score_value,evaluations,changes in zip(run['block_scores'],run['block_evaluations'],run['block_changes']):
                assert score_value>=previous-1e-7 and 351<=evaluations<=351*4096 and 0<=changes<=351
                previous=score_value
            assert run['key']==run['block_keys'][-1] and abs(run['score']-run['block_scores'][-1])<1e-7
        selected=max(f['runs'],key=lambda r:r['score']);assert selected['key']==f['key'] and selected['score']==f['score'] and digest(f['key'])==f['key_sha256']
        key=f['key'];same(keyscore(key),fit['train']);same(score([[key[v] for v in row] for row in suffix]),fit['reserve'])
        decoded={n:[key[2*v+i%2] for i,v in enumerate(raw[n]) if i] for n in names}
        assert decoded==fit['decoded'] and {n:''.join(ABC[c] for c in decoded[n]) for n in names}==fit['texts']
        if name.startswith('plant'):
            truth=result['plants'][ix];correct=sum(x==y for n in names for x,y in zip(decoded[n][2*len(raw[n])//3-1:],truth['plaintext'][n][2*len(raw[n])//3-1:]))
            assert correct==profile['reserved_correct'] and profile['passed']==(correct>=314);gate&=profile['passed'];same(keyscore(truth['key']),profile['true_train'])
        fitcount+=1
    assert gate==result['gate'] and fitcount==(4 if gate else 2)
    out=dict(status='PASS',maps_checked=maps,group_assignment_checks=160,group_candidates=sum(sum(run['block_evaluations']) for profile in result['profiles'] for run in profile['fit']['frozen']['runs']),preflight_objectives=32,conditional_entries=216,physical_cells=1036,control_atoms=atoms,source_raw_cells=2072,gate=gate,result_sha256=sha(H/'result.json'),checker_sha256=sha(H/'check.py'))
    (H/'check.json').write_bytes(canonical(out)+b'\n');print(json.dumps(out))

if __name__=='__main__':main()
