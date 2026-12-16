import base_oracle
from base_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value


def physical_model(schema,truth):
    out=base_oracle.physical_model(schema,truth);p,d,s,k=schema['parameter']
    assert schema['gauge']is None and schema['read_domain']=='fixed_front_window'
    for card,row in enumerate(schema['root_matrix']):
        assert sum(bool(truth[v])for v in row)==1
        for q,v in enumerate(row):assert bool(truth[v])==(out['key'][q]==card)
    for q in range(p):assert sum(bool(truth[row[q]])for row in schema['root_matrix'])==1
    return out
