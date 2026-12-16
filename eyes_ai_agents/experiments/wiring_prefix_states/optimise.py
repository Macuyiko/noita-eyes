from prepare import *
from collections import Counter
def match(edges):
    owner={}
    def seek(label,visited):
        for slot in edges[label]:
            if slot in visited:continue
            visited.add(slot)
            if slot not in owner or seek(owner[slot],visited):
                owner[slot]=label
                return True
        return False
    for label in sorted(edges,key=lambda x:len(edges[x])):
        if not seek(label,set()):return None
    return {label:slot for slot,label in owner.items()}
def main():
    chart,pinned,group,M,I=setup()
    ref={v:i for i,v in enumerate(chart)}
    read=[[ref[action(group[I[g]],chart[x])] for x in range(83)] for g in range(576)]
    switches=json.loads((HERE/'switches.json').read_text());ctrl=json.loads((HERE/'control.json').read_text())
    data=json.loads((ROOT/'data/corpus.json').read_text())
    rest=sorted(set(range(83))-set(pinned))
    for tag,rows in [('actual',[data['full'][n] for n in data['names']]),('plant',ctrl['rows'])]:
        rec=[tuple(map(int,line.split())) for line in (HERE/(tag+'.hits')).read_text().splitlines()]
        assert len(set((k,a,b) for k,a,b,n in rec))==len(rec)
        best=84 if tag=='actual' else 38;witness=None;checks=0
        for k,a,b,lower in sorted(rec,key=lambda r:r[-1]):
            if lower>=best:break
            S=switches[k];mode=0 if k<25 else 2 if k<325 else 4
            states={x:set() for x in range(83)}
            for row in rows:
                z=0
                for y in row:
                    states[y].add(z);z=M[z][(a,b)[S[y]]]
            known={read[z][y] for y in pinned for z in states[y]}
            assert len(known)==lower
            extra=sorted(set(range(83))-known)
            # Each candidate byte implies a set of decoded inputs at this label's occurrences.
            routes={y:{v:{read[z][v] for z in states[y]} for v in rest if (chart[v].bit_count()==mode)==bool(S[y])} for y in rest}
            for support in range(lower,min(83,best-1)+1):
                found=False
                for allow in itertools.combinations(extra,support-lower):
                    target=known.union(allow)
                    edges={y:[v for v,used in options.items() if used<=target] for y,options in routes.items()}
                    checks+=1;assignment=match(edges)
                    if assignment is None:continue
                    fitted=[chart[assignment[i]] if i in assignment else chart[i] for i in range(83)]
                    assert len(set(fitted))==83 and [int(v.bit_count()==mode) for v in fitted]==S
                    decoded=[]
                    for row in rows:
                        st=0;word=[]
                        for y in row:
                            word.append(action(group[I[st]],fitted[y]));st=M[st][(a,b)[S[y]]]
                        decoded.append(word)
                    assert len(set(sum(decoded,[])))==support
                    best=support;witness=dict(switch=k,moves=[a,b],chart=fitted,words=decoded);found=True;break
                if found:break
        assert witness is not None
        result=dict(minimum=best,matching_checks=checks,hit_count=len(rec),pinned_support_histogram=dict(Counter(r[-1] for r in rec)),witness=witness)
        (HERE/(tag+'_opt.json')).write_text(json.dumps(result,separators=(',',':')))
        print(tag,best,checks,witness['moves'],flush=True)
if __name__=='__main__':main()
