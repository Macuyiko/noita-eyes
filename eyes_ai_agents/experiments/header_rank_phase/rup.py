"""Independent watched-literal reverse-unit-propagation verifier."""
import time
from collections import defaultdict
class RUP:
    def __init__(self,n):
        self.n=n;self.value=[0]*(n+1);self.trail=[];self.head=0;self.clauses=[];self.watched=[];self.by_literal=defaultdict(list);self.closed=False
    def val(self,lit):return self.value[abs(lit)]*(1 if lit>0 else -1)
    def enqueue(self,lit):
        assert 0<abs(lit)<=self.n
        if self.val(lit)==-1:return False
        if self.val(lit)==0:self.value[abs(lit)]=1 if lit>0 else -1;self.trail.append(lit)
        return True
    def propagate(self):
        while self.head<len(self.trail):
            false=-self.trail[self.head];self.head+=1;watching=self.by_literal[false];j=0
            while j<len(watching):
                cid=watching[j];clause=self.clauses[cid];w=self.watched[cid];which=0 if clause[w[0]]==false else 1;assert clause[w[which]]==false;other=clause[w[1-which]]
                if self.val(other)==1:j+=1;continue
                replacement=next((i for i,l in enumerate(clause) if i not in w and self.val(l)!=-1),None)
                if replacement is not None:
                    w[which]=replacement;watching[j]=watching[-1];watching.pop();self.by_literal[clause[replacement]].append(cid)
                else:
                    if not self.enqueue(other):return False
                    j+=1
        return True
    def add(self,literals):
        if self.closed:return
        clause=list(dict.fromkeys(literals));assert all(0<abs(l)<=self.n for l in clause)
        if any(-l in clause for l in clause):return
        available=[i for i,l in enumerate(clause) if self.val(l)!=-1]
        if not available:self.closed=True;return
        if len(clause)==1:
            self.closed=not(self.enqueue(clause[0]) and self.propagate());return
        indices=available[:2]
        if len(indices)==1:indices.append(next(i for i in range(len(clause)) if i!=indices[0]))
        cid=len(self.clauses);self.clauses.append(clause);self.watched.append(indices)
        for i in indices:self.by_literal[clause[i]].append(cid)
        if len(available)==1:self.closed=not(self.enqueue(clause[available[0]]) and self.propagate())
    def entails_by_rup(self,clause):
        if self.closed:return True
        save=len(self.trail);conflict=False
        for lit in clause:
            if not self.enqueue(-lit):conflict=True;break
        if not conflict:conflict=not self.propagate()
        for lit in self.trail[save:]:self.value[abs(lit)]=0
        del self.trail[save:];self.head=save
        return conflict
def verify(n,clauses,proof,max_lines=200000,seconds=300):
    start=time.monotonic();state=RUP(n)
    for c in clauses:state.add(c)
    initial=state.closed;count=0;deletions=0;saw_empty=False
    for line in proof:
        count+=1
        if count>max_lines or time.monotonic()-start>seconds:return {'status':'UNKNOWN_PROOF_BUDGET','lines':count}
        parts=line.split()
        if not parts:continue
        if parts[0]=='d':deletions+=1;continue
        values=list(map(int,parts));assert values[-1]==0 and 0 not in values[:-1];clause=values[:-1];assert state.entails_by_rup(clause),('NOT_RUP',count);state.add(clause)
        if not clause:saw_empty=True
    assert state.closed and (initial or saw_empty)
    return {'status':'CHECKED_RUP_UNSAT','lines':count,'ignored_deletions':deletions,'initial_unit_conflict':initial,'seconds':time.monotonic()-start}
