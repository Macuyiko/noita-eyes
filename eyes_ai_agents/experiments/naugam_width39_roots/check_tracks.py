"""Validate the physical meaning of the tracked-card clauses by enumerating literal head moves."""
import hashlib,json
from functools import lru_cache
from pathlib import Path
from check import HERE,BASE,PARENT,ROOT,gate,load,sha
FOLDER=HERE/'tracks'
@lru_cache(maxsize=None)
def moves(v,symbol_is_card,heads):
    dest={}
    for h in heads:
        if (v==h)!=symbol_is_card:continue
        j=(h+33)%83
        p=((j if v==h else h if v==j else v)+8)%83
        dest[p]=dest.get(p,0)|(1<<h)
    return dest
def validate(meta,p,rowset):
    third={t for h in range(39) if (t:=gate(None,p,h)) is not None}
    assert len(third)==1
    t2=third.pop()
    root_vars=int((HERE/f'q{p}.header').read_text().split()[2])
    unit_ok=set();lookup={};heads_lookup={};singletons=set();var=root_vars
    for path,row in zip(meta['paths'],rowset):
        unit_ok.add(meta['heads'][path[2]][t2])
        dom=[tuple(range(39)),(22,),(t2,)]+[tuple(range(39))]*(len(row)-3)
        for c,start in [(5,p),(66,14)]:
            f=[{start}]
            for t,out in enumerate(row):
                f.append({v for prev in f[-1] for v in moves(prev,out==c,dom[t])})
            for t in reversed(range(len(row))):
                f[t]={v for v in f[t] if any(u in f[t+1] for u in moves(v,row[t]==c,dom[t]))}
            assert start in f[0]
            levels=[]
            for level in f:
                d={}
                for pos in sorted(level):
                    var+=1;d[pos]=var
                levels.append(d)
            unit_ok.add(levels[0][start])
            for t,(e,out) in enumerate(zip(path,row)):
                hs=meta['heads'][e]
                for h in dom[t]:heads_lookup[hs[h]]=(e,h)
                if out==c:
                    unit_ok.update(-hs[h] for h in dom[t] if h not in f[t])
                for pos,x in levels[t].items():
                    succ={levels[t+1][u]:mask for u,mask in moves(pos,out==c,dom[t]).items() if u in levels[t+1]}
                    mask=0
                    for v in succ.values():mask|=v
                    lookup[x]=(e,mask,succ)
    prefix=(HERE/f'q{p}.units').read_bytes();full=(FOLDER/f'q{p}.units').read_bytes()
    assert full.startswith(prefix)
    linecount=0
    for line in full[len(prefix):].splitlines():
        cl=list(map(int,line.split()));assert cl.pop()==0
        if len(cl)==1 and cl[0] in unit_ok:
            linecount+=1;continue
        # A valid physical solution setting this current position true must satisfy
        # the rest of its clause for EVERY physically feasible head at this step.
        x=-cl[0];e,allmask,succ=lookup[x]
        mask=0
        for lit in cl[1:]:
            if abs(lit) in heads_lookup:
                e2,h=heads_lookup[abs(lit)];assert e==e2
                mask|=(1<<h) if lit>0 else allmask&~(1<<h)
            else:
                assert lit>0 and lit in succ
                mask|=succ[lit]
        assert mask&allmask==allmask
        linecount+=1
    head=(FOLDER/f'q{p}.header').read_bytes()
    assert int(head.split()[2])==var and int(head.split()[3])==int((HERE/f'q{p}.header').read_text().split()[3])+linecount
    return linecount
def main():
    meta=load(BASE/'actual_schema.json')
    rows=meta['rows'];body=(PARENT/'base/payload').read_bytes()
    prior=load(HERE/'audit.json')['open_root_to_third']
    records=load(FOLDER/'result.json');assert set(map(int,prior))=={r['root5'] for r in records}
    remain={};cert={};counts={}
    for r in records:
        p=r['root5']
        counts[p]=validate(meta,p,rows)
        dig=hashlib.sha256((FOLDER/f'q{p}.header').read_bytes());dig.update(body);dig.update((FOLDER/f'q{p}.units').read_bytes())
        assert dig.hexdigest()==r['cnf_sha256']
        if r['verified']:
            assert r['rc']==20 and sha(FOLDER/f'q{p}.lrat')==r['proof_sha256'] and (FOLDER/f'q{p}.log').read_text().count('s VERIFIED')==2
            cert[p]=r['proof_sha256']
        else:
            assert r['rc']==124
            remain[p]=prior[str(p)]
    result=dict(remaining=remain,track_proofs=cert,semantically_checked_clauses=counts,hashes={str(f.relative_to(ROOT)):sha(f) for f in [HERE/'audit.json',HERE/'tracks.py',Path(__file__),FOLDER/'result.json',PARENT/'final.json']})
    (HERE/'final.json').write_text(json.dumps(result,indent=2));print('Final',remain)
if __name__=='__main__':main()
