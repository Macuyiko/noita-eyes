import itertools,shutil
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
