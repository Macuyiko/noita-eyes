import hashlib,json
from pathlib import Path
from encoding import Layout,constraints
from independent_schema import Schema,generate,extended,semantics,passes
from independent_native import constraints as independent,holds
P=Path(__file__).resolve().parent
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    assert not (P/'projection.json').exists();obs=[(0,0,1),(1,1,0)];total=0;receipts=[]
    for cap in range(3):
        S=Schema(2,2,cap);L=Layout(2,2,cap);old=list(generate(S,obs));new=list(constraints(L,obs));assert new==list(independent(S,obs)) and L.variables==S.base;h=hashlib.sha256();positive=0
        for bits in range(1<<S.base):
            v=extended(S,[False]+[bool(bits&(1<<j)) for j in range(S.base)]);answer=semantics(S,v,obs);assert passes(v,old)==answer==all(holds(v,f) for f in new);h.update(pack([bits,answer])+b'\n');positive+=answer;total+=1
        receipts.append({'cap':cap,'primary_assignments':1<<S.base,'positive':positive,'receipt_sha256':h.hexdigest(),'tagged_formula_sha256':hashlib.sha256(pack(new)).hexdigest()})
    out={'status':'PASS_N192_PRIMARY_PROJECTION','assignments':total,'receipts':receipts,'bindings':{n:sha(P/n) for n in ('encoding.py','independent_native.py','independent_schema.py','projection.py')}};(P/'projection.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
