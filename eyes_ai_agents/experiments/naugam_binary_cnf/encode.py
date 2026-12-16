"""Exact physical position circuit CNF; no unknown key hints."""
import hashlib,importlib.util,itertools,json,math,shutil,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
Q=module('independent_quotient_constructor',ROOT/'experiments/naugam_transport_hall/audit.py')
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Circuit:
    def __init__(self,path=None):
        self.variables=1;self.count=0;self.clauses=[];self.gates=[];self.cache={};self.mods={};self.path=path
        self.file=path.open('wb')if path else None;self.emit([1])
    def new(self):self.variables+=1;return self.variables
    def emit(self,lits):
        self.count+=1
        if self.file:self.file.write((' '.join(map(str,lits))+' 0\n').encode())
        else:self.clauses.append(lits)
    def clause(self,*lits):
        values=set(lits)
        if 1 in values or any(-x in values for x in values):return
        values.discard(-1);self.emit(sorted(values,key=lambda x:(abs(x),x)))
    def and_(self,*args):
        values=set(args)
        if -1 in values or any(-x in values for x in values):return -1
        values.discard(1)
        if not values:return 1
        if len(values)==1:return next(iter(values))
        values=tuple(sorted(values));key=('and',values)
        if key in self.cache:return self.cache[key]
        z=self.new();self.cache[key]=z;self.gates.append(['and',z,list(values)])
        for a in values:self.clause(-z,a)
        self.clause(z,*[-a for a in values]);return z
    def or_(self,a,b):return -self.and_(-a,-b)
    def xor(self,a,b):
        if a==b:return -1
        if a==-b:return 1
        if a==1:return -b
        if b==1:return -a
        if a==-1:return b
        if b==-1:return a
        a,b=sorted((a,b));key=('xor',a,b)
        if key in self.cache:return self.cache[key]
        z=self.new();self.cache[key]=z;self.gates.append(['xor',z,[a,b]])
        for x,y in itertools.product([False,True],repeat=2):self.clause(-a if x else a,-b if y else b,z if x^y else-z)
        return z
    def mux_into(self,z,s,a,b):
        self.clause(-s,-a,z);self.clause(-s,a,-z);self.clause(s,-b,z);self.clause(s,b,-z)
    def mux(self,s,a,b):
        if s==1:return a
        if s==-1:return b
        if a==b:return a
        if a==1 and b==-1:return s
        if a==-1 and b==1:return -s
        key=('mux',s,a,b)
        if key in self.cache:return self.cache[key]
        z=self.new();self.cache[key]=z;self.gates.append(['mux',z,[s,a,b]]);self.mux_into(z,s,a,b);return z
    def eqvec(self,a,b):return self.and_(*[-self.xor(x,y)for x,y in zip(a,b)])
    def equate(self,a,b):
        for x,y in zip(a,b):self.clause(-x,y);self.clause(x,-y)
    def upper(self,a,maximum):
        if maximum<0:self.clause();return
        for i in range(len(a)):
            if not maximum>>i&1:self.clause(-a[i],*[-a[j]if maximum>>j&1 else a[j]for j in range(i+1,len(a))])
    def domain(self,a,mask,p):
        limit=mask.bit_length()
        if mask==(1<<limit)-1:self.upper(a,limit-1);return
        self.upper(a,p-1)
        for value in range(p):
            if not mask>>value&1:self.clause(*[-bit if value>>i&1 else bit for i,bit in enumerate(a)])
    def ge(self,a,value):
        out=1
        for i,bit in enumerate(a):out=self.and_(bit,out)if value>>i&1 else self.or_(bit,out)
        return out
    def add(self,a,c):
        carry=-1;out=[]
        for i,bit in enumerate(a):
            one=c>>i&1;value=self.xor(bit,carry);out.append(-value if one else value)
            if i+1<len(a):carry=self.or_(bit,carry)if one else self.and_(bit,carry)
        return out
    def modadd(self,a,c,p):
        c%=p
        if not c:return a
        key=(tuple(a),c,p)
        if key in self.mods:return self.mods[key]
        wrap=self.ge(a,p-c);plain=self.add(a,c);wrapped=self.add(a,(c-p)%(1<<len(a)))
        out=[self.mux(wrap,x,y)for x,y in zip(wrapped,plain)];self.mods[key]=out;return out
    def finish(self,path):
        if self.file:self.file.close()
        with path.open('wb')as out:
            out.write(f'p cnf {self.variables} {self.count}\n'.encode())
            if self.path:
                with self.path.open('rb')as src:shutil.copyfileobj(src,out)
            else:
                for clause in self.clauses:out.write((' '.join(map(str,clause))+' 0\n').encode())
def build(rows,param,words,name=None):
    start=time.monotonic();p,d,s,k=param;tr,groups,domains,cliques,packed=Q.reconstruct(rows,param,words)
    width=(p-1).bit_length();cnf=Circuit(HERE/(name+'.raw.cnf')if name else None);primary=[]
    for mask in domains:
        bits=[cnf.new()for _ in range(width)];primary.append(bits);cnf.domain(bits,mask,p)
    roots={str(card):groups[0,card]for card in sorted(tr['live'][0])}
    for a,b in itertools.combinations(roots.values(),2):cnf.clause(*[cnf.xor(x,y)for x,y in zip(primary[a],primary[b])])
    transitions=[];seen=set()
    for w in range(1,len(tr['parent'])):
        v,eye=tr['parent'][w];h=groups[v,eye];head=primary[h]
        partner=cnf.modadd(head,d,p);rotated=cnf.modadd(head,s,p)
        for card in sorted(tr['live'][w]):
            before,after=groups[v,card],groups[w,card];signature=(h,before,after,card==eye)
            if signature in seen:continue
            seen.add(signature);transitions.append(list(signature))
            if card==eye:cnf.equate(primary[after],cnf.modadd(head,d+s,p))
            else:
                touch=cnf.eqvec(primary[before],partner);normal=cnf.modadd(primary[before],s,p)
                for z,a,b in zip(primary[after],rotated,normal):cnf.mux_into(z,touch,a,b)
    meta=dict(rows=rows,param=param,words=words,primary=primary,domains=domains,roots=roots,groups=[[v,c,i]for(v,c),i in sorted(groups.items())],transitions=transitions,gates=cnf.gates,variables=cnf.variables,clauses=cnf.count,width=width)
    if name:
        path=HERE/(name+'.cnf');cnf.finish(path);meta['cnf_sha256']=sha(path);meta['cnf_bytes']=path.stat().st_size
        (HERE/(name+'_meta.json')).write_text(json.dumps(meta,separators=(',',':'))+'\n')
    meta['seconds']=time.monotonic()-start
    return cnf,meta,tr,groups
def extension(meta,positions):
    truth=bytearray(meta['variables']+1);truth[1]=1;covered={1}
    for i,bits in enumerate(meta['primary']):
        for j,var in enumerate(bits):truth[var]=(positions[i]>>j)&1;covered.add(var)
    def value(lit):assert abs(lit)in covered;return bool(truth[abs(lit)])if lit>0 else not truth[-lit]
    for kind,z,args in meta['gates']:
        values=list(map(value,args));v=all(values)if kind=='and'else values[0]^values[1]if kind=='xor'else values[1]if values[0]else values[2]
        truth[z]=v;covered.add(z)
    assert len(covered)==meta['variables'];return truth
def true_clauses(clauses,truth):return all(any(bool(truth[abs(lit)])==(lit>0)for lit in clause)for clause in clauses)
