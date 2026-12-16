import nested_oracle
from nested_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value

def physical_model(z,truth):
    out=nested_oracle.physical_model(z,truth)
    for core in z['cores']:
        current=set(range(len(core['panels'])))
        for t,step in enumerate(core['steps']):
            main=next(h for h,v in enumerate(step['main'])if truth[v])
            expected={i for i in current if out['inputs'][core['panels'][i]][t+1]==main}
            alive={i for i,v in enumerate(step['alive'])if truth[v]}
            assert alive==expected
            current=alive
    return out
