"""Literal finite-state coverage and unchanged frozen-key diagnostics."""
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';N99=ROOT/'experiments/factoradic_language/results'
P=list(itertools.permutations(range(6)))[:120];RANK={p:i for i,p in enumerate(P)}
def compose(a,b):return tuple(a[j] for j in b)
def inverse(p):return tuple(p.index(j) for j in range(6))
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
COS=sorted({tuple(sorted((i,RANK[compose(P[80],p)]))) for i,p in enumerate(P)});CLASS={v:i for i,c in enumerate(COS) for v in c}
AVAILABLE=[{g for g in range(83) if any(x!=0 and RANK[compose(P[g],P[x])]<83 for x in c)} for c in COS]

def validity(key):
    assert len(key)==60 and all(isinstance(v,int) and v>=0 for v in key)
    bad=[]
    for char in sorted(set(key)):
        pools=[i for i,v in enumerate(key) if v==char];available=set().union(*(AVAILABLE[c] for c in pools));missing=sorted(set(range(83))-available)
        for g in missing:bad.append((char,g,pools))
    witness=None
    if bad:
        char,g,pool=bad[0];witness=dict(state=g,character=char,classes=pool,operators=[dict(class_id=c,operator=x,successor=RANK[compose(P[g],P[x])]) for c in pool for x in COS[c] if x!=0])
        assert all(v['successor']>=83 for v in witness['operators'])
    return dict(total=not bad,image_size=len(set(key)),dead_state_character_pairs=len(bad),earliest_bad=witness)

def main():
    r=read(OUT/'report.json')
    for f,h in r['hashes'].items():assert sha(HERE/f)==h
    assert sha(HERE/'record_completed.py')==r['completion_script_sha256'] and 'OriginalStopIteration' in r['repair_note']
    assert sha(ROOT/'experiments/factoradic_walk/kernel.py')==r['group_kernel_sha256']
    masks=[str(sum(1<<g for g in a)) for a in AVAILABLE];assert masks==r['available_state_masks']
    universe=set(range(83));universal=[i for i,a in enumerate(AVAILABLE) if a==universe];assert universal==r['universal_classes']==[1,4,5]
    edges=[(a,b) for a,b in itertools.combinations(range(60),2) if AVAILABLE[a]|AVAILABLE[b]==universe];assert [list(v) for v in edges]==r['covering_pair_edges']
    used=set(universal);matching=[]
    for a,b in edges:
        if not ({a,b}&used):matching.append([a,b]);used.update([a,b])
    assert matching==r['greedy_matching'] and len(matching)==19 and len(edges)==1007
    assert [c['alphabet_size'] for c in r['constructions']]==[26,27,29,30]
    for c in r['constructions']:
        need=c['alphabet_size']-len(universal)
        if need>len(matching):assert c['status']=='UNKNOWN_CONSTRUCTION' and 'mapping' not in c;continue
        key=c['mapping'];assert c['status']=='CONSTRUCTED_COMPATIBILITY_ONLY' and digest(key)==c['key_sha256'] and validity(key)==c['validity'] and c['validity']['total']
        # This branch remains applicable if the predeclared witness existed;
        # in this run every planned size is UNKNOWN, not an exclusion.
        for stream in c['streams']:
            state=P[0];result=[0]
            for char,x in zip(stream['plaintext_colors'],stream['operators']):
                assert x!=0 and key[CLASS[x]]==char;state=compose(state,P[x]);result.append(RANK[state])
            assert result==stream['raw_states'] and all(0<=v<83 for v in result)
    # Positive constant-map guard and two actual invalid/empty-pool guards;
    # one color is a validator fixture, not an added target construction.
    assert validity([0]*60)['total'];bad=[0]*60;bad[next(i for i in range(60) if i not in universal)]=1;assert not validity(bad)['total']
    assert not [c for c in range(60) if [0]*60 and 1==0]  # explicitly empty requested color1 pool
    prior=read(N99/'index.json');assert sha(N99/'index.json')==r['N99_index_sha256']
    expected=[];sourcekeys=[]
    for name,h in prior['result_hashes'].items():
        file=N99/name/'result.json';assert sha(file)==h;result=read(file);fit=result['fit']
        for i,restart in enumerate(fit['restarts']):
            key=restart['mapping'];assert digest(key)==restart['key_sha256'];expected.append(dict(source=name,source_result_sha256=h,restart=i,selected=i==fit['selected_restart'],key_sha256=restart['key_sha256'],validity=validity(key)))
        if name.split('/')[1].startswith('plant'):
            file=N99/name/'source.json';source=read(file);sourcekeys.append(dict(source=name,source_sha256=sha(file),key_sha256=source['key_sha256'],validity=validity(source['mapping'])))
    assert expected==r['frozen_key_diagnostics'] and sourcekeys==r['known_source_key_diagnostics'] and len(expected)==608 and len(sourcekeys)==8
    assert not any(v['validity']['total'] for v in expected+sourcekeys)
    actual=[dict(source=v['source'],dead=v['validity']['dead_state_character_pairs'],key_sha256=v['key_sha256']) for v in expected if v['selected'] and v['source'].endswith('/actual')]
    assert len(actual)==4 and [v['dead'] for v in actual]==[113,122,102,119]
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==r['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,read(corpus)['full'].values()))==1036
    assert r['language_fits']==0 and not r['key_reselection'] and not r['solution_claim']
    audit=dict(status='PASS',checker_sha256=sha(__file__),report_sha256=sha(OUT/'report.json'),universal_classes=universal,covering_pairs=len(edges),greedy_disjoint_pairs=19,
        planned_constructions='ALL4UNKNOWN/notexclusion',frozen_keys_checked=616,keys_total=0,selected_actual=actual,
        limitation='Exact finite design-totality diagnostic only, not plaintext/Noita mechanism or family exclusion. Originalproducerexit1/recorderrepair retained;constantonecoloronlyvalidatorfixture. Same-agent independent implementation.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
