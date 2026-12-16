import maximal_oracle
from maximal_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value

def physical_model(z,truth):
    out=maximal_oracle.physical_model(z,truth)
    for a,b,t in z['horizon_rules']['stars']:assert out['inputs'][a][t]==out['inputs'][b][t]
    n,d,s,k=z['parameter']
    for panel,code in z['horizon_rules']['partners']:
        first=out['inputs'][panel][0];assert out['key'][(first+d)%n]!=code
    return out
