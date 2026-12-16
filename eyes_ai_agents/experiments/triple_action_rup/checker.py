"""Independent array-based RUP checker. No SAT backend used here."""
import numpy as np
from numba import njit


@njit(cache=True,nogil=True)
def lit_value(lit,values):
    return values[abs(lit)] if lit>0 else -values[abs(lit)]


@njit(cache=True,nogil=True)
def literal_index(lit):
    return 2*(abs(lit)-1)+(1 if lit<0 else 0)


@njit(cache=True,nogil=True)
def enqueue(lit,values,trail,state):
    value=lit_value(lit,values)
    if value==-1: return False
    if value==0:
        values[abs(lit)]=1 if lit>0 else -1
        trail[state[0]]=lit; state[0]+=1
    return True


@njit(cache=True,nogil=True)
def propagate(data,offsets,watch,following,heads,values,trail,state):
    while state[1]<state[0]:
        false_lit=-trail[state[1]]; state[1]+=1; li=literal_index(false_lit)
        slot=heads[li]; previous=-1
        while slot!=-1:
            next_slot=following[slot]; other_slot=slot^1
            other=data[watch[other_slot]]
            if lit_value(other,values)==1:
                previous=slot; slot=next_slot; continue
            cid=slot//2; replacement=-1
            for position in range(offsets[cid],offsets[cid+1]):
                if position!=watch[slot] and position!=watch[other_slot] and lit_value(data[position],values)!=-1:
                    replacement=position; break
            if replacement!=-1:
                if previous==-1: heads[li]=next_slot
                else: following[previous]=next_slot
                watch[slot]=replacement; new_literal=literal_index(data[replacement])
                following[slot]=heads[new_literal]; heads[new_literal]=slot
                slot=next_slot
            else:
                if not enqueue(other,values,trail,state): return False
                previous=slot; slot=next_slot
    return True


@njit(cache=True,nogil=True)
def add_clause(cid,data,offsets,watch,following,heads,values,trail,state):
    if state[2]: return
    first=-1; second=-1
    for position in range(offsets[cid],offsets[cid+1]):
        if lit_value(data[position],values)!=-1:
            if first==-1: first=position
            elif second==-1: second=position
    if first==-1:
        state[2]=1; return
    if offsets[cid+1]-offsets[cid]==1:
        if not enqueue(data[first],values,trail,state) or not propagate(data,offsets,watch,following,heads,values,trail,state): state[2]=1
        return
    unit=second==-1
    if unit: second=offsets[cid] if offsets[cid]!=first else offsets[cid]+1
    for which in range(2):
        slot=2*cid+which; watch[slot]=first if which==0 else second
        li=literal_index(data[watch[slot]]); following[slot]=heads[li]; heads[li]=slot
    if unit:
        if not enqueue(data[first],values,trail,state) or not propagate(data,offsets,watch,following,heads,values,trail,state): state[2]=1


@njit(cache=True,nogil=True)
def kernel(n,data,offsets,original,proof_lines,timeout):
    count=len(offsets)-1
    watch=np.full(2*count,-1,np.int64); following=np.full(2*count,-1,np.int64)
    heads=np.full(2*n,-1,np.int64); values=np.zeros(n+1,np.int8); trail=np.zeros(n+1,np.int32)
    state=np.zeros(3,np.int64)
    for cid in range(original):
        if timeout[0]: return 2,cid,0
        add_clause(cid,data,offsets,watch,following,heads,values,trail,state)
    initial=state[2]!=0; empty=False; checked=0
    for cid in range(original,count):
        if timeout[0]: return 2,proof_lines[cid-original],checked
        checked+=1; conflict=state[2]!=0; saved=state[0]
        if not conflict:
            for position in range(offsets[cid],offsets[cid+1]):
                if not enqueue(-data[position],values,trail,state): conflict=True; break
            if not conflict: conflict=not propagate(data,offsets,watch,following,heads,values,trail,state)
        for i in range(saved,state[0]): values[abs(trail[i])]=0
        state[0]=saved; state[1]=saved
        if not conflict: return 0,proof_lines[cid-original],checked
        add_clause(cid,data,offsets,watch,following,heads,values,trail,state)
        if offsets[cid]==offsets[cid+1]: empty=True
    if state[2] and (initial or empty): return 1,0,checked
    return 0,-1,checked


def arrays(n,clauses,proof):
    normalized=[list(dict.fromkeys(c)) for c in clauses]; original=len(normalized); lines=[]; deletions=0
    for number,line in enumerate(proof,1):
        fields=line.split()
        if not fields: continue
        if fields[0]=='d': deletions+=1; continue
        literals=list(map(int,fields)); assert literals and literals[-1]==0 and 0 not in literals[:-1]
        assert all(0<abs(lit)<=n for lit in literals[:-1])
        normalized.append(list(dict.fromkeys(literals[:-1]))); lines.append(number)
    assert all(all(0<abs(lit)<=n for lit in c) for c in normalized)
    offsets=np.zeros(len(normalized)+1,np.int64)
    for i,c in enumerate(normalized): offsets[i+1]=offsets[i]+len(c)
    data=np.empty(offsets[-1],np.int32)
    for i,c in enumerate(normalized): data[offsets[i]:offsets[i+1]]=c
    return data,offsets,original,np.array(lines,np.int64),deletions


def verify(n,clauses,proof,timeout=None):
    flag=np.zeros(1,np.int8) if timeout is None else timeout
    data,offsets,original,lines,deletions=arrays(n,clauses,proof)
    status,line,checked=kernel(n,data,offsets,original,lines,flag)
    return {'status':{0:'INVALID_OR_INCOMPLETE_PROOF',1:'CHECKED_RUP_UNSAT',2:'UNKNOWN_PROOF_BUDGET'}[status],
            'error_line':int(line),'proof_additions_checked':int(checked),'proof_lines':len(proof),'ignored_deletions':deletions}
