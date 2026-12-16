from experiment import *
def main():
    tasks=[];info={}
    specs=[('H2',ROWS,[REL[0]],0),('both',ROWS,REL,0),('fringe16',ROWS,REL,16),('fringe26',ROWS,REL,26)]
    for tag,rows,rels,fringe in specs:
        names=list(dict.fromkeys(n for r in rels for n in [r[0],r[2]]))
        bounds={n:(0,len(rows[n])) for n in names}
        if fringe:
            for p in names:
                windows=[(s,s+r[4]) for r in rels for n,s in [(r[0],r[1]),(r[2],r[3])] if n==p]
                bounds[p]=(max(0,min(a for a,b in windows)-fringe),min(len(rows[p]),max(b for a,b in windows)+fringe))
        for j in range(24):
            gs=json.loads((SOURCE/('packing%d.json'%[4,5,6][j%3])).read_bytes())
            s=100400+len(tasks);tasks.append(make(rows,bounds,rels,gs,s,250000));info[s]=(tag,rows,bounds,rels,gs)
    scores={};fits={}
    for s,e,*pairs in run(tasks,'extended'):
        tag,rows,bounds,rels,gs=info[s];scores.setdefault(tag,[]).append(e)
        if not e and tag not in fits:fits[tag]=witness(rows,bounds,rels,gs,pairs)
    (HERE/'extended.json').write_text(json.dumps(dict(scores=scores,fits=fits),indent=2))
    print({t:min(es) for t,es in scores.items()})
if __name__=='__main__':main()
