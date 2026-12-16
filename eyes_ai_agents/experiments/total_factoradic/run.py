"""Finite encoder-totality diagnostic; no learning or plaintext inference."""
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';N99=ROOT/'experiments/factoradic_language/results'
spec=importlib.util.spec_from_file_location('n100_frozen_group',ROOT/'experiments/factoradic_walk/kernel.py');K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
ALL=(1<<83)-1
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)

def masks():return [sum(1<<g for g in range(83) if any(x!=0 and K.MUL[g][x]<83 for x in pair)) for pair in K.COSETS]
def validity(mapping,available):
    assert len(mapping)==60 and all(isinstance(v,int) and v>=0 for v in mapping)
    covered={}
    for c,char in enumerate(mapping):covered[char]=covered.get(char,0)|available[c]
    dead=sum((ALL^v).bit_count() for v in covered.values());witness=None
    for char,coverage in sorted(covered.items()):
        if coverage==ALL:continue
        bad=ALL^coverage;g=(bad&-bad).bit_length()-1;pool=[c for c,v in enumerate(mapping) if v==char]
        witness=dict(state=g,character=char,classes=pool,operators=[dict(class_id=c,operator=x,successor=K.MUL[g][x]) for c in pool for x in K.COSETS[c] if x!=0]);break
    return dict(total=dead==0,image_size=len(covered),dead_state_character_pairs=dead,earliest_bad=witness)

def choices(mapping,g,char):return [x for c,v in enumerate(mapping) if v==char for x in K.COSETS[c] if x!=0 and K.MUL[g][x]<83]
def encode(mapping,g,word,rng):
    raw=[g];operators=[]
    for char in word:
        allowed=choices(mapping,g,char)
        if not allowed:raise ValueError('Requestedcharacterhasnoallowedoperation')
        x=rng.choice(allowed);g=K.MUL[g][x];raw.append(g);operators.append(x)
    return raw,operators

def main():
    started=time.monotonic();OUT.mkdir();available=masks();universal=[c for c,v in enumerate(available) if v==ALL]
    edges=[(a,b) for a in range(60) for b in range(a+1,60) if available[a]|available[b]==ALL]
    used=set(universal);matching=[]
    for a,b in edges:
        if a not in used and b not in used:matching.append((a,b));used|={a,b}
    constructions=[]
    for size in [26,27,29,30]:
        groups=[[u] for u in universal[:size]];need=size-len(groups)
        if need>len(matching):constructions.append(dict(alphabet_size=size,status='UNKNOWN_CONSTRUCTION',reason='GREEDYmatchinginsufficient'));continue
        groups+=[list(edge) for edge in matching[:need]];mapping=[0]*60
        for char,pool in enumerate(groups):
            for c in pool:mapping[c]=char
        v=validity(mapping,available);assert v['total'] and v['image_size']==size;channels=0
        for g in range(83):
            destinations=set()
            for char in range(size):
                ops=choices(mapping,g,char);assert ops
                for x in ops:
                    nxt=K.MUL[g][x];assert nxt<83 and nxt!=g and mapping[K.CLASS[K.MUL[K.INV[g]][nxt]]]==char;destinations.add(nxt);channels+=1
            assert destinations==set(range(83))-{g}
        streams=[]
        for i in range(4):
            s=int.from_bytes(hashlib.sha256(f'N100|{size}|{i}'.encode()).digest()[:8],'big');rng=random.Random(s);word=[rng.randrange(size) for _ in range(1000)];raw,ops=encode(mapping,0,word,rng)
            assert all(a!=b and 0<=b<83 for a,b in zip(raw,raw[1:]))
            assert [mapping[K.CLASS[K.MUL[K.INV[a]][b]]] for a,b in zip(raw,raw[1:])]==word
            streams.append(dict(seed=s,plaintext_colors=word,raw_states=raw,operators=ops))
        constructions.append(dict(alphabet_size=size,status='CONSTRUCTED_COMPATIBILITY_ONLY',mapping=mapping,key_sha256=digest(mapping),groups=groups,validity=v,valid_channels=channels,streams=streams))
    # Real validators are exercised on actual constructed mapping/state inputs.
    example=next(c for c in constructions if 'mapping' in c);bad=list(example['mapping']);j=next(c for c,v in enumerate(available) if v!=ALL);bad=[0]*60;bad[j]=1;assert not validity(bad,available)['total']
    try:encode(example['mapping'],0,[example['alphabet_size']],random.Random(0))
    except ValueError:pass
    else:raise AssertionError('Emptyrequestedpoolaccepted')
    prior=read(N99/'index.json');diagnostics=[];source_keys=[]
    for name,h in prior['result_hashes'].items():
        p=N99/name/'result.json';assert sha(p)==h;r=read(p);fit=r['fit']
        for i,restart in enumerate(fit['restarts']):
            mapping=restart['mapping'];assert digest(mapping)==restart['key_sha256']
            diagnostics.append(dict(source=name,source_result_sha256=h,restart=i,selected=i==fit['selected_restart'],key_sha256=restart['key_sha256'],validity=validity(mapping,available)))
        if name.split('/')[1].startswith('plant'):
            source=N99/name/'source.json';s=read(source);source_keys.append(dict(source=name,source_sha256=sha(source),key_sha256=s['key_sha256'],validity=validity(s['mapping'],available)))
    assert len(diagnostics)==608 and len(source_keys)==8 and time.monotonic()-started<120
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    report=dict(experiment='N100',available_state_masks=[str(v) for v in available],universal_classes=universal,covering_pair_edges=edges,greedy_matching=matching,constructions=constructions,
        frozen_key_diagnostics=diagnostics,known_source_key_diagnostics=source_keys,elapsed=time.monotonic()-started,N99_index_sha256=sha(N99/'index.json'),corpus_sha256=sha(corpus),
        hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','run.py']},group_kernel_sha256=sha(ROOT/'experiments/factoradic_walk/kernel.py'),language_fits=0,key_reselection=False,solution_claim=False)
    save(OUT/'report.json',report);print('N100universal',universal,'coveredges',len(edges),'greedypairs',len(matching),'constructions',[(c['alphabet_size'],c['status']) for c in constructions],flush=True)
    print('selectedactual',[(r['source'],r['validity']['total'],r['validity']['dead_state_character_pairs']) for r in diagnostics if r['selected'] and r['source'].endswith('/actual')]);print('all616total',sum(r['validity']['total'] for r in diagnostics+source_keys),'seconds',report['elapsed'])
if __name__=='__main__':main()
