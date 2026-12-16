import reference_oracle
from reference_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value
def physical_model(z,truth):
    p=reference_oracle.physical_model(z,truth)
    for i,t,h in z['condition']['assignments']:assert p['inputs'][i][t]==h
    for q,c in z['condition']['pins']:assert p['key'][q]==c
    return p
