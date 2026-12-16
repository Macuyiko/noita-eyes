import bare_oracle
from bare_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value

def physical_model(z,truth):
    out=bare_oracle.physical_model(z,truth);n,d,s,k=z['parameter'];partners={}
    if z['causal']['false']is not None:assert not truth[z['causal']['false']]
    for channel in z['causal']['channels']:
        panel=channel['panel'];card=out['key'][(out['inputs'][panel][0]+d)%n];partners[panel]=card
        assert bits_value(channel['bits'],truth)==card
        for code,v in channel['tests']:assert bool(truth[v])==(code==card)
        for t,v in enumerate(channel['hits'],1):assert bool(truth[v])==(card in z['rows'][panel][1:t+1])
    for i,j,end in z['causal']['pairs']:
        for t in range(1,end):
            prefix=z['rows'][i][1:t+1];equal=out['inputs'][i][1:t+1]==out['inputs'][j][1:t+1]
            assert equal==(partners[i]not in prefix and partners[j]not in prefix)
    return out
