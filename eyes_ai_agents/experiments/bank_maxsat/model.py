"""Bidirectional Boolean popcounts and minimum used-rank MaxSAT encoding."""
import hashlib
import importlib.util
import json
from pathlib import Path
import threading
import time
from pysat.examples.rc2 import RC2
from pysat.formula import WCNF
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('n107_events',ROOT/'experiments/low_rank_banks/core.py');E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
class Circuit:
    def __init__(self):
        self.nv=1;self.hard=[[1]];self.gates=[];self.cells=[];self.adders=[];self.counters=[];self.cache={}
    def new(self):self.nv+=1;return self.nv
    def emit(self,clause):
        if 1 in clause or any(-v in clause for v in clause):return
        self.hard.append(sorted(set(v for v in clause if v!=-1),key=lambda v:(abs(v),v)))
    def gate(self,op,a,b):
        if op=='xor':
            if a==-1:return b
            if b==-1:return a
            if a==1:return -b
            if b==1:return -a
            if a==b:return -1
            if a==-b:return 1
        elif op=='and':
            if a==-1 or b==-1 or a==-b:return -1
            if a==1 or a==b:return b
            if b==1:return a
        elif op=='or':
            if a==1 or b==1 or a==-b:return 1
            if a==-1 or a==b:return b
            if b==-1:return a
        else:raise ValueError(op)
        v=self.new();start=len(self.hard)
        clauses=([[-a,-b,-v],[a,b,-v],[a,-b,v],[-a,b,v]] if op=='xor' else [[-a,-b,v],[a,-v],[b,-v]] if op=='and' else [[a,b,-v],[-a,v],[-b,v]])
        for clause in clauses:self.emit(clause)
        self.gates.append([op,a,b,v,start,len(self.hard)]);return v
    def add(self,left,right):
        carry=-1;out=[];cells=[]
        for i in range(max(len(left),len(right))):
            a=left[i] if i<len(left) else -1;b=right[i] if i<len(right) else -1;cin=carry;start=len(self.gates);t=self.gate('xor',a,b);s=self.gate('xor',t,cin);carry=self.gate('or',self.gate('and',a,b),self.gate('and',t,cin));out.append(s);cells.append(len(self.cells));self.cells.append([a,b,cin,s,carry,start,len(self.gates)])
        if carry!=-1:out.append(carry)
        while out and out[-1]==-1:out.pop()
        ident=len(self.adders);self.adders.append(dict(left=left,right=right,output=out,cells=cells));return out,ident
    def counter(self,inputs):
        key=tuple(inputs)
        if key in self.cache:return self.cache[key]
        nodes=[[v] for v in inputs];current=list(range(len(nodes)));merges=[]
        while len(current)>1:
            nxt=[]
            for i in range(0,len(current),2):
                if i+1==len(current):nxt.append(current[i]);continue
                a,b=current[i:i+2];out,adder=self.add(nodes[a],nodes[b]);index=len(nodes);nodes.append(out);merges.append([a,b,adder,index]);nxt.append(index)
            current=nxt
        output=nodes[current[0]] if current else [];ident=len(self.counters);self.counters.append(dict(inputs=inputs,nodes=nodes,merges=merges,root=current[0] if current else None,output=output));self.cache[key]=(output,ident);return output,ident
def build(data):
    records,unique=E.events(data['rows'],data['n'],data['H'],data['label_order']);c=Circuit();bank=[c.new() for _ in range(data['n']-1)];used={r:c.new() for r in range(1-data['n'],data['n']) if r};c.emit([-bank[0]]);implications=[]
    for bit,D,d in unique:
        anchor=bank[bit.bit_length()-1];inputs=[bank[j] for j in range(len(bank)) if D>>j&1];bits,counter=c.counter(inputs)
        for count in range(d+1):
            mismatch=[-v if count>>j&1 else v for j,v in enumerate(bits)];start=len(c.hard);positive=1+d-count;negative=-1-count;c.emit([anchor]+mismatch+[used[positive]]);c.emit([-anchor]+mismatch+[used[negative]]);implications.append(dict(anchor=anchor,counter=counter,count=count,positive=positive,negative=negative,start=start,end=len(c.hard)))
    meta=dict(nv=c.nv,bank=bank,used=used,gates=c.gates,cells=c.cells,adders=c.adders,counters=c.counters,implications=implications,unique=unique,records=records)
    soft=[[-v] for v in used.values()];return c.hard,soft,meta
def solve(hard,soft,wall):
    formula=WCNF()
    for clause in hard:formula.append(clause)
    for clause in soft:formula.append(clause,weight=1)
    fired=threading.Event();started=time.monotonic()
    with RC2(formula,solver='m22',adapt=False,exhaust=False,incr=False,minz=False,process=0,trim=0,verbose=0) as rc2:
        assert hasattr(rc2,'interrupt')
        def interrupt():fired.set();rc2.interrupt()
        timer=threading.Timer(wall,interrupt);timer.daemon=True;timed_started=time.monotonic();timer.start()
        try:assignment=rc2.compute(expect_interrupt=True)
        finally:timer.cancel();timer.join()
        result=dict(status='UNKNOWN_INTERRUPTED' if fired.is_set() else 'NATIVE_OPTIMUM' if assignment is not None else 'NATIVE_HARD_UNSAT',assignment=assignment if not fired.is_set() else None,native_cost=rc2.cost,interrupted=fired.is_set(),compute_wall=time.monotonic()-timed_started,total_solver_wall=time.monotonic()-started,native_statistics=rc2.oracle.accum_stats(),native_time=rc2.oracle.time_accum(),requested_wall=wall)
    return result
def bank_result(solved,meta):
    if solved['assignment'] is None:return None
    truth=set(v for v in solved['assignment'] if v>0);bits=[int(v in truth) for v in meta['bank']];mask=sum(v<<i for i,v in enumerate(bits));ranks=[E.rank(mask,e) for e in meta['records']];support=sorted(set(ranks));enabled=sorted(int(r) for r,v in meta['used'].items() if v in truth);assert enabled==support and len(support)==solved['native_cost']
    return dict(bank=bits,bank_sha256=digest(bits),prefix_ranks=ranks,prefix_support=support,enabled_ranks=enabled)
