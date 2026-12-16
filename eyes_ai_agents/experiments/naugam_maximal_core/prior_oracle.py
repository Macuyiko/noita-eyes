import base_oracle
from base_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value

def physical_model(z,truth):
    out=base_oracle.physical_model(z,truth);p,d,s,k=z['parameter']
    for group in z['opening_groups']:assert len({out['inputs'][i][1]for i in group['panels']})==1
    for channel in z['majority_channels']:
        selected=[h for h,v in enumerate(channel['main'])if truth[v]];assert len(selected)==1;main=selected[0]
        count=0
        for i,e in zip(channel['panels'],channel['exceptions']):
            h=out['inputs'][i][2];exception=bool(truth[e]);assert exception==(h!=main)
            if exception:assert(main-h)%p in {d%p,2*d%p};count+=1
        assert count<=1
    return out
