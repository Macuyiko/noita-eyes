"""Independent formula-indexed regeneration of the physical Boolean model."""
import importlib.util
import itertools
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
PREVIOUS=ROOT/'experiments/triple_action_cnf'
sys.path.insert(0,str(PREVIOUS))
spec=importlib.util.spec_from_file_location('independent_triple_geometry',PREVIOUS/'proof_audit.py')
geometry=importlib.util.module_from_spec(spec);spec.loader.exec_module(geometry)


def paths(rows,n,windows):
    count=len(list(itertools.combinations(range(n),3)));edges={}
    for panel,row in rows.items():
        board=[-1]+list(range(count-1));hole=0;out=[]
        for c in row:
            destination=board.index(c);out.append((hole,destination));board[hole],board[destination]=board[destination],board[hole];hole=destination
        edges[panel]=out
    maps=[]
    for a,s,e,b,t in windows:
        pairs=[(x,y) for k in range(e-s) for x,y in zip(edges[a][s+k],edges[b][t+k])];m=dict(pairs)
        assert all(m[x]==y for x,y in pairs) and len(set(m.values()))==len(m);maps.append(m)
    return edges,maps


def build(rows,last,n,windows,fixed=None,head=None,legal=True):
    edges,maps=paths(rows,n,windows);top,clauses,counters=geometry.regenerate(n,maps,last,fixed)
    count=len(list(itertools.combinations(range(n),3)))
    bit=lambda token,c:1+count*count+token*n+c
    gen=lambda j,a,b:1+count*count+count*n+j*n*n+a*n+b
    positions=[[top+1+c*n+i for i in range(n)] for c in range(n)];top+=n*n
    def one(row):
        nonlocal top
        clauses.append(row[:]);previous=None
        for i,x in enumerate(row[:-1]):
            top+=1;now=top;counters.append((now,row[:i+1]));clauses.append([-x,now])
            if previous is not None:clauses.extend([[-previous,now],[-x,-previous]])
            previous=now
        if previous is not None:clauses.append([-row[-1],-previous])
    for row in positions:one(row)
    for i in range(n):one([positions[c][i] for c in range(n)])
    for c in range(n):
        for i in range(n):
            if (c<3)!=(i<3):clauses.append([-positions[c][i]])
    if head is not None:
        for i,c in enumerate(head):clauses.append([positions[c][i]])
    pairs=list(itertools.combinations(range(n),2));initial=[]
    for a,b in pairs:
        top+=1;r=top;initial.append(r)
        if a<3<=b:clauses.append([r])
        else:
            domain=range(3) if a<3 else range(3,n)
            for i in domain:
                for j in domain:
                    if i!=j:clauses.append([-positions[a][i],-positions[b][j],r if i<j else -r])
    states={};witnesses={};width=len(pairs)
    for panel,row in rows.items():
        history=[initial];changes=[]
        for u,v in edges[panel]:
            previous=history[-1];after=[top+1+k*(2 if legal else 1) for k in range(width)]
            ws=[r+1 for r in after] if legal else [];top+=width*(2 if legal else 1)
            for k,(a,b) in enumerate(pairs):
                A,B=bit(v,a),bit(v,b);old,new=previous[k],after[k]
                clauses.extend([[-A,B,new],[A,-B,-new],[A,B,-old,new],[A,B,old,-new],[-A,-B,-old,new],[-A,-B,old,-new]])
                if legal:
                    w=ws[k];X,Y=bit(u,a),bit(u,b)
                    clauses.extend([[-w,-X,Y],[-w,X,-Y],[-w,old,new],[-w,-old,-new]])
            if legal:clauses.append(ws)
            history.append(after);changes.append(ws)
        states[panel]=history;witnesses[panel]=changes
    indices={p:i for i,p in enumerate(pairs)}
    def relation(state,a,b):return state[indices[a,b]] if a<b else -state[indices[b,a]]
    for j,(a,s,e,b,t) in enumerate(windows):
        left,right=states[a][s],states[b][t]
        for k,(x,y) in enumerate(pairs):
            if j==len(windows)-1:
                image=relation(right,last[x],last[y]);clauses.extend([[-left[k],image],[left[k],-image]])
            else:
                for c,d in itertools.permutations(range(n),2):
                    image=relation(right,c,d)
                    clauses.extend([[-gen(j,x,c),-gen(j,y,d),-left[k],image],[-gen(j,x,c),-gen(j,y,d),left[k],-image]])
    return {'top':top,'clauses':clauses,'counters':counters,'positions':positions,'initial':initial,'pairs':pairs,
            'states':states,'witnesses':witnesses,'edges':edges,'maps':maps,'n':n,'legal':legal}


def dimacs(m):return ('p cnf '+str(m['top'])+' '+str(len(m['clauses']))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in m['clauses'])).encode()


def assignment(m,chart,actions,head,words):
    n=m['n'];masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)];count=len(masks);true=set()
    for x,mask in enumerate(chart):
        true.add(1+x*count+masks.index(mask))
        for c in range(n):
            if mask>>c&1:true.add(1+count*count+x*n+c)
    for j,p in enumerate(actions[:-1]):
        for a,b in enumerate(p):true.add(1+count*count+count*n+j*n*n+a*n+b)
    for i,c in enumerate(head):true.add(m['positions'][c][i])
    positions={c:i for i,c in enumerate(head)}
    for r,(a,b) in zip(m['initial'],m['pairs']):
        if positions[a]<positions[b]:true.add(r)
    for panel,word in words.items():
        current=list(head)
        for t,p in enumerate(word):
            oldpos={c:i for i,c in enumerate(current)};oldblank=set(current[:3])
            current=[current[i] for i in list(p)+[i for i in range(n) if i not in p]];newpos={c:i for i,c in enumerate(current)}
            for k,(a,b) in enumerate(m['pairs']):
                if newpos[a]<newpos[b]:true.add(m['states'][panel][t+1][k])
                if m['legal'] and (a in oldblank)==(b in oldblank) and (oldpos[a]<oldpos[b])!=(newpos[a]<newpos[b]):true.add(m['witnesses'][panel][t][k])
    for r,prefix in m['counters']:
        if any(x in true for x in prefix):true.add(r)
    return [i if i in true else -i for i in range(1,m['top']+1)]
