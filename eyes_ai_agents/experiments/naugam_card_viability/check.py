"""Explicit physical-head permutation audit, independent of scalar shortcut."""
import hashlib,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def masks(row,param,known):
    n,d,s,k=param;physical={}
    for h in range(n):
        deck=list(range(n));j=(h+d)%n;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]if s else deck
        physical[h]=[deck.index(q)for q in range(n)]
    headsets=[(known[t],)if t in known else tuple(range(n if t==0 else k))for t in range(len(row))]
    tables={}
    for H in set(headsets):
      for emit in [False,True]:
        table=[]
        for q in range(n):
            values={physical[h][q]for h in H if(q==h)==emit}
            table.append(sum(1<<v for v in values))
        tables[H,emit]=table
    return headsets,tables
def bitstates(row,card,param,prepared):
    heads,tables=prepared;domain=(1<<param[0])-1;trace=[domain]
    for t,c in enumerate(row):
        nxt=0;bits=domain;table=tables[heads[t],c==card]
        while bits:
            bit=bits&-bits;q=bit.bit_length()-1;nxt|=table[q];bits^=bit
        domain=nxt;trace.append(domain)
    return trace
def scan(rows,param,known,stored,source=None):
    n,d,s,k=param;hashed=hashlib.sha256();failures=[];first=None;count=0;alltraces={}
    for i,row in enumerate(rows):
      prepared=masks(row,param,known[i]);true_positions=None
      if source is not None:
        board=source['key'][:];true_positions=[[board.index(c)for c in range(n)]]
        for t,h in enumerate(source['words'][i]):
            assert board[h]==row[t];j=(h+d)%n;board[h],board[j]=board[j],board[h];board=board[-s:]+board[:-s]if s else board
            true_positions.append([board.index(c)for c in range(n)])
      for card in range(n):
        trace=bitstates(row,card,param,prepared);alltraces[i,card]=trace;count+=len(trace)
        for t,mask in enumerate(trace):
            hashed.update(mask.to_bytes((n+7)//8,'little'))
            if true_positions is not None:assert mask>>true_positions[t][card]&1
        failure=next((t-1 for t,mask in enumerate(trace)if mask==0),None)
        if failure is not None:
            failures.append([i,card,failure]);token=(failure,i,card)
            if first is None or token<tuple(first['order']):
                first=dict(order=list(token),panel=i,card=card,first_empty_raw=failure,
                           position_sets=[[q for q in range(n)if mask>>q&1]for mask in trace[:failure+2]])
    assert failures==stored['failed_panel_card_pairs']and first==stored['certificate']
    assert count==stored['domain_count']and hashed.hexdigest()==stored['forward_domains_sha256']
    assert stored['status']==('PROJECTED_IMPOSSIBLE'if failures else'PROJECTED_VIABLE')
    return alltraces
def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='COMPLETE'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());rows=[raw['full'][n]for n in raw['names']];assert sum(map(len,rows))==1036
    prior=json.loads((ROOT/'experiments/naugam_known_transport/result.json').read_bytes());n904=json.loads((ROOT/'experiments/naugam_content_prefix/result.json').read_bytes())
    expected=[(v['profile'],v['alias'])for v in prior['records']if v['status']=='UNRESOLVED']
    assert[(v['profile'],v['alias'])for v in r['records']]==expected
    checks=[]
    for rec in r['records']:
        p=n904['canonical_profiles'][rec['profile']]
        known=[{t:h for t,h in enumerate(p['A3_heads'if i<3 else'B6_heads'],1)}for i in range(9)]
        assert [list(map(list,sorted(v.items())))for v in known]==rec['known_heads']
        param=rec['word_free']['parameter'];assert param==rec['word_conditioned']['parameter']
        Tfree=scan(rows,param,[{}for _ in rows],rec['word_free']);T=scan(rows,param,known,rec['word_conditioned'])
        assert all(a&b==a for token,trace in T.items()for a,b in zip(trace,Tfree[token]))
        c=rec['word_free']['certificate'];assert c is not None
        checks.append(dict(profile=rec['profile'],K=rec['alias']['K'],word_free_impossible=True,certificate_panel=raw['names'][c['panel']],certificate_card=c['card'],certificate_raw=c['first_empty_raw']))
    src=json.loads((ROOT/'experiments/naugam_content_full/source.json').read_bytes());known=[{t:word[t]for t in range(1,13 if i<3 else 5)}for i,word in enumerate(src['words'])]
    controls=r['controls'];assert controls['small_specs']==64800
    scan(src['rows'],src['parameter'],[{}for _ in rows],controls['source_no_words'],src)
    scan(src['rows'],src['parameter'],known,controls['source_with_words'],src)
    scan(rows,src['parameter'],known,controls['N905_negative'])
    assert [0,62,13]in controls['N905_negative']['failed_panel_card_pairs']
    a=dict(status='PASS',all_candidate_forward_sets_recomputed=True,source_true_paths_retained=True,N905_negative_confirmed=True,profiles=checks,
           result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'),seconds=time.perf_counter()-start)
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a,indent=2))
if __name__=='__main__':main()
