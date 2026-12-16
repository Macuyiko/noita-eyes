"""Permutation plus contiguous2/4tiling necessary CNF; no full cipher key."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
class Formula:
 def __init__(self):self.variables=0;self.clauses=[];self.amos=[]
 def new(self):self.variables+=1;return self.variables
 def add(self,values):
  s=set(values)
  if any(-x in s for x in s):return
  assert 0 not in s;self.clauses.append(sorted(s,key=lambda x:(abs(x),x)))
 def amo(self,items):
  if len(items)<2:return
  aux=[self.new()for _ in range(len(items)-1)];self.amos.append(dict(inputs=items.copy(),aux=aux))
  for i,var in enumerate(items[:-1]):
   self.add([-var,aux[i]])
   if i:self.add([-aux[i-1],aux[i]]);self.add([-var,-aux[i-1]])
  self.add([-items[-1],-aux[-1]])
 def exactly(self,items):self.add(items);self.amo(items)
def build(rows,p=83,bound=3,name=None):
 f=Formula();edge={(a,b):f.new()for a in range(p)for b in range(p)if a!=b}
 for a in range(p):f.exactly([edge[a,b]for b in range(p)if b!=a])
 for b in range(p):f.exactly([edge[a,b]for a in range(p)if a!=b])
 panels=[]
 for panel,row in enumerate(rows):
  n=len(row);inc=[[]for _ in range(n+1)];out=[[]for _ in range(n+1)];tiles=[];starts=[];ends=[]
  for i in range(n):
   options=[]
   if i+2<=n:options.append((2,0,[(row[i],row[i+1])]))
   if i+4<=n:
    a,b,c,d=row[i:i+4];options.extend([(4,0,[(a,b),(c,d)]),(4,1,[(a,c),(b,d)]),(4,2,[(a,d),(b,c)])])
   for length,choice,pairs in options:
    var=f.new();tiles.append(dict(start=i,length=length,choice=choice,pairs=pairs,var=var));out[i].append(var);inc[i+length].append(var)
    for a,b in pairs:f.add([-var,edge[a,b]]if a!=b else[-var])
  for i in range(min(bound,n)+1):var=f.new();starts.append([i,var]);inc[i].append(var)
  for i in range(max(0,n-bound),n+1):var=f.new();ends.append([i,var]);out[i].append(var)
  f.exactly([v for i,v in starts]);f.exactly([v for i,v in ends])
  for i in range(n+1):
   f.amo(inc[i]);f.amo(out[i])
   for var in inc[i]:f.add([-var]+out[i])
   for var in out[i]:f.add([-var]+inc[i])
  panels.append(dict(starts=starts,ends=ends,tiles=tiles))
 meta=dict(rows=rows,p=p,bound=bound,variables=f.variables,clauses=len(f.clauses),edges=[[a,b,v]for(a,b),v in edge.items()],panels=panels,amos=f.amos)
 if name:
  path=HERE/(name+'.cnf')
  with path.open('wb')as stream:
   stream.write(f'p cnf {f.variables} {len(f.clauses)}\n'.encode())
   for clause in f.clauses:stream.write((' '.join(map(str,clause))+' 0\n').encode())
  (HERE/(name+'_meta.json')).write_text(json.dumps(meta,separators=(',',':'))+'\n');meta['cnf_sha256']=sha(path)
 return f,meta
def known(meta,source):
 truth=bytearray(meta['variables']+1);P={int(a):b for a,b in source['P'].items()}
 for a,b,var in meta['edges']:truth[var]=P[a]==b
 for data,panel in zip(source['layout'],meta['panels']):
  for i,var in panel['starts']:truth[var]=i==data['prefix']
  for i,var in panel['ends']:truth[var]=i==data['end']
  for start,length in data['tiles']:
   options=[t for t in panel['tiles']if t['start']==start and t['length']==length and all(P[a]==b for a,b in t['pairs'])];assert options;truth[options[0]['var']]=1
 for record in meta['amos']:
  value=False
  for var,aux in zip(record['inputs'][:-1],record['aux']):value=value or bool(truth[var]);truth[aux]=value
 return truth
def satisfied(clauses,truth):return all(any(bool(truth[abs(v)])==(v>0)for v in clause)for clause in clauses)
def decode(meta,truth):
 P={a:b for a,b,v in meta['edges']if truth[v]};assert len(P)==meta['p']and len(set(P.values()))==meta['p']and all(a!=b for a,b in P.items());paths=[]
 for row,panel in zip(meta['rows'],meta['panels']):
  starts=[i for i,v in panel['starts']if truth[v]];ends=[i for i,v in panel['ends']if truth[v]];assert len(starts)==len(ends)==1;position=starts[0];tiles=[]
  while position!=ends[0]:
   options=[t for t in panel['tiles']if t['start']==position and truth[t['var']]];assert len(options)==1;t=options[0];assert all(P[a]==b for a,b in t['pairs']);tiles.append(t);position+=t['length'];assert position<=ends[0]
  assert sum(bool(truth[t['var']])for t in panel['tiles'])==len(tiles);paths.append(dict(prefix=starts[0],end=ends[0],suffix=len(row)-ends[0],tiles=tiles))
 return dict(P=P,paths=paths)
