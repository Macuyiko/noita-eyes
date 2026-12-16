"""Check the split-case geometry and relaxed-search receipts independently."""
from check import *
from itertools import permutations


def main():
    sw=module('switch');r=json.loads((D/'switch.json').read_bytes());late=json.loads((D/'late_check.json').read_bytes());jobs=list(parent.datasets());aux=module('run');repairs=list(aux.make());count=0
    for p in r['cases']:
        b,flags,wz=p['b'],p['flags'],p['wzero'];T=list(range(83));
        for i in range(b):T=[T[j] for j in (parent.G if flags>>i&1 else parent.A)]
        uw=(parent.A,parent.G)[wz];ue=(parent.G,parent.A)[wz];ti=parent.inv(T);ei=parent.inv(ue)
        for u in (parent.A,parent.G):
            # Direct array simulation from numeric seam, then pair the final
            # contents at every common head. Compare to algebraic composition.
            w=list(u);e=list(range(83));
            for i in range(b):
                f=(parent.A,parent.G)[flags>>i&1];w=[w[j] for j in f];e=[e[j] for j in f]
            w=[w[j] for j in uw];e=[e[j] for j in ue];m=dict(zip(e,w));assert all(m[j]==u[T[uw[ei[ti[j]]]]] for j in range(83));count+=83
    for name,op,rs,ls,ins,rt,truth in repairs:
        v=late['cases'][name];recbytes=gzip.decompress((D/f'late_check_{name}.gz').read_bytes());lines=[list(map(int,l.split())) for l in recbytes.splitlines()];assert parent.H(recbytes)==v['sha'] and v['status']==[sum(row[1]==k for row in lines) for k in range(4)]
        for key in v['witnesses']:
            out=key['W_completion'];assert out[7:]==rt[0][7:];x,y=check_witness(key,op,rs,ls,ins,rt,out);assert x==y
        if not truth:assert v['status']==[82084,0,0,0]
    # Exhaustive tiny oracle for the two permutation claims used in the
    # analytical split, independent of any constraint search.
    tiny=0;ws=(3,1,0,2);es=(2,0,3,1);old=dict(zip(es,ws))
    for u in permutations(range(4)):
        for v in permutations(range(4)):
            w=[ws[i] for i in u];e=[es[i] for i in v];new=dict(zip(e,w));assert sum(old[x]==new[x] for x in old)==sum(a==b for a,b in zip(u,v))
            for x in range(4):
                for y in range(4):
                    assert (old[es[y]]==ws[x])==(x==y) and (new[es[y]]==ws[x])==(u.index(x)==v.index(y));tiny+=1
    files=['audit.json','late_check.json','audit_extended.py','RESULTS.md','SWITCH_RESULTS.md'];(D/'extended.json').write_text(json.dumps(dict(composition_positions=count,toy_pair_checks=tiny,hashes={f:parent.H((D/f).read_bytes()) for f in files}),indent=1));print(count,'switch positions;',tiny,'tiny oracle checks')

if __name__=='__main__':main()
