"""Persistent CNF and one-direction reduced threshold BDDs."""
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import pycryptosat

class CNF:
    def __init__(self,path=None,threads=1):
        self.solver=pycryptosat.Solver(threads=threads);self.threads=threads
        self.variables=0;self.clauses=0;self.nodes=0;self.units={};self.digest=hashlib.sha256();self.bytes=0
        self.path=Path(path) if path is not None else None
        self.file=self.path.open('wb') if self.path else None
        self.nodefile=self.path.with_suffix('.nodes.jsonl').open('w',encoding='utf-8') if self.path else None
        self.pbfile=self.path.with_suffix('.pb.jsonl').open('w',encoding='utf-8') if self.path else None
        self.memory_clauses=[] if self.path is None else None;self.memory_nodes=[];self.memory_pb=[]
        self.new();self.clause([1])
    def new(self,register=False):
        self.variables+=1
        if register:self.clause([self.variables,-self.variables])
        return self.variables
    def clause(self,lits):
        lits=list(map(int,lits));self.solver.add_clause(lits)
        raw=(' '.join(map(str,lits))+' 0\n').encode();self.digest.update(raw);self.bytes+=len(raw);self.clauses+=1
        if self.file:self.file.write(raw)
        else:self.memory_clauses.append(lits)
        if len(lits)==1:
            lit=lits[0];self.units.setdefault(abs(lit),lit>0)
    def literal(self,lit):
        return (1 if self.units[abs(lit)]==(lit>0) else -1) if abs(lit) in self.units else lit
    def threshold(self,terms,bound,guard=1):
        first_clause=self.clauses
        guard0=guard;guard=self.literal(guard)
        if guard==-1:return
        coefficients={};offset=0
        for lit,c in terms:
            lit,c=int(lit),int(c)
            if lit<0:offset+=c;c=-c;lit=-lit
            coefficients[lit]=coefficients.get(lit,0)+c
        normalized=[];used={}
        for var,c in sorted(coefficients.items()):
            if not c:continue
            if var in self.units:offset+=c*int(self.units[var]);used[var]=self.units[var];continue
            if c<0:offset+=c;normalized.append((-var,-c))
            else:normalized.append((var,c))
        target=int(bound)-offset;divisor=math.gcd(*(w for lit,w in normalized)) if normalized else 1
        normalized=[(lit,w//divisor) for lit,w in normalized];target=-(-target//divisor)
        normalized.sort(key=lambda t:(-t[1],t[0]));suffix=[0]*(len(normalized)+1)
        for i in range(len(normalized)-1,-1,-1):suffix[i]=suffix[i+1]+normalized[i][1]
        first=self.nodes
        @lru_cache(None)
        def build(i,remaining):
            if remaining<=0:return 1
            if remaining>suffix[i]:return -1
            lit,weight=normalized[i];low=build(i+1,remaining);high=build(i+1,remaining-weight)
            if low==high:return low
            if low==-1 and high==1:return lit
            if low==1 and high==-1:return -lit
            z=self.new();node=[z,lit,low,high,i,remaining];self.nodes+=1
            if self.nodefile:self.nodefile.write(json.dumps(node,separators=(',',':'))+'\n')
            else:self.memory_nodes.append(node)
            self.clause([-z,-lit,high]);self.clause([-z,lit,low]);return z
        root=build(0,target)
        self.clause([root] if guard==1 else [-guard,root])
        record=dict(terms=[[int(l),int(c)] for l,c in terms],bound=int(bound),guard=guard0,reduced_guard=guard,
                    used_units=used,offset=offset,divisor=divisor,normalized=normalized,target=target,
                    first_node=first,last_node=self.nodes,root=root,first_clause=first_clause,last_clause=self.clauses)
        if self.pbfile:self.pbfile.write(json.dumps(record,separators=(',',':'))+'\n')
        else:self.memory_pb.append(record)
    def checkpoint(self):
        if self.file:self.file.flush();self.nodefile.flush();self.pbfile.flush()
        return dict(variables=self.variables,clauses=self.clauses,nodes=self.nodes,cnf_bytes=self.bytes,cnf_sha256=self.digest.hexdigest())
    def close(self):
        for file in (self.file,self.nodefile,self.pbfile):
            if file:file.close()

def positive_semidefinite(matrix):
    """Exact integer Schur complements; arbitrary-precision Python arithmetic."""
    a=[list(map(int,row)) for row in matrix]
    while a:
        n=len(a)
        for i in range(n):
            if a[i][i]<0:return False
            if a[i][i]==0 and any(a[i][j] for j in range(n)):return False
        pivot=next((i for i in range(n) if a[i][i]>0),None)
        if pivot is None:return True
        order=[pivot]+[i for i in range(n) if i!=pivot];a=[[a[i][j] for j in order] for i in order];d=a[0][0]
        a=[[d*a[i][j]-a[i][0]*a[0][j] for j in range(1,n)] for i in range(1,n)]
        common=math.gcd(*(abs(x) for row in a for x in row)) if a else 0
        if common>1:a=[[x//common for x in row] for row in a]
    return True

def psd_catalogue():
    out={}
    import itertools
    for n in range(1,6):
        pairs=list(itertools.combinations(range(n),2));bad=[]
        for mask in range(1<<len(pairs)):
            a=[[2*int(i==j) for j in range(n)] for i in range(n)]
            for k,(i,j) in enumerate(pairs):a[i][j]=a[j][i]=(mask>>k)&1
            if not positive_semidefinite(a):bad.append(mask)
        out[str(n)]=bad
    return out
