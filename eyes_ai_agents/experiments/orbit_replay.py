from gap_bridge import *
p=Path(__file__)
def get(tag):
 path=p.with_name('orbit_'+tag+'.json');doc=json.loads(path.read_bytes())
 assert doc['script']==sha(path.with_suffix('.py').read_bytes()) and doc['corpus']==sha(C.read_bytes())
 key=doc['key'];assert sha(json.dumps(key,sort_keys=True).encode())==doc.get('key_sha',doc.get('sha'))
 return key,sha(path.read_bytes())
base,h0=get('fork')
def check(tag):
 z,digest=get(tag);small=tag=='fork'
 root=z['root25' if small else 'deck'];c=[3]*83 if small else z['colors']
 if small:
  for i,t in z['classes']:c[i]=t
 R=[]
 for a,b in base['axes']:
  R.append([(a-i)%41 for i in range(41)]+[41+(b-i)%42 for i in range(42)])
 assert all(sorted(row)==list(range(83)) and all(row[x]==y for y,x in enumerate(row)) for row in R)
 assert sorted(root)==list(range(83))
 assert set(c)==set(range(4)) and all(c[R[t][j]]==3 for j,t in enumerate(c) if t!=3)
 active=[c.index(t) for t in range(3)]
 cells={(k,s+i) for k,s in starts for i in range(12)}
 if not small:cells.update(x for edge in edges for x in edge)
 if tag=='open':
  assert sum(t!=3 for t in c)==37
  cells.update((k,i) for k in z['words'] for i in range(1,25 if k in ('E2','W1') else 21))
 H={};choices={}
 for k,seq in z['words'].items():
  deck=root[:];inputs=[]
  for i,t in enumerate(seq,25 if small else 1):
   x=deck.index(D[k][i]) if (k,i) in cells else active[t]
   assert c[x]==t
   if (k,i) in cells:H[k,i]=x
   inputs.append(x)
   new=[None]*83
   for j,d in enumerate(deck):new[R[t][j]]=d
   deck=new
  choices[k]=inputs
 assert set(H)==cells
 for j in (0,1,2,4,5,7,8,10,11):assert len({H[k,s+j] for k,s in starts})==1
 if not small:assert all(H[x]==H[y] for x,y in edges)
 assert c[H['E2',48]]!=c[H['W1',73]]
 assert c[H['E2',54]]!=c[H['W1',79]]
 detail={}
 if tag=='open':
  for k,seq in D.items():
   deck=root[:]
   for i,x in enumerate(seq[1:],1):
    j=deck.index(x)
    if c[j]==3:detail[k]=[i,x,j];break
    deck=[deck[b] for b in R[c[j]]]
 return dict(key_sha=sha(json.dumps(z,sort_keys=True).encode()),dependency=digest,scored=len(H),active=sum(t!=3 for t in c),used=len(set(H.values())),inputs=choices,failures=detail)
if __name__=='__main__':
 results={tag:check(tag) for tag in ('fork','joint','open')}
 print([(k,v['scored'],v['active'],v['used'],v['failures']) for k,v in results.items()])
 p.with_suffix('.json').write_text(json.dumps(dict(results=results,coordinates='raw zero based, fork from 25 and others from 1, unscored inputs are filler',script=sha(p.read_bytes()),corpus=sha(C.read_bytes())),indent=2))
