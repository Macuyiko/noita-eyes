from gap_one import *
def test(key):
 deck=key['deck'];words=key['words']
 assert verify(deck,words)==key['used']
 known=set(D['W1'][1:]+D['E2'][1:57])
 assert 49 in known
 a=forward(words['E2']+[0])
 pos=a[2].index(deck.index(49))
 assert pos>=37 and all(D[k][1:4]==[66,5,49] for k in D if k not in ('W1','E1','E2'))
 nxt=a[-1].index(deck.index(10))
 assert D['E2'][57]==10 and 10 in known
 def fail(k,i,order,slots):
  if i==len(D[k]):return i
  c=D[k][i]
  opts=[order.index(slots[c])] if c in slots else [x for x in range(37) if order[x] not in slots.values()]
  return max([i]+[fail(k,i+1,[order[j] for j in inv[colors[x]]],slots|{c:order[x]}) for x in opts if x<37])
 slots={x:deck.index(x) for x in known}
 return dict(known=len(slots),other6=pos,e2slot=nxt,e2fail=fail('E2',57,a[-1],slots),e1fail=fail('E1',25,a[24],slots))
if __name__=='__main__':
 path=Path(__file__).with_name('gap_one.json')
 out=[test(key) for key in json.loads(path.read_bytes())['keys']]
 print(out,flush=True)
 q=Path(__file__)
 q.with_suffix('.json').write_text(json.dumps(dict(dependency=sha(path.read_bytes()),tests=out,script=sha(q.read_bytes()),corpus=sha(C.read_bytes()),coordinates='raw zero based'),indent=2))
