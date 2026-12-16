import hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
AXES=list(itertools.permutations(range(3)))
PROFILES=[(start,mode,axes,p) for start in (0,1) for mode in ('unmix','mix')
          for axes in AXES for p in range(1,138)]

def transform(seq,p,axes,mode):
    out=[]
    for begin in range(0,len(seq),p):
        block=seq[begin:begin+p];n=len(block)
        digits=[(v//25,v//5%5,v%5) for v in block]
        if mode=='mix':
            stream=[d[a] for a in axes for d in digits]
            out.extend(25*stream[i]+5*stream[i+1]+stream[i+2] for i in range(0,3*n,3))
        else:
            stream=[d[a] for d in digits for a in axes]
            out.extend(25*stream[i]+5*stream[n+i]+stream[2*n+i] for i in range(n))
    return out

def scan(rows):
    names=list(rows);scores=[];best=None;fullbest=None
    for index,(start,mode,axes,p) in enumerate(PROFILES):
        seqs=[transform(rows[n][start:],p,axes,mode) for n in names]
        train=set(v for a in seqs[:6] for v in a)
        full=set(v for a in seqs for v in a)
        outside=sum(v not in train for a in seqs[6:] for v in a)
        rec=[len(train),len(full),outside]
        scores.append(rec)
        if best is None or rec[0]<scores[best][0]:best=index
        if fullbest is None or rec[1]<scores[fullbest][1]:fullbest=index
    return dict(scores=scores,training_selected=best,full_minimum=fullbest,
        training_profile=PROFILES[best],training_result=scores[best],
        full_profile=PROFILES[fullbest],full_result=scores[fullbest])

def main():
    before=time.perf_counter()
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    controls=json.loads((ROOT/'experiments/anchor_conditioned_isomorphs/controls.json').read_bytes())
    rng=random.Random(764000);alphabet=rng.sample(range(125),37)
    plain={n:[rng.choice(alphabet) for _ in row] for n,row in rows.items()}
    plant={n:transform(row,13,(0,1,2),'mix') for n,row in plain.items()}
    for n in rows:assert transform(plant[n],13,(0,1,2),'unmix')==plain[n]
    datasets={'plant':plant,'actual':rows}
    for i in range(4):
        assert controls[i]['seed']==759000+i and controls[i]['status']=='ADMITTED'
        datasets[f'control{i}']=controls[i]['full']
    inputs=dict(datasets=datasets,plant_plaintext=plain,plant_alphabet=alphabet,
        plant_seed=764000,plant_period=13,profiles=PROFILES)
    (HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    records={}
    for name,data in datasets.items():
        records[name]=scan(data)
        print(name,{k:v for k,v in records[name].items() if k!='scores'},flush=True)
        assert time.perf_counter()-before<120,'producer budget exceeded'
    assert records['plant']['full_result'][1]<=37
    assert records['plant']['training_result'][2]==0
    out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
        ['data/corpus.json','experiments/anchor_conditioned_isomorphs/controls.json',
         'experiments/coordinate_fractionation/PLAN.md',
         'experiments/coordinate_fractionation/run.py','experiments/coordinate_fractionation/inputs.json']},
        elapsed=time.perf_counter()-before,records=records)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
