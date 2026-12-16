"""Adapt the local N99 independent auditor; exact transformations retained here."""
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/factoradic_language/check.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
s=OLD.read_text(encoding='utf-8')
def between(start,end,new):
    global s
    assert s.count(start)==s.count(end)==1;a=s.index(start);b=s.index(end,a);s=s[:a]+new+s[b:]
s=s.replace("('N99|'+s)","('N102|'+s)").replace("experiment='N99'","experiment='N102'")
between('def reproduce_plant(', '\ndef payload(', '''AVAILABLE=[{g for g in range(83) if any(x and RANK[mul(PERMS[g],PERMS[x])]<83 for x in pair)} for pair in COS]
def total_literal(key):
    assert len(key)==60
    for char in set(key):assert set().union(*(AVAILABLE[c] for c,v in enumerate(key) if v==char))==set(range(83))

def reproduce_plant(model,lengths,headers,mode,i):
    source=read(OUT/mode/f'plant{i}'/'source.json');key=source['mapping'];total_literal(key)
    assert set(key)==set(range(len(model.alphabet))) and digest(key)==source['key_sha256']
    assert source['key_seed']==seed(f'{mode}|key|plant{i}') and source['carrier_seed']==seed(f'{mode}|carrier|plant{i}')
    offset=[6000,9000][i];text=model.text[8*len(model.text)//10+offset:8*len(model.text)//10+offset+sum(lengths)];lookup={c:j for j,c in enumerate(model.alphabet)};plain=chunks([lookup[c] for c in text],lengths)
    assert source['plain']==plain and len(text)==1027 and source['prose_offset']==offset
    rng=random.Random(source['carrier_seed']);rows=[];operators=[];classes=[]
    for h,word in zip(headers,plain):
        row=[h];ops=[];cs=[]
        for char in word:
            choices=[x for c,pair in enumerate(COS) if key[c]==char for x in pair if x and RANK[mul(PERMS[row[-1]],PERMS[x])]<83];assert choices
            x=rng.choice(choices);row.append(RANK[mul(PERMS[row[-1]],PERMS[x])]);ops.append(x);cs.append(CLASS[x])
        rows.append(row);operators.append(ops);classes.append(cs)
    assert source['raw_rows']==rows and source['operators']==operators and source['classes']==classes==codec(rows)
    assert source['observed_states']==len({v for r in rows for v in r}) and source['observed_classes']==len({v for r in classes for v in r})
    assert source['potential_state_count']==83 and not source['coverage_conditioning'] and all(a!=b and 0<=b<83 for row in rows for a,b in zip(row,row[1:]))
    # The known source key was frozen before fitting; verify its complete law
    # and carrier from that given key, not reproduce the key-initializer search.
    previous=read(ROOT/'experiments/factoradic_language/results'/mode/f'plant{i}'/'source.json');assert source['key_sha256']!=previous['key_sha256']
    return source
''')
between("    extraction=read(HERE/'extraction.json');", '    # Recreate every preflight input', '''    derivation=read(HERE/'derivation.json');old=ROOT/'experiments/factoradic_language'
    for f,h in derivation['source_hashes'].items():assert sha(old/f)==h
    for f,h in derivation['outputs'].items():assert sha(HERE/f)==h
    assert sha(HERE/'bootstrap.py')==derivation['bootstrap_sha256']
    source=(old/'numerical.py').read_text();tree=ast.parse(source);names=['digest','layout','monogram','score'];nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    expected='import hashlib\\nimport json\\nimport numpy as np\\n\\n'+'\\n\\n'.join(ast.get_source_segment(source,n) for n in nodes)+'\\n';assert expected==(HERE/'common.py').read_text()
    ds=read(HERE/'check_derivation.json');assert sha(HERE/'derive_check.py')==ds['deriver_sha256'] and sha(old/'check.py')==ds['source_sha256'] and sha(HERE/'check.py')==ds['output_sha256']
''')
s=s.replace('rng=np.random.default_rng(2026110399)','rng=np.random.default_rng(20261103102)')
between("        first=int(rng.integers(60));", "    corpus=ROOT/'data/corpus.json';", '''        new=key.copy()
        if i%4==0:new[int(rng.integers(60))]=int(rng.integers(size))
        elif i%4==1:
            a,b=rng.integers(60,size=2);new[a]=key[b];new[b]=key[a]
        elif i%4==2:
            a,b=rng.integers(size,size=2);new[key==a]=b;new[key==b]=a
        else:
            a,b=rng.integers(60,size=2);v=int(rng.integers(size));new[a]=v;new[b]=v
        assert r['input_sha256']==digest(dict(segments=[row.tolist() for row in rows],key=key.tolist(),new=new.tolist(),quad=quad.tolist(),p=p.tolist())) and r['kind']==i%4
        before=array_score(rows,key,quad,p);after=array_score(rows,new,quad,p)
        assert math.isclose(r['before'],before,abs_tol=1e-7) and math.isclose(r['after'],after,abs_tol=1e-7) and math.isclose(r['delta'],after-before,abs_tol=1e-7) and math.isclose(r['cached'],after,abs_tol=1e-7)
        valid=all(set().union(*(AVAILABLE[c] for c,v in enumerate(new) if v==char))==set(range(83)) for char in set(new.tolist()));assert r['total']==valid
''')
between("    assert sha(ROOT/'experiments/homophonic_language/language.py')==prep['language_builder_sha256']", '    scalar_models={};', '''    assert sha(ROOT/'experiments/homophonic_language/language.py')==prep['normalizer_sha256'] and sha(ROOT/'experiments/factoradic_matching/matching.py')==prep['matching_sha256']
    assert sha(ROOT/'experiments/factoradic_language/results/preparation.json')==prep['N99_preparation_sha256']
    receipt=read(ROOT/'experiments/homophonic_language/resources/receipt.json')
    for language,h in prep['resource_sha256'].items():assert sha(ROOT/f'experiments/homophonic_language/resources/{language}.txt')==h==receipt['resources'][language]['sha256']
''')
old="            key=restart['mapping'];assert len(key)==60";assert s.count(old)==1;s=s.replace(old,"            key=restart['mapping'];total_literal(key);assert len(key)==60")
s=s.replace('(i,data[\'seed\']+i,250000)',"(i,data['seed']+i,500000)").replace("0<=restart['accepted']<=250000","0<=restart['accepted']<=500000 and 0<=restart['invalid_totality']<=500000-restart['accepted']")
s=s.replace('proposals=76*8*250000','proposals=76*8*500000').replace('fit_count=76,proposals=', 'fit_count=76,all_fitted_keys_total=True,proposals=')
s=s.replace('Same-agent independent literal-codec/carrier/scalar-LM/key/selection/artifact audit;', 'Same-agent independent literal-codec/complete-totality/given-source-key carrier/scalar-LM/key/selection/artifact audit; key initializer search not independently reproduced;')
assert '250000' not in s and 'extraction.json' not in s
with (HERE/'check.py').open('x',encoding='utf-8') as f:f.write(s)
with (HERE/'check_derivation.json').open('x',encoding='utf-8') as f:json.dump(dict(source_sha256=sha(OLD),deriver_sha256=sha(__file__),output_sha256=sha(HERE/'check.py'),scope='N99 literal/scalar auditor adapted by exact code retained in derive_check.py. Does not import fitter or matching search.'),f,indent=2)
print('N102 independent checker derived with receipt.')
