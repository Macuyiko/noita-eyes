import collections,hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def step(a,h,d,s):
    b=list(a);j=(h+d)%len(b);b[h],b[j]=b[j],b[h]
    return tuple(b[-s:]+b[:-s]if s else b)
def initialize(n,d,s,k,first):
    key=tuple(range(n));states=tuple(step(key,h,d,s)for h in first)
    reference=key[-s:]+key[:-s]if s else key
    return (states,reference,(),((),()),()),[key[(h+d)%n]for h in first]
def branches(state,param,first,partners,stats):
    n,d,s,k=param;boards,ref,prefix,words,rword=state
    common=sorted(set(boards[0][:k])&set(boards[1][:k])-set(first))
    for c in common:
        stats['edges']+=1
        heads=[a.index(c)for a in boards];rh=ref.index(c);p=prefix+(c,)
        newwords=tuple(word+(h,)for word,h in zip(words,heads))
        good=[i for i in range(2)if first[i]not in p and partners[i]not in p]
        if good:
            stats['protected_edges']+=1;assert rh<k
            assert all(newwords[i]==rword+(rh,)for i in good)
        if len(set(p))<2:assert good and rh<k
        if rh>=k:
            witness=dict(parameter=param,key=list(range(n)),nonce_heads=list(first),nonce_labels=list(first),
                         partners=partners,body_ciphertext=list(p),body_words=[list(w)for w in newwords],
                         reference_word_before_failure=list(rword),reference_failed_body_index=len(p)-1,reference_failed_raw_index=len(p),reference_head=rh,
                         key_sha256=digest(list(range(n))))
            yield None,witness;return
        yield (tuple(step(a,h,d,s)for a,h in zip(boards,heads)),step(ref,rh,d,s),p,newwords,rword+(rh,)),None
def small():
    start=time.perf_counter();stats=dict(edges=0,protected_edges=0,configurations=0,depth_caps=0,state_caps=0,exhausted=0);stop=None
    for n,k in [(5,2),(7,3),(9,4)]:
      for d,s in itertools.product(range(n),repeat=2):
       if not k<=(d+s)%n<=n-k:continue
       for first in itertools.combinations(range(n),2):
        if stats['edges']>=300000 or time.perf_counter()-start>=30:stop='global cap';break
        stats['configurations']+=1;initial,partners=initialize(n,d,s,k,first)
        queue=collections.deque([initial]);visited={(initial[0],initial[1])};limited=False
        while queue:
          if stats['edges']>=300000 or time.perf_counter()-start>=30:stop='global cap';break
          state=queue.popleft()
          if len(state[2])==16:stats['depth_caps']+=1;limited=True;continue
          for child,witness in branches(state,[n,d,s,k],first,partners,stats):
            if witness:return dict(status='COUNTEREXAMPLE',witness=witness,statistics=stats,seconds=time.perf_counter()-start)
            marker=(child[0],child[1])
            if marker not in visited:
              if len(visited)>=5000:stats['state_caps']+=1;limited=True;continue
              visited.add(marker);queue.append(child)
        if not limited and not stop:stats['exhausted']+=1
        if stop:break
       if stop:break
      if stop:break
    return dict(status='NO_COUNTEREXAMPLE_WITHIN_SCOPE',stop=stop,statistics=stats,seconds=time.perf_counter()-start)
def large():
    start=time.perf_counter();param=[83,33,8,41];n,d,s,k=param
    stats=dict(edges=0,protected_edges=0,configurations=0,beam_discards=0,depth_caps=0);stop=None
    for first in itertools.combinations(range(n),2):
      if stats['edges']>=300000 or time.perf_counter()-start>=30:stop='global cap';break
      stats['configurations']+=1;initial,partners=initialize(*param,first);beam=[initial]
      for depth in range(40):
        candidates={}
        for state in beam:
          if stats['edges']>=300000 or time.perf_counter()-start>=30:stop='global cap';break
          for child,witness in branches(state,param,first,partners,stats):
            if witness:return dict(status='COUNTEREXAMPLE',witness=witness,statistics=stats,seconds=time.perf_counter()-start)
            marker=(child[0],child[1]);previous=candidates.get(marker)
            if previous is None or child[2]<previous[2]:candidates[marker]=child
        if stop:break
        def priority(state):
            boards,ref,prefix,words,rword=state
            common=(set(boards[0][:k])&set(boards[1][:k]))-set(first)
            bad=sum(ref.index(c)>=k for c in common)
            hit=sum(p in prefix for p in partners)
            return(-hit,-bad,prefix)
        ordered=sorted(candidates.values(),key=priority)
        stats['beam_discards']+=max(0,len(ordered)-64);beam=ordered[:64]
        if not beam:break
      else:stats['depth_caps']+=1
      if stop:break
    return dict(status='NO_COUNTEREXAMPLE_WITHIN_SCOPE',stop=stop,statistics=stats,seconds=time.perf_counter()-start)
def source_control():
    path=ROOT/'experiments/naugam_partner_unique/source.json';src=json.loads(path.read_bytes());n,d,s,k=src['parameter']
    a=tuple(src['key'][-s:]+src['key'][:-s]);heads=[]
    for c in [66,5,49,75,54]:
        h=a.index(c);assert h<k;heads.append(h);a=step(a,h,d,s)
    assert heads==[23,14,1,1,9];return dict(source_sha256=sha(path),reference_heads=heads)
def main():
    assert not(HERE/'result.json').exists();raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(map(len,raw['full'].values()))==1036
    a=small();b=large();paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',ROOT/'experiments/naugam_reference_lemma/audit.json',ROOT/'experiments/naugam_reference_solver/audit.json']
    result=dict(status='TERMINAL',small=a,large=b,source_control=source_control(),
                hashes={str(p.relative_to(ROOT)):sha(p)for p in paths},all_target_data_exposed=True,
                coordinates='zero-based/header-inclusive/half-open',solver_run=False,key_recovery_claimed=False)
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
