import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
M=2147483647
def nextstate(s):
    hi,lo=divmod(s,127773);n=16807*lo-2836*hi
    return n+M if n<=0 else n
def digit(s):return int(83*(s*4.656612875e-10))
def emit(s,previous,ordinal):
    count=0
    while count<ordinal:
        s=nextstate(s);v=digit(s)
        if v!=previous:count+=1
    return s,v
full=json.loads((R/'data/corpus.json').read_text())['full']
assert sum(map(len,full.values()))==1036
(P/'jobs').mkdir(exist_ok=True)
def job(name,values,m=M,a=16807,k=83,c=30):
    x=dict(modulus=m,multiplier=a,alphabet=k,cap=c,values=values,seconds=60,nodes=100000000,transitions=3000000000)
    (P/'jobs'/f'{name}.input.json').write_text(json.dumps(x)+'\n');return x
plants=[]
for i in range(2):
    rng=random.Random(221001+i);first=rng.randrange(1,M);s=first;values=[digit(s)];steps=[]
    for j in range(98):
        step=rng.randrange(1,31);s,v=emit(s,values[-1],step);values.append(v);steps.append(step)
    job('plant'+str(i),values[:66]);plants.append(dict(first_state=first,ordinals=steps,values=values))
job('actual',full['E1'][:66])
permutation=list(range(83));random.Random(221101).shuffle(permutation)
control={n:[permutation[x]for x in v]for n,v in full.items()}
job('control',control['E1'][:66])
rng=random.Random(221201);cases=[]
for i in range(16):
    if i<8:
        s=rng.randrange(1,127);v=[5*s//127]
        for j in range(7):
            count=0;ordinal=rng.randrange(1,4)
            while count<ordinal:
                s=s*3%127;d=5*s//127
                if d!=v[-1]:count+=1
            v.append(d)
    else:
        v=[rng.randrange(5)]
        for j in range(7):v.append((v[-1]+rng.randrange(1,5))%5)
    cases.append(v)
states=[1,M-1]+[rng.randrange(1,M)for _ in range(998)]
(P/'preflight.input.json').write_text(json.dumps(dict(cases=cases,states=states))+'\n')
record=dict(corpus_sha256=sha(R/'data/corpus.json'),plants=plants,control_permutation=permutation,
    coordinates='zero-based header-inclusive; fit E1[0:66), reserve E1[66:99)',
    source_hashes={str(x.relative_to(R)):sha(x)for x in [R/'experiments/petri_draw_sources/cache_escalated/source1.body',R/'experiments/petri_draw_sources/cache_escalated/source2.body']},
    pwsh_path='C:/Program Files/PowerShell/7/pwsh.exe',pwsh_sha256=sha(Path('C:/Program Files/PowerShell/7/pwsh.exe')),
    code_hashes={x.name:sha(x)for x in P.iterdir()if x.suffix in ['.py','.cs','.ps1','.md']},
    input_hashes={x.name:sha(x)for x in (P/'jobs').glob('*.input.json')})
(P/'inputs.json').write_text(json.dumps(record,indent=2)+'\n')
print('Prepared fixed source/control jobs and two private plants; no state search yet.')
