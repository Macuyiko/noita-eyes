import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def step(a,h,d,s):
    b=list(a);j=(h+d)%len(b);b[h],b[j]=b[j],b[h];return b[-s:]+b[:-s]if s else b
def conflict(row,c,d):
    previous=None
    for raw,x in enumerate(row):
        if raw==0 or x not in(c,d):continue
        if previous is not None and previous[1]==x:return[previous[0],raw]
        previous=(raw,x)
    return None
def graph(row,n):
    repeated=sorted(c for c,count in collections.Counter(row[1:]).items()if count>=2);neighbors={};forbidden={}
    for c in repeated:
        neighbors[str(c)]=[];forbidden[str(c)]={}
        for d in range(n):
            if d==c:continue
            bad=conflict(row,c,d)
            if bad is None:neighbors[str(c)].append(d)
            else:forbidden[str(c)][str(d)]=bad
    zero=[int(c)for c,partners in neighbors.items()if not partners]
    return dict(neighbors=neighbors,zero_mate_labels=zero,
                certificate=dict(card=zero[0],forbidden_partners=forbidden[str(zero[0])])if zero else None)
def positive(n,key,d,k,first,body):
    board=step(key,first,d,0);mate={}
    for h in range(k):a,b=board[h],board[h+d];assert a!=b and a not in mate and b not in mate;mate[a]=b;mate[b]=a
    row=[key[first]]
    for h in body:row.append(board[h]);board=step(board,h,d,0)
    for c in set(row[1:]):assert c in mate and conflict(row,c,mate[c])is None
    return row,mate
def small():
    total=0;outside=0
    for n in [5,7]:
        keys=itertools.permutations(range(n))if n==5 else[list(range(n)),list(reversed(range(n))) ]
        for key in keys:
          for d in range(1,n):
           for k in range(1,min(d,n-d)+1):
            for first in range(n):
             for body in itertools.product(range(k),repeat=4):
                positive(n,key,d,k,first,body);total+=1;outside+=first>=k
    return dict(traces=total,nonce_outside_body_window=outside)
def boundary(d,s,k):
    key=list(range(5));count=0
    for first in range(5):
      for body in itertools.product(range(k),repeat=8):
        word=[first]+list(body);board=key[:];row=[]
        for h in word:row.append(board[h]);board=step(board,h,d,s)
        count+=1;g=graph(row,5)
        if g['certificate']:return dict(status='COUNTEREXAMPLE',parameter=[5,d,s,k],key=key,word=word,row=row,certificate=g['certificate'],traces=count)
    return dict(status='NO_COUNTEREXAMPLE_IN_FROZEN_SCOPE',parameter=[5,d,s,k],traces=count)
def main():
    assert not(HERE/'result.json').exists();start=time.perf_counter();tiny=small()
    boundaries=[boundary(1,1,2),boundary(1,0,2)]
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    rng=random.Random(908000);key=list(range(83));rng.shuffle(key);words=[];rows=[];mates=[]
    for i,row in enumerate(actual):
        word=[41+i]+[rng.randrange(41)for _ in range(len(row)-1)];out,mate=positive(83,key,41,41,word[0],word[1:])
        words.append(word);rows.append(out);mates.append(mate)
    source=dict(seed=908000,parameter=[83,41,0,41],key=key,words=words,rows=rows,true_mates=mates,
                key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(rows),body_labels=len({c for row in rows for c in row[1:]}))
    (HERE/'source.json').write_text(json.dumps(source,indent=2)+'\n')
    results=[dict(panel=name,**graph(row,83))for name,row in zip(raw['names'],actual)]
    renamed=[[(7*c+11)%83 for c in row]for row in actual]
    for original,row in zip(results,renamed):
        renamedgraph=graph(row,83)
        for c,neighbors in original['neighbors'].items():assert sorted((7*d+11)%83 for d in neighbors)==renamedgraph['neighbors'][str((7*int(c)+11)%83)]
    assert time.perf_counter()-start<60
    result=dict(status='COMPLETE',tiny=tiny,boundaries=boundaries,panels=results,source_sha256=sha(HERE/'source.json'),seconds=time.perf_counter()-start,
                model_family_impossible=any(p['zero_mate_labels']for p in results),all_target_exposed=True,coordinates='zero-based/header-inclusive/half-open',
                hashes={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status='COMPLETE',tiny=tiny,boundaries=[dict(status=v['status'],parameter=v['parameter'],traces=v['traces'])for v in boundaries],body_source_labels=source['body_labels'],model_family_impossible=result['model_family_impossible'],zero_mate_counts={v['panel']:len(v['zero_mate_labels'])for v in results},seconds=result['seconds']),indent=2))
if __name__=='__main__':main()
