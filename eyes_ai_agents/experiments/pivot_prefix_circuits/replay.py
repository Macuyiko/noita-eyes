import itertools


def check(rows,chart,windows,n=13):
    pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
    words=[];errors=[];valid=[];histories=[]
    for p,row in enumerate(rows):
        state=list(range(n));word=[];history=[state[:]];bad=False
        for t,c in enumerate(row):
            slot=chart[c]
            if slot>=len(pairs):word.append(('aux',c));history.append(state[:]);continue
            a,b=pairs[slot];i,j=sorted((state.index(a),state.index(b)))
            if i==0:
                errors.append(dict(kind='prefix',panel=p,end=t,labels=sorted(set(row[:t+1]))));bad=True;break
            word.append((i,j));state[0],state[i],state[j]=state[i],state[j],state[0];history.append(state[:])
        words.append(word);valid.append(not bad);histories.append(history)
    for k,(a,s,b,t,l) in enumerate(windows):
        if not valid[a] or not valid[b]:continue
        for offset in range(l):
            if words[a][s+offset]!=words[b][t+offset]:
                labels=sorted(set(rows[a][:s+offset+1])|set(rows[b][:t+offset+1]))
                errors.append(dict(kind='word',window=k,offset=offset,labels=labels));break
    return dict(words=words,errors=errors,histories=histories,valid=valid)


def local_errors(rows,chart,n=13):
    pairs=list(itertools.combinations(range(n),2));errors=[]
    for p,row in enumerate(rows):
        ev=[(t,c,pairs[chart[c]]) for t,c in enumerate(row) if chart[c]<len(pairs)]
        last={}
        for j,(t,c,pair) in enumerate(ev):
            if j and ev[j-1][1]==c:
                i=ev[j-1][0];aux=sorted(set(row[i:t+1])-{c})
                errors.append(dict(kind='double',panel=p,start=i,end=t,eye=c,auxiliary=aux));break
            if c in last and j+1<len(ev):
                first=last[c];common=set(pair)
                for k in range(first+1,j+2):common.intersection_update(ev[k][2])
                if common:
                    start,end=ev[first][0],ev[j+1][0];normal=sorted({e[1] for e in ev[first:j+2]})
                    auxiliary=sorted(set(row[start:end+1])-set(normal))
                    errors.append(dict(kind='star',panel=p,start=start,end=end,
                                       card=min(common),normal=normal,auxiliary=auxiliary));break
            last[c]=j
    return errors


def cuts(m,chart,rows,windows):
    outcome=check(rows,chart,windows,m['n']);proofs=[]
    for error in local_errors(rows,chart,m['n']):
        if error['kind']=='double':clause=[-m['normal'][error['eye']]]+[m['normal'][c] for c in error['auxiliary']]
        else:clause=[-m['bits'][c][error['card']] for c in error['normal']]+[m['normal'][c] for c in error['auxiliary']]
        proofs.append(dict(proof=error,clause=clause))
    for error in outcome['errors']:
        clause=[-m['q'][c][chart[c]] for c in error['labels']]
        proofs.append(dict(proof=error,clause=clause))
    return outcome,proofs
