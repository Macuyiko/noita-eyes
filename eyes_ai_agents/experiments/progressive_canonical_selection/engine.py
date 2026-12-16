import importlib.util,random
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('native_Fourier',P.parent/'progressive_fourier_oracle/engine.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def canonical(key,rows,n):
    observed={p for row in h.h.code(rows,key['q'],key['beta'],n) for p in row};S=[p for p in key['S'] if p in observed];return dict(key,S=S,K=len(S))

def preflight():
    native=h.preflight();rng=random.Random(163900);cases=[]
    for j in range(16):
        rows=[[rng.randrange(5) for _ in range(7)] for _ in range(2)];q=[0]+rng.sample(list(range(1,5)),4);B=[0,rng.randrange(5)];records=[]
        for mask in range(1,32):
            S=[v for v in range(5) if mask>>v&1];key={'errors':h.h.errors(rows,q,B,S,5),'K':len(S),'q':q,'beta':B,'S':S};c=canonical(key,rows,5);assert c['errors']==h.h.errors(rows,q,B,c['S'],5);records.append(c)
        cases.append({'rows':rows,'q':q,'beta':B,'canonical':records})
    return {'native':native,'canonical_cases':cases}

def fit(inp,progress):
    r=h.fit(inp,progress)
    if r['status']!='COMPLETE_ORACLE_PHASE_FOURIER_ABLATION':return r
    selected={}
    for arm,a in r['arms'].items():
        candidates=[canonical(p['winner'],inp['prefixes'],inp['n']) for p in a['profiles']];index=min(range(len(candidates)),key=lambda i:(candidates[i]['errors'],candidates[i]['K'],candidates[i]['q'],candidates[i]['beta'],candidates[i]['S']));selected[arm]={'profile_index':index,'selected':candidates[index],'candidate_count':len(candidates)}
    r['canonical_selection']=selected;return r
