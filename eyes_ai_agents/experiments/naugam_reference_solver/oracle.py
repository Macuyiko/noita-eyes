import unique_oracle
from unique_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value

def physical_model(z,truth):
    out=unique_oracle.physical_model(z,truth);n,d,s,k=z['parameter'];r=z['reference']
    # Stationary card-position frame, independent of reference array producer.
    locs=[None]*len(r['states']);locs[0]={c:(q+s)%n for q,c in enumerate(out['key'])}
    for e,(parent,c,child)in enumerate(r['edges']):
        loc=locs[parent];h=loc[c];assert h<k
        selected=[j for j,v in enumerate(r['heads'][e])if truth[v]];assert selected==[h]
        j=(h+d)%n;other=next(card for card,q in loc.items()if q==j)
        new=loc.copy();new[c],new[other]=j,h;locs[child]={card:(q+s)%n for card,q in new.items()}
    for node,encoded in enumerate(r['states']):
        deck=[bits_value(bits,truth)for bits in encoded]
        assert len(set(deck))==n and all(locs[node][card]==q for q,card in enumerate(deck))
    out.update(reference_states_checked=len(locs),reference_edges_checked=len(r['edges']))
    return out
