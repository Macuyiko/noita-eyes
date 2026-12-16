from gap_bridge import *
def extend(key,k):
 a,b=bounds[k]
 R=key['rows'];cc=key['colors']
 positions={c:key['decks'][k].index(c) for c in set(D[k][a:b])}
 def move(d,x):
  row=R[cc[x]]
  return {c:row[y] for c,y in d.items()}
 for x in key['heads'][k]:positions=move(positions,x)
 # All remaining symbols in these tails either occur once or have a
 # later use. Track slots, but merge states differing only in dead labels.
 states={(tuple(sorted(positions.items())),frozenset(positions.values()))}
 counts=[]; example=None
 for i in range(b,len(D[k])):
  c=D[k][i];later=set(D[k][i+1:]);out=set();forced=set()
  for live,used in states:
   d=dict(live)
   if c in d:forced.add(d[c])
   for x in ([d[c]] if c in d else sorted(set(range(37))-used)):
    if x>=37:continue
    row=R[cc[x]];d[c]=x
    out.add((tuple(sorted((v,row[y]) for v,y in d.items() if v in later)),frozenset(row[y] for y in used|{x})))
    if len(out)>100000:return dict(counts=counts,cap=i)
  counts.append(len(out))
  if not out:return dict(counts=counts,fail=i,card=c,forced=sorted(forced))
  states=out
 return dict(counts=counts,end=True)
if __name__=='__main__':
 path=p.with_suffix('.json')
 raw=path.read_bytes()
 tests=[]
 for item in json.loads(raw)['keys']:
  key=item['key']
  assert replay(key)==item['audit']
  tests.append({k:extend(key,k) for k in bounds})
  print(tests[-1])
 q=Path(__file__)
 q.with_suffix('.json').write_text(json.dumps(dict(dependency=sha(raw),script=sha(q.read_bytes()),corpus=sha(C.read_bytes()),tests=tests),indent=2))
def w4(key):
 k='W4';a,b=bounds[k];tail=D[k][b:]
 R=key['rows'];cc=key['colors']
 O=list(range(83));back=list(map(inverse,R))
 for x in key['heads'][k]:O=[O[j] for j in back[cc[x]]]
 known={c:key['decks'][k].index(c) for c in set(D[k][a:b])}
 free=set(range(83))-set(known.values())
 def visit(i,order,choices):
  if i==len(tail):
   match={}
   def push(c,seen):
    for x in sorted(choices[c]-seen):
     if x in seen:continue
     seen.add(x)
     if x not in match or push(match[x],seen):
      match[x]=c;return True
    return False
   if all(push(c,set()) for c in choices):
    deck=key['decks'][k][:]
    for x,c in match.items():
     j=deck.index(c);deck[j],deck[x]=deck[x],c
    d=deck[:];heads=[]
    for c in D[k][a:]:
     x=d.index(c);assert x<37
     heads.append(x)
     d=[d[j] for j in back[cc[x]]]
    assert heads[:b-a]==key['heads'][k]
    return dict(entry=deck,heads=heads[b-a:],sha=sha(json.dumps(deck).encode()))
   return
  c=tail[i]
  for t in range(2):
   can={order[j] for j,u in enumerate(cc) if u==t}
   if c in known:
    if known[c] not in can:continue
    tmp=choices
   else:
    slots=can&choices.get(c,free)
    if not slots:continue
    tmp={**choices,c:slots}
   r=visit(i+1,[order[j] for j in back[t]],tmp)
   if r:return r
 return visit(0,O,{}) or dict(impossible=True)
if __name__=='__main__':
 for test,item in zip(tests,json.loads(raw)['keys']):
  test['W4_exact']=w4(item['key']);print(test['W4_exact'].get('heads','impossible'))
 q.with_suffix('.json').write_text(json.dumps(dict(dependency=sha(raw),script=sha(q.read_bytes()),corpus=sha(C.read_bytes()),tests=tests),indent=2))
