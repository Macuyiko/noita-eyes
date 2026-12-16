"""Ad hoc direct arithmetic reproduction; supplied BWT route, not its derivation."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
cp=R/'data/corpus.json';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
d=[row[0]%5 for row in c.values()];grid=[d[i:i+3] for i in range(0,9,3)]
sums=[sum(row[j] for row in grid) for j in range(3)]
# External supplied last column and primary index: no trail search or proof.
L='300113422';primary=0
table=['']*len(L)
for _ in L:table=sorted(L[i]+table[i] for i in range(len(L)))
text=table[primary]
# Separate LF inversion using occurrence-labelled sorting.
order=sorted(range(len(L)),key=lambda i:(L[i],i));lf=[None]*len(L)
for first,last in enumerate(order):lf[last]=first
row=primary;backwards=[]
for _ in L:backwards.append(L[row]);row=lf[row]
assert ''.join(reversed(backwards))==text
cycles=[];seen=set()
for start in range(len(L)):
 if start not in seen:
  cycle=[];i=start
  while i not in seen:seen.add(i);cycle.append(i);i=lf[i]
  cycles.append(cycle)
assert len(cycles)==1
values=[int(text[i:i+3],5) for i in range(0,len(text),3)]
# The second N97 survivor is the named W2/W4 third-digit swap.
alternate=d[:];alternate[3],alternate[7]=alternate[7],alternate[3]
r=dict(corpus_sha256=sha(cp),code_sha256=sha(Path(__file__)),names=list(c),headers=[a[0] for a in c.values()],digits=d,grid=grid,column_sums=sums,alternate_digits=alternate,alternate_column_sums=[sum(alternate[j::3]) for j in range(3)],supplied_last_column=L,supplied_primary_index=primary,inverse=text,values=values,display=''.join(chr(v+32) for v in values),lf=lf,cycles=cycles,scope='Direct arithmetic only; external trail/primary-row selection and historical freezing not independently validated; no enumeration or body decoding.')
(P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r))
