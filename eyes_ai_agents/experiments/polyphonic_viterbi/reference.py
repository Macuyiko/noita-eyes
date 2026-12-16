"""Separate Python DP and scalar score; no native engine import."""
import math
def decode(rows,key,quad,size,probs):
    outputs=[];markov=0.
    for row in rows:
        if len(row)<3:outputs.append([key[2*c] for c in row]);continue
        states={tuple((s>>i)&1 for i in (2,1,0)):(0.,list(tuple((s>>i)&1 for i in (2,1,0)))) for s in range(8)}
        for t in range(3,len(row)):
            nxt={}
            for state in sorted(states):
                score,path=states[state]
                first3=[key[2*row[t-3+j]+state[j]] for j in range(3)]
                prefix=(first3[0]*size+first3[1])*size+first3[2]
                for choice in (0,1):
                    value=score+float(quad[prefix*size+key[2*row[t]+choice]])
                    dest=state[1:]+(choice,)
                    if dest not in nxt or value>nxt[dest][0]:nxt[dest]=(value,path+[choice])
            states=nxt
        selected=min(states,key=lambda s:(-states[s][0],s))
        score,path=states[selected];markov+=score
        outputs.append([int(key[2*c+bit]) for c,bit in zip(row,path)])
    counts=[0]*size
    for row in outputs:
        for c in row:counts[c]+=1
    n=sum(counts);prior=-sum(c*math.log(c/(n*float(probs[i]))) for i,c in enumerate(counts) if c)
    return dict(total=markov+prior,markov=markov,prior=prior,decoded=outputs)
