from gap_join import *
def search(v,first,words,stats,examples,collect):
 root=list(range(83))
 for t in reversed(first):root=[root[j] for j in rows[t]]
 oo={}
 for k,s in words.items():
  o=root
  for t in s:o=[o[j] for j in inv[t]]
  oo[k]=o
 for k in ('E3','W3'):
  j=oo[k].index(v[67].bit_length()-1)
  if j>=37:return
 def save(name,q,paths):
  if name in examples:return
  deck=assign(q)
  for t in reversed(first):deck=[deck[j] for j in rows[t]]
  use=verify(deck,paths)
  examples[name]=dict(deck=deck,paths=paths,used=use,sha=sha(json.dumps([deck,rows,colors]).encode()))
 def step(idx,q,paths,orders):
  stats['steps']+=1
  if idx==4:
   save('base',q,paths)
  if idx==5:save('split',q,paths)
  if idx==len(plan):
   save('end',q,paths);collect.append((q,paths,root));return False
  if idx==1:
   for c in (21,44):
    assert q[c].bit_count()==1
    j=orders['E4'].index(q[c].bit_length()-1)
    if min(row[j] for row in rows)>=37:return False
  k,n=plan[idx]
  a=len(paths[k])+1
  for seq,u in grow(D[k],a,n,q,orders[k],Counter()):
   stats[str(idx)+'_'+k]+=1
   r=orders[k]
   for t in seq:r=[r[j] for j in inv[t]]
   keys=[k] if idx else ['E4','W4','E5']
   if step(idx+1,u,paths|{j:tuple(paths[j])+seq for j in keys},orders|{j:r for j in keys}):return True
  return False
 plan=[('E4',21),('W4',25),('E4',25),('E5',25),('W3',21),('E1',65),('E2',63),('E3',21),('W2',21)]
 if step(0,v,words,oo):stats['all']+=1
def main():
 out=[];stats=Counter();examples={}
 for i,(v,words) in enumerate(join()):
  if i not in (0,9):continue
  for first,other,q in visit(D,v,Counter()):
   paths={k:list(first)+s for k,s in words.items()}|other
   paths['W4']=paths['E5']=other['E4']
   collect=[]
   search(q,first,paths,stats,examples,collect)
   if collect:stats['all']+=1
   out.extend(collect)
   assert stats['steps']<5000000
  print(i,stats,flush=True)
 print('schedules',len(out),flush=True)
 assert stats['all']==6
 # Rebuild every domain from raw 1 including all tied heads, independent of the raw 25 recursion.
 slots=Counter();hashes=[]
 for q,paths,root in out:
  at25=assign(q);deck=[at25[j] for j in root]
  verify(deck,paths)
  assert sum(map(len,paths.values()))==339
  hashes.append(sha(json.dumps([deck,paths],sort_keys=True).encode()))
  places=set(range(83));slots65=None
  for k,word in paths.items():
   pos=list(range(83))
   for i,t in enumerate(word,1):
    if D[k][i]==5:
     places={x for x in places if pos[x]<37 and colors[pos[x]]==t}
    pos=[rows[t][x] for x in pos]
   if k=='E1':slots65=pos
  assert deck.index(5) in places
  slots[tuple(sorted(slots65[x] for x in places))]+=1
 print('card 5',slots,flush=True)
 counts={}
 for k in D:
  counts[k]=[]
  for q,paths,root in out:
   o=root
   for t in paths[k]:o=[o[j] for j in inv[t]]
   i=1+len(paths[k])
   for end in range(i+1,i+7):
    if not next(grow(D[k],i,end,q,o,Counter()),None):break
   else:end=i+7
   counts[k].append(end-1)
 print({k:Counter(x) for k,x in counts.items()},flush=True)
 q=Path(__file__)
 q.with_suffix('.json').write_text(json.dumps(dict(dependency=sha(q.with_name('gap_join.json').read_bytes()),corpus=sha(C.read_bytes()),script=sha(q.read_bytes()),hashes=hashes,slotsets={str(k):n for k,n in slots.items()},counts=stats,tail_hist={k:Counter(x) for k,x in counts.items()},examples=examples,rows=rows,colors=colors,coordinates='raw zero based, paths begin at 1'),indent=2))
if __name__=='__main__':main()
