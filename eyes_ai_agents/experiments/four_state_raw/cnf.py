"""Small necessary availability-domain encoding, no native dependencies."""
from pathlib import Path

def build(rows):
    pairs=sorted({(x,y) for row in rows.values() for x,y in zip(row,row[1:])})
    top=332;clauses=[];witness=[];counters=[]
    def a(s,c):return 1+s*83+c
    for c in range(83):
        clauses.append([a(s,c) for s in range(4)])
        clauses.append([-a(s,c) for s in range(4)])
    for x,y in pairs:
        group=[]
        for s in range(4):
            top+=1;b=top;group.append(b)
            clauses.extend([[-b,a(s,y)],[-b,-a(s,x)]])
        clauses.append(group);witness.append(group)
    # One-sided unary threshold propagation. A true count>=38 forces terminal38.
    # Conversely the exact count thresholds extend every valid availability set.
    for s in range(4):
        table=[]
        for i in range(84):
            row=list(range(top+1,top+39));top+=38;table.append(row)
        clauses.extend([[-v] for v in table[0]])
        for i in range(1,84):
            x=a(s,i-1)
            for j in range(38):
                clauses.append([-table[i-1][j],table[i][j]])
                clauses.append([-x,table[i][j]] if j==0 else [-x,-table[i-1][j-1],table[i][j]])
        clauses.append([-table[83][37]]);counters.append(table)
    return dict(top=top,clauses=clauses,pairs=pairs,witness=witness,counters=counters)

def dimacs(m):
    return f"p cnf {m['top']} {len(m['clauses'])}\n"+''.join(' '.join(map(str,c))+' 0\n' for c in m['clauses'])

def assignment(m,read):
    vals={1+s*83+c:c in read[s] for s in range(4) for c in range(83)}
    for (x,y),group in zip(m['pairs'],m['witness']):
        for s,b in enumerate(group):vals[b]=y in read[s] and x not in read[s]
    for s,table in enumerate(m['counters']):
        for i,row in enumerate(table):
            count=sum(c in read[s] for c in range(i))
            for j,b in enumerate(row):vals[b]=count>=j+1
    assert len(vals)==m['top']
    return vals
