import gzip,hashlib,itertools,json,random
from collections import defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def triples(row):
    groups=defaultdict(list)
    for i,c in enumerate(row[1:]):groups[c].append(i)
    lists=[list(itertools.combinations(g,3)) for g in sorted(groups.values(),key=lambda g:(-len(g),g[0])) if len(g)>=3]
    return [list(t) for group in itertools.zip_longest(*lists) for t in group if t is not None]

def scan(row,text):
    cs=triples(row);count=max(0,len(text)-(len(row)-1)+1);values=np.fromiter(map(ord,text),dtype=np.uint32);live=np.arange(count,dtype=np.int64);failed=np.zeros(count,dtype='<u2')
    assert len(cs)<65536
    for cid,(i,j,k) in enumerate(cs,1):
        a,b,c=values[live+i],values[live+j],values[live+k];bad=(a!=b)&(a!=c)&(b!=c)
        failed[live[bad]]=cid;live=live[~bad]
        if not len(live):break
    return dict(body_length=len(row)-1,candidate_starts=count,constraints=cs,survivors=live.tolist(),rejected=count-len(live)),failed

def preflight():
    tiny=0
    for raw in itertools.product(range(3),repeat=4):
        cs=triples([0]+list(raw))
        for text in itertools.product('abc',repeat=4):
            direct=all(len({text[i] for i,c in enumerate(raw) if c==label})<=2 for label in set(raw))
            predicate=all(len({text[i],text[j],text[k]})<3 for i,j,k in cs);assert direct==predicate;tiny+=1
    physical=0
    for order in itertools.permutations(range(3)):
        for rankmap in itertools.product('abc',repeat=3):
            for raw in itertools.product(range(3),repeat=5):
                if any(a==b for a,b in zip(raw,raw[1:])):continue
                text=[]
                for previous,current in zip(raw,raw[1:]):
                    restored=[c for c in order if c!=previous];text.append(rankmap[restored.index(current)])
                assert all(len({text[i] for i,c in enumerate(raw[1:]) if c==label})<=2 for label in set(raw[1:]));physical+=1
    assert tiny==6561 and physical==7776;return tiny,physical

def plants(lengths):
    records=[]
    for size in [37,63]:
        rng=random.Random(273000+size);alphabet=''.join(chr(33+i) for i in range(size));text=''.join(rng.choice(alphabet) for _ in range(2400))
        order=list(range(83));rng.shuffle(order);rankmap=[alphabet[i%size] for i in range(82)];rng.shuffle(rankmap);rankmap.append(rng.choice(alphabet))
        slots={ch:[i for i in range(82) if rankmap[i]==ch] for ch in alphabet};raw={};starts={};results={}
        for name,length in lengths.items():
            start=rng.randrange(len(text)-(length-1)+1);starts[name]=start;row=[rng.randrange(83)]
            for ch in text[start:start+length-1]:
                restored=[c for c in order if c!=row[-1]];row.append(restored[rng.choice(slots[ch])])
            raw[name]=row;result,_=scan(row,text);assert start in result['survivors'];results[name]=result
        assert sum(map(len,raw.values()))==1036
        name=next(n for n,row in raw.items() if any(row[1:].count(c)>=3 for c in row[1:]))
        row=raw[name];positions=next(g for c in dict.fromkeys(row[1:]) if len(g:=[i for i,x in enumerate(row[1:]) if x==c])>=3)
        damaged=list(text[starts[name]:starts[name]+len(row)-1])
        for i,ch in zip(positions[:3],'abc'):damaged[i]=ch
        negative,fail=scan(row,''.join(damaged));assert negative['survivors']==[] and len(fail)==1 and fail[0]>0
        key=dict(order=order,rankmap=rankmap)
        records.append(dict(size=size,seed=273000+size,source=text,source_sha256=sha(text.encode()),key=key,key_sha256=sha(canonical(key)),raw=raw,true_starts=starts,results=results,negative=dict(panel=name,source=''.join(damaged),result=negative)))
    return records

def main():
    tiny,physical=preflight();cp=R/'data/corpus.json';data=cp.read_bytes();assert sha(data)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(data)['full'];assert sum(map(len,full.values()))==1036
    calibration=plants({n:len(row) for n,row in full.items()})
    perm=list(range(83));random.Random(273001).shuffle(perm)
    assert all(triples(row)==triples([perm[c] for c in row]) for row in full.values())
    deps=[cp,Path(__file__),P/'PLAN.md',P.parent/'lumikki_rank_source/raw_collection.txt'];assert sha(deps[-1].read_bytes())=='b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2'
    cases={}
    for mode in ['fi_letters','fi_space']:
        path=P.parent/'lumikki_rank_source'/(mode+'.normalized.txt');deps.append(path);text=path.read_text(encoding='utf-8');panels={}
        for name,row in full.items():
            result,failed=scan(row,text);blob=gzip.compress(failed.tobytes(),mtime=0);file=P/(mode+'_'+name+'.u16le.gz');file.write_bytes(blob)
            result.update(certificate_file=file.name,certificate_sha256=sha(blob),certificate_encoding='gzip little-endian uint16;0=survivor;otherwise1basedconstraint index;source start is array index');panels[name]=result
        cases[mode]=dict(source_characters=len(text),panels=panels)
    result=dict(dependencies={str(p.relative_to(R)):sha(p.read_bytes()) for p in deps},numpy=np.__version__,tiny_predicates=tiny,tiny_physical_traces=physical,plants=calibration,renaming=perm,cases=cases,coordinates='raw0basedheaderinclusivehalfopen;raw1alignsnormalizedsource_start;triplesarepayloadindices(raw-1)',scope='At most2decoded characters per current label; necessary not sufficient for restored-order previous-output omission. No source/language/cipher identification.')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({m:{n:dict(candidates=c['candidate_starts'],survivors=len(c['survivors']),constraints=len(c['constraints'])) for n,c in rec['panels'].items()} for m,rec in cases.items()}))
if __name__=='__main__':main()
