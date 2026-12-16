from collections import defaultdict,deque
import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def code(t,N):return (t[0]*N+t[1])*N+t[2]
def decode(v,N):return v//(N*N),v//N%N,v%N
def search(maps,N):
    graph=defaultdict(list);edges=0;started=time.monotonic()
    for g,m in enumerate(maps,1):
        for triple in itertools.permutations(sorted(m),3):
            x=code(triple,N);y=code(tuple(m[a] for a in triple),N)
            graph[x].append((y,g));graph[y].append((x,-g));edges+=1
    seen=set();components=0;largest=0
    for root in sorted(graph):
        if root in seen:continue
        components+=1;seen.add(root);queue=deque([root]);parent={root:None};pairs={};size=0
        while queue:
            x=queue.popleft();size+=1;a,b,c=decode(x,N);key=(a,b)
            if key in pairs:
                old=pairs[key];aa,bb,d=decode(old,N)
                if d!=c:
                    def root_path(v):
                        path=[]
                        while parent[v] is not None:
                            previous,g=parent[v];path.append(g);v=previous
                        return list(reversed(path))
                    left=root_path(old);right=root_path(x);i=0
                    while i<min(len(left),len(right)) and left[i]==right[i]:i+=1
                    word=[-g for g in reversed(left[i:])]+right[i:]
                    return dict(status='EXCLUDED',vertices=len(graph),directed_generator_edges=edges,components_entered=components,
                        certificate=dict(start=list(decode(old,N)),end=list(decode(x,N)),word=word),seconds=time.monotonic()-started)
            pairs[key]=x
            for y,g in graph[x]:
                if y not in seen:seen.add(y);parent[y]=(x,g);queue.append(y)
        largest=max(largest,size)
    return dict(status='NO_OBSERVED_PATH_CERTIFICATE',vertices=len(graph),directed_generator_edges=edges,
                components=components,largest_component=largest,certificate=None,seconds=time.monotonic()-started)
def main():
    source=json.loads((HERE/'result.json').read_bytes());maps=[{int(x):y for x,y in m.items()} for m in source['maps']]
    actual=search(maps,83);pair=search(maps[:2],83);assert pair['certificate'] is None
    print('actual',json.dumps(actual),flush=True);controls=[]
    for c in source['controls']:
        good=[{int(x):y for x,y in m.items()} for m in c['maps']];result=search(good,c['p']);assert result['certificate'] is None
        entry=dict(kind=c['kind'],p=c['p'],positive=result)
        if 'negative_maps' in c:
            bad=[{int(x):y for x,y in m.items()} for m in c['negative_maps']];entry['negative']=search(bad,c['p']);assert entry['negative']['certificate']
        controls.append(entry)
    out=dict(hashes={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in ['result.json','TUPLE_PLAN.md','tuples.py']},actual=actual,pair=pair,controls=controls)
    (HERE/'tuple_result.json').write_text(json.dumps(out,indent=2)+'\n');print('FINISHED',flush=True)
if __name__=='__main__':main()
