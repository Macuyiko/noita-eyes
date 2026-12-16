import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def step(a,h,d,s):
    b=a[:];j=(h+d)%len(b);b[h],b[j]=b[j],b[h]
    return b[-s:]+b[:-s] if s else b
def posstep(pos,h,d,s):
    n=len(pos);j=(h+d)%n
    return [((j if q==h else h if q==j else q)+s)%n for q in pos]
def positions(a):return [a.index(c) for c in range(len(a))]
def finite(n,k,started):
    counts=dict(configurations=0,paths=0,protected=0,pigeonhole=0,unprotected=0)
    negative=None;trace=hashlib.sha256()
    for d,s in itertools.product(range(n),repeat=2):
      for m in (2,3):
       for first in itertools.combinations(range(n),m):
        for key in (list(range(n)),list(reversed(range(n)))):
         counts['configurations']+=1
         labels=[key[h] for h in first];partners=[key[(h+d)%n] for h in first]
         assert len(set(partners))==m
         states=[step(key,h,d,s) for h in first]
         poses=[posstep(positions(key),h,d,s) for h in first]
         ref=key[-s:]+key[:-s] if s else key[:]
         def dfs(states,poses,ref,prefix,words,rword):
          nonlocal negative
          for a,p in zip(states,poses):assert positions(a)==p
          common=set.intersection(*(set(a[:k]) for a in states))
          for c in sorted(common):
           heads=[a.index(c) for a in states];newprefix=prefix+[c]
           nw=[w+[h] for w,h in zip(words,heads)]
           good=[i for i in range(m) if labels[i] not in newprefix and partners[i] not in newprefix]
           rh=ref.index(c) if ref is not None else n
           legal=rh<k
           rw=rword+[rh] if legal else None
           counts['paths']+=1
           if good:
            counts['protected']+=1;assert legal
            for i in good:assert nw[i]==rw
           else:counts['unprotected']+=1
           eligible=not(set(labels)&set(newprefix)) and len(set(newprefix))<m
           if eligible:
            counts['pigeonhole']+=1;assert good and legal
           if not(set(labels)&set(newprefix)) and not good and not legal and negative is None:
            negative=dict(n=n,k=k,d=d,s=s,key=key,first=list(first),labels=labels,partners=partners,prefix=newprefix,words=nw,reference_failed_at=len(newprefix)-1,reference_head=rh)
           trace.update(json.dumps([n,d,s,first,key,newprefix,heads,good,rh],separators=(',',':')).encode())
           if len(newprefix)<4:
            dfs([step(a,h,d,s) for a,h in zip(states,heads)],
                [posstep(p,h,d,s) for p,h in zip(poses,heads)],
                step(ref,rh,d,s) if legal else None,newprefix,nw,rw if legal else [])
         dfs(states,poses,ref,[],[[]for _ in first],[])
         assert time.perf_counter()-started<90,'frozen finite budget exceeded'
    return dict(n=n,k=k,**counts,trace_sha256=trace.hexdigest(),unconditional_counterexample=negative)
def application(raw,source):
    names=raw['names'];rows=raw['full'];assert sum(map(len,rows.values()))==1036
    cases=[]
    for title,members in [('all9',names),('A3',names[:3]),('B6',names[3:]),('B4',[names[i]for i in (4,6,7,8)]),('last3',names[6:])]:
      hs={rows[name][0]for name in members};prefix=[]
      for cs in zip(*(rows[name][1:]for name in members)):
        if len(set(cs))!=1 or cs[0]in hs:break
        prefix.append(cs[0])
      forced=[]
      for c in prefix:
        if len(set(forced+[c]))>=len(members):break
        forced.append(c)
      cases.append(dict(group=title,members=members,common_header_avoiding_prefix=prefix,
                        guaranteed_reference_prefix=forced,raw_interval=[1,1+len(forced)]))
    n,d,s,k=source['parameter'];key=source['key'];assert (n,d,s,k)==(83,33,8,41)
    for word,row in zip(source['words'],source['rows']):
      a=key[:];out=[]
      for t,h in enumerate(word):
        assert h<(n if t==0 else k);out.append(a[h]);a=step(a,h,d,s)
      assert out==row
    ref=key[-s:]+key[:-s];word=[];prefix=cases[2]['guaranteed_reference_prefix']
    for c in prefix:
      h=ref.index(c);assert h<k;word.append(h);ref=step(ref,h,d,s)
    assert word==[23,14,1,1,9]
    return dict(actual_groups=cases,source_reference_word=word,source_key_sha256=digest(key),
                source_words_sha256=digest(source['words']),source_rows_sha256=digest(source['rows']))
def main():
    start=time.perf_counter();raw=json.loads((ROOT/'data/corpus.json').read_bytes())
    sourcepath=ROOT/'experiments/naugam_partner_unique/source.json';source=json.loads(sourcepath.read_bytes())
    result=dict(status='PASS',finite=[finite(5,2,start),finite(7,3,start)],application=application(raw,source),
                hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',sourcepath,HERE/'PLAN.md',HERE/'run.py']},
                coordinates='zero-based/header-inclusive/half-open',seconds=time.perf_counter()-start,
                solver_run=False,key_recovery_claimed=False,historical_solution_claimed=False)
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
