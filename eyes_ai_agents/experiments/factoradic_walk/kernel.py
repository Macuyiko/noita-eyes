"""Small finite group mechanics, no plaintext fitting."""
import itertools

P=list(itertools.permutations(range(6)))[:120]
INDEX={p:i for i,p in enumerate(P)}
MUL=[[INDEX[tuple(a[b[i]] for i in range(6))] for b in P] for a in P]
INV=[INDEX[tuple(p.index(i) for i in range(6))] for p in P]
def cycles(p):
    seen=set();lengths=[]
    for i in range(len(p)):
        if i in seen:continue
        j=i;length=0
        while j not in seen:seen.add(j);length+=1;j=p[j]
        lengths.append(length)
    return sorted(lengths)
TYPES=[cycles(p) for p in P]
assert MUL[80][80]==0
COSETS=sorted({tuple(sorted([i,MUL[80][i]])) for i in range(120)})
CLASS={v:j for j,coset in enumerate(COSETS) for v in coset}
assert len(COSETS)==60 and len(CLASS)==120

def transform(rows):
    R=[];L=[]
    for row in rows:
        R.append([MUL[INV[a]][b] for a,b in zip(row,row[1:])])
        L.append([MUL[b][INV[a]] for a,b in zip(row,row[1:])])
    return R,L

def analyze(rows):
    R,L=transform(rows);result={}
    for name,words in [('R',R),('L',L)]:
        first={};prefix=set();whole=set();cert=[];suffix=0
        for i,(row,ops) in enumerate(zip(rows,words)):
            cut=len(row)-10
            for t,op in enumerate(ops,1):
                if t<cut:
                    prefix.add(op)
                    if t>=2 and op not in first:first[op]=dict(panel=i,previous=t-1,current=t,operator=op)
                whole.add(op)
        for op,witness in first.items():
            if len(cert)<31:cert.append(witness)
        for row,ops in zip(rows,words):suffix+=sum(op in prefix for t,op in enumerate(ops,1) if t>=len(row)-10)
        result[name]=dict(prefix_support=sorted(prefix),internal_prefix_support=sorted(first),full_support=sorted(whole),first31_internal=cert,
            frozen_suffix_membership=suffix,suffix_total=90,operator_streams=words)
    change=[]
    for i,row in enumerate(rows):
        witness=next((dict(panel=i,previous=t-1,current=t,before=row[t-1],after=row[t],before_type=TYPES[row[t-1]],after_type=TYPES[row[t]]) for t in range(2,len(row)-10) if TYPES[row[t-1]]!=TYPES[row[t]]),None)
        if witness:change.append(witness)
    quotient=[[CLASS[v] for v in ops] for ops in R]
    return dict(R=result['R'],L=result['L'],C_cycle_changes=change,H2_right_coset_streams=quotient,H2_prefix_support=sorted({v for row,full in zip(quotient,rows) for v in row[:len(full)-11]}),
                H2_full_support=sorted({v for row in quotient for v in row}))
