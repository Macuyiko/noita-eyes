from prior_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value
import prior_oracle

def physical_model(schema,truth):
    out=prior_oracle.physical_model(schema,truth);p,d,s,k=schema['parameter'];key=out['key']
    for item in schema['carriers']:
        prior=set(item['prior'])
        for q,selector in enumerate(item['seen']):assert bool(truth[selector])==(key[q]in prior)
        for q,bits in enumerate(item['values']):
            x=q
            for _ in range(p):
                if key[x]not in prior:break
                x=(x+d)%p
            else:raise AssertionError('unanchored')
            assert bits_value(bits,truth)==key[x]
    for query in schema['carrier_queries']:
        h=out['inputs'][query['panel']][query['raw']]
        bits=schema['carriers'][query['carrier']]['values'][(h-query['raw']*s)%p]
        assert bits_value(bits,truth)==query['target']
    return out
