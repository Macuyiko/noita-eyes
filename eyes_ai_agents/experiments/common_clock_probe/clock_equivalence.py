"""Post-protocol model-coordinate equivalence, no new key search."""
import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    src=json.loads((P/'inputs.json').read_text())['calibration']['original'];q=src['q'];S=src['S'];rng=random.Random(165900);cells=0;cases=[]
    for step in range(1,83):
        shift=rng.randrange(83);base=rng.randrange(83);Q=[(step*v+shift)%83 for v in q];T=sorted((step*p+shift-base)%83 for p in S);wheel=sorted(range(83),key=lambda c:Q[c]);inverse=pow(step,-1,83);assert [(inverse*(v-Q[0]))%83 for v in Q]==q and sorted((inverse*(v+base-Q[0]))%83 for v in T)==S
        for row,plain in zip(src['raw'],src['codes']):
            rotated=wheel[base:]+wheel[:base]
            for c,p in zip(row,plain):
                index=(step*p+shift-base)%83;assert rotated[index]==c;rotated=rotated[step:]+rotated[:step];cells+=1
        cases.append({'step':step,'common_base':base,'coordinate_shift':shift})
    out={'status':'PASS_ALL_NONZERO_STEP_COMMON_BASE_COORDINATE_EQUIVALENCE','cases':cases,'physical_cells':cells,'scope':'Conditional algebra only: q(c)=p+a*t+b with arbitrary q and arbitrary support has equivalent step1/base0 qprime=a^-1(q-q(0)), Sprime=a^-1(S+b-q(0)). Not true for constrained numeric/contiguous support. No actual fit/result changed. Step0 needs at least83support codes to cover all83observed raw symbols.','inputs_sha256':sha(P/'inputs.json'),'code_sha256':sha(Path(__file__))};(P/'clock_equivalence.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'physical_cells':cells,'nonzero_steps':len(cases)}))
if __name__=='__main__':main()
