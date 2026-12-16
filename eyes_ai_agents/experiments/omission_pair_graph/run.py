import collections,hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def classify(pairs):
    degree=collections.Counter(v for pair in pairs for v in pair)
    parent={v:v for v in degree}
    def root(v):
        while parent[v]!=v:v=parent[v]
        return v
    for a,b in pairs:parent[root(a)]=root(b)
    components={}
    for v in degree:components.setdefault(root(v),[]).append(v)
    components=sorted(sorted(c) for c in components.values());odd=sorted(v for v,d in degree.items() if d%2)
    return dict(degrees=dict(sorted(degree.items())),components=components,odd=odd,compatible=len(components)==1 and len(odd) in (0,2))

def realize(pairs):
    info=classify(pairs)
    if not info['compatible']:return None
    start=info['odd'][0] if info['odd'] else min(info['degrees'])
    adj={v:[] for v in info['degrees']}
    for i,(a,b) in enumerate(pairs):adj[a].append(i);adj[b].append(i)
    stack=[(start,None)];used=set();vertices=[];edges=[]
    while stack:
        v,_=stack[-1]
        while adj[v] and adj[v][-1] in used:adj[v].pop()
        if adj[v]:
            edge=adj[v].pop();used.add(edge);a,b=pairs[edge];stack.append((b if a==v else a,edge))
        else:
            v,edge=stack.pop();vertices.append(v)
            if edge is not None:edges.append(edge)
    vertices.reverse();edges.reverse()
    assert len(vertices)==len(pairs)+1 and sorted(edges)==list(range(len(pairs)))
    for i,c in enumerate(edges):assert sorted(pairs[c])==sorted(vertices[i:i+2])
    return dict(C=edges,F=vertices[1:],first_lower=vertices[0],key_sha256=sha(dump([edges,vertices[1:],vertices[0]])))

def brute(pairs):
    for order in itertools.permutations(range(len(pairs))):
        for start in sorted(set(pairs[order[0]])):
            current=start
            for c in order:
                a,b=pairs[c]
                if current==a:current=b
                elif current==b:current=a
                else:break
            else:return True
    return False

def fixtures():
    types=list(itertools.combinations_with_replacement(range(3),2));counts=collections.Counter();total=0
    for n in range(1,5):
        for pairs in itertools.product(types,repeat=n):
            info=classify(pairs);assert info['compatible']==brute(pairs)
            witness=realize(pairs);assert (witness is not None)==info['compatible']
            counts['compatible' if info['compatible'] else 'incompatible']+=1;total+=1
    assert total==1554
    special=[([(0,1),(1,2)],True), ([(0,1),(1,2),(2,0)],True), ([(0,0),(1,1)],False), ([(0,1),(0,2),(0,3)],False)]
    for pairs,expected in special:assert classify(pairs)['compatible']==brute(pairs)==expected
    return dict(total=total,counts=dict(counts),special=special)

def physical(rows,witness):
    C=witness['C'];F=witness['F'];decoded=[]
    for row in rows:
        previous=None;out=[]
        for c in row:
            available=C if previous is None else [a for a in C if a!=previous]
            out.append(F[available.index(c)]);previous=c
        decoded.append(out)
    return decoded

def main():
    tiny=fixtures();cb=(ROOT/'data/corpus.json').read_bytes();corpus=json.loads(cb)['full']
    assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,corpus.values()))==1036
    records=[];sources={}
    for family,dirname,keylist in [('N299','polyphonic_viterbi','restarts'),('N300','polyphonic_pair_blocks','sweeps')]:
        path=ROOT/'experiments'/dirname/'result.json';raw=path.read_bytes();source=json.loads(raw);sources[str(path.relative_to(ROOT))]=sha(raw)
        for lang in ('en','fi'):
            size=len(source['sources'][lang]['alphabet'])
            for i,(fit,plant) in enumerate(zip(source['fits'][lang],source['plants'][lang])):
                for j,saved in enumerate(fit[keylist]):
                    flat=saved['key'];assert sha(dump(flat))==saved['key_sha256']
                    records.append(dict(id=f'{family}/{lang}/{i}/{keylist}/{j}',family=family,lang=lang,case=i,kind='fitted',selected=j==fit['selected'],pairs=[flat[t:t+2] for t in range(0,166,2)],input_map_sha256=sha(dump(flat)),alphabet_size=size))
                flat=plant['pairs'];assert sha(dump(flat))==plant['reading_sha256']
                records.append(dict(id=f'{family}/{lang}/{i}/true',family=family,lang=lang,case=i,kind='true',selected=False,pairs=[flat[t:t+2] for t in range(0,166,2)],input_map_sha256=sha(dump(flat)),alphabet_size=size,plant_input_sha256=plant['input_sha256']))
    assert len(records)==104
    for rec in records:
        pairs=rec['pairs'];info=classify(pairs);rec['graph']=info;witness=realize(pairs);rec['witness']=witness
        renamed=[None]*83
        for c,(a,b) in enumerate(pairs):renamed[(17*c+7)%83]=[rec['alphabet_size']-1-a,rec['alphabet_size']-1-b]
        other=classify(renamed);assert other['compatible']==info['compatible'] and len(other['odd'])==len(info['odd']) and sorted(map(len,other['components']))==sorted(map(len,info['components']))
        rec['renamed_input_sha256']=sha(dump([v for pair in renamed for v in pair]))
        if rec['kind']=='true':
            assert witness is not None
            dirname='polyphonic_viterbi' if rec['family']=='N299' else 'polyphonic_pair_blocks'
            source=json.loads((ROOT/'experiments'/dirname/'result.json').read_bytes());plant=source['plants'][rec['lang']][rec['case']]
            decoded=physical(plant['rows'],witness)
            assert list(map(len,decoded))==list(map(len,corpus.values()))
            assert all(ch in pairs[c] for row,out in zip(plant['rows'],decoded) for c,ch in zip(row,out))
            rec['witness_full_decode_sha256']=sha(dump(decoded))
    out=dict(corpus_sha256=sha(cb),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),source_hashes=sources,fixtures=tiny,records=records)
    (P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(fitted=len([r for r in records if r['kind']=='fitted']),fitted_compatible=sum(r['graph']['compatible'] for r in records if r['kind']=='fitted'),selected=sum(r['selected'] for r in records),selected_compatible=sum(r['selected'] and r['graph']['compatible'] for r in records),true_compatible=sum(r['graph']['compatible'] for r in records if r['kind']=='true'),odd_range=[min(len(r['graph']['odd']) for r in records if r['kind']=='fitted'),max(len(r['graph']['odd']) for r in records if r['kind']=='fitted')],tiny_graphs=tiny['total'])))
if __name__=='__main__':main()
