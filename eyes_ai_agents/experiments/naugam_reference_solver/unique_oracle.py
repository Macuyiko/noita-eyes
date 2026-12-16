import causal_oracle
from causal_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value

def physical_model(z,truth):
    out=causal_oracle.physical_model(z,truth)
    for code,i,j,a,b in z['partner_uniqueness']:
        assert z['rows'][i][0]!=z['rows'][j][0]and not(truth[a]and truth[b])
    return out
