import collections,gzip,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def options(n):
    yield []
    for i in range(n):
        for j in range(i+1,n):yield [i,j]
    for i in range(n):
        for j in range(i+1,n):
            for k in range(j+1,n):yield [i,j,k];yield [i,k,j]
def edges(c):return {c[i]:c[(i+1)%len(c)] for i in range(len(c))}
def reference(left,right,length,n=83):
    old={};used={}
    for i in range(length):
        x,y=left[i],right[i];assert old.get(x,y)==y and used.get(y,x)==x;old[x]=y;used[y]=x
    fit={};invfit={};bad=False
    for x,y in zip(left[length:length+4],right[length:length+4]):
        if fit.get(x,y)!=y or invfit.get(y,x)!=x:bad=True
        fit[x]=y;invfit[y]=x
    candidates=[]
    if not bad:
        for cycle in options(n):
            f=edges(cycle);back={v:k for k,v in f.items()}
            if all(f.get(old[x],old[x])==y if x in old else back.get(y,y) not in used for x,y in fit.items()):candidates.append(cycle)
    queries=[]
    for at in range(length+4,len(left)):
        x=left[at];predictions=set()
        for c in candidates:
            if x in old:predictions.add(edges(c).get(old[x],old[x]))
            elif x in fit:predictions.add(fit[x])
            else:predictions.update([-1,-2]);break
        prediction=next(iter(predictions)) if len(predictions)==1 else None
        queries.append({'offset':at,'source':x,'observed':right[at],'prediction':prediction,'status':'NO_MODEL' if not candidates else 'UNKNOWN' if prediction is None else 'CORRECT' if prediction==right[at] else 'WRONG'})
    return {'old_map':sorted(old.items()),'fit_pairs':list(zip(left[length:length+4],right[length:length+4])),'candidates':candidates,'candidate_sha256':digest(candidates),'queries':queries}
def compare(expected,stored):assert json.loads(json.dumps(expected))==stored
def certificate(a,b,length):
    # Every nontrivial prescribed edge forces both endpoints into support.
    # An output y already used by the old map, assigned to a new source x,
    # requires tau^{-1}(y) OUTSIDE the old image set (injectivity).
    m=dict(zip(a[:length],b[:length]));image=set(m.values());moved=set();new=[];requirements=[]
    for x,y in zip(a[length:length+4],b[length:length+4]):
        if x in m and m[x]!=y:moved.update([m[x],y]);requirements.append([m[x],y])
        elif x not in m and y in image:moved.add(y);new.append([x,y])
    lower=len(moved)
    if new and moved<=image:lower+=1
    assert lower>3
    return {'forced_moved':sorted(moved),'prescribed_edges':requirements,'new_source_old_image':new,'needs_outside_old_image':bool(new and moved<=image),'support_lower_bound':lower}
def main():
    raw=(P/'result.json').read_bytes() if (P/'result.json').exists() else gzip.decompress((P/'result.json.gz').read_bytes());r=json.loads(raw)
    if (P/'pack.json').exists():
        receipt=json.loads((P/'pack.json').read_text());assert len(raw)==receipt['uncompressed_bytes'] and hashlib.sha256(raw).hexdigest()==receipt['uncompressed_sha256'] and sha(P/'result.json.gz')==receipt['compressed_sha256'] and gzip.decompress((P/'result.json.gz').read_bytes())==raw
    assert r['terminal']
    for f,h in r['hashes'].items():assert sha(ROOT/f)==h
    for n,count in r['tiny']:
        allowed=set()
        for p in itertools.permutations(range(n)):
            nonfixed=[i for i in range(n) if p[i]!=i]
            if len(nonfixed) in [0,2,3]:allowed.add(p)
        enumerated={tuple(edges(c).get(i,i) for i in range(n)) for c in options(n)};assert enumerated==allowed and len(enumerated)==count
    checks=0;known=0
    for index,plant in enumerate(r['plants']):
        base=plant['base'];initial=plant['initial'];ops=plant['selectors'];inv=[base.index(i) for i in range(83)];out=[];states=[]
        assert plant['seed']==342000+index;rng=random.Random(plant['seed']);rb=list(range(83));rng.shuffle(rb);ra=list(range(83));rc=list(range(83));rng.shuffle(ra);rng.shuffle(rc);assert rb==base and [ra,rc]==initial
        allowed=[j for j in range(83) if j!=0 and base[j]!=0];lo=[rng.choice(allowed) for _ in range(51)];ro=lo[:];ro[31]=next(j for j in allowed if j!=lo[31]);assert [lo,ro]==ops
        for deck,inputs in zip(initial,ops):
            position={v:i for i,v in enumerate(deck)};trace=[deck[0]]
            for t,j in enumerate(inputs):
                position={v:inv[p] for v,p in position.items()};position={v:j if p==0 else 0 if p==j else p for v,p in position.items()};trace.append(next(v for v,p in position.items() if p==0))
                if t==31:states.append(position.copy())
            out.append(trace)
        assert out==plant['traces'] and digest(out)==plant['input_sha256'] and digest([base,initial])==plant['key_sha256']
        assert [i for i,(x,y) in enumerate(zip(*ops)) if x!=y]==[31]
        old={initial[0][i]:initial[1][i] for i in range(83)};new={x:next(y for y,p in states[1].items() if p==states[0][x]) for x in range(83)}
        tau={old[x]:new[x] for x in old};assert all(edges(plant['true_correction']).get(x,x)==tau[x] for x in range(83))
        check=reference(*out,32);compare(check,plant['result']);assert plant['true_correction'] in check['candidates'];assert not any(q['status']=='WRONG' for q in check['queries']);known+=sum(q['status']=='CORRECT' for q in check['queries']);checks+=1
    a=list(range(8))+[0,1,3,4]+[2,5];b=list(range(8))+[1,2,4,5]+[0,3];compare(reference(a,b,8,8),r['negative'])
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036;certs=[]
    expected_seeds=[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'W4',71,34]];assert [c['seed'] for c in r['cases']]==expected_seeds
    for case in r['cases']:
        pa,sa,pb,sb,length=case['seed'];count=min(len(rows[pa])-sa,len(rows[pb])-sb);assert count==case['aligned_length'];a=rows[pa][sa:sa+count];b=rows[pb][sb:sb+count]
        compare(reference(a,b,length),case['result']);assert not case['result']['candidates'];certs.append({'seed':case['seed'],**certificate(a,b,length)})
    for i,ctrl in enumerate(r['controls']):
        rng=random.Random(342100+i);rename=list(range(83));rng.shuffle(rename);assert rename==ctrl['rename']
        data={name:[rename[v] for v in row] for name,row in rows.items()};assert digest(data)==ctrl['input_sha256']
        for case,answer,cert in zip(r['cases'],ctrl['answers'],certs):
            pa,sa,pb,sb,length=case['seed'];count=case['aligned_length'];a=data[pa][sa:sa+count];b=data[pb][sb:sb+count];transport=certificate(a,b,length)
            assert transport['support_lower_bound']==cert['support_lower_bound'] and transport['forced_moved']==sorted(rename[x] for x in cert['forced_moved']);assert answer['candidate_count']==0 and answer['candidate_sha256']==digest([])
            assert len(answer['queries'])==count-length-4
            for q in answer['queries']:assert q['status']=='NO_MODEL' and q['prediction'] is None and q['source']==a[q['offset']] and q['observed']==b[q['offset']]
    audit={'status':'PASS','result_uncompressed_sha256':hashlib.sha256(raw).hexdigest(),'checker_sha256':sha(Path(__file__)),'physical_fixtures':checks,'physical_cells':12*2*52,'unique_correct_fixture_predictions':known,'fixture_reserve_cells':12*16,'certificates':certs,'scope':'Exact sparse-map necessary relaxation only; not full key recovery or plaintext. All data preexposed; rename controls are invariances.'}
    (P/'check.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
