import base_oracle
from base_oracle import encrypt,literal_decode,independent,parse_model,scan_cnf,bits_value


def physical_model(schema,truth):
    physical=base_oracle.physical_model(schema,truth);p=schema['parameter'][0]
    for card,row in enumerate(schema['root_matrix']):
        assert sum(bool(truth[v])for v in row)==1
        for q,v in enumerate(row):assert bool(truth[v])==(physical['key'][q]==card)
    for q in range(p):assert sum(bool(truth[row[q]])for row in schema['root_matrix'])==1
    for e,(parent,card,child)in enumerate(schema['edges']):
        if parent:continue
        for h,v in enumerate(schema['heads'][e]):assert bool(truth[v])==bool(truth[schema['root_matrix'][card][h]])
    return physical
