import collections,hashlib,json,time
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
def graph(plain,raw,u):
    alphabet=sorted(set(''.join(plain.values())));ids={c:i+1 for i,c in enumerate(alphabet)};trie={};edges=[];ancestry=[None];obs=[[0,u]];coordinates=[['ROOT',0]];begin=time.monotonic()
    for name,text in plain.items():
        assert len(text)==len(raw[name])
        for length in range(1,len(text)+1):
            if time.monotonic()-begin>60:raise TimeoutError('BUILD_TIME')
            at=0
            for c in reversed(text[:length]):
                label=ids[c]
                if (at,label) not in trie:
                    child=len(ancestry)
                    if child>=100000:raise TimeoutError('VERTICES')
                    ancestry.append([at,label]);trie[at,label]=child;edges.extend([[at,label,child],[child,-label,at]])
                at=trie[at,label]
            obs.append([at,raw[name][length-1]]);coordinates.append([name,length])
    return {'alphabet':alphabet,'edges':edges,'ancestry':ancestry,'observations':obs,'observation_coordinates':coordinates,'heads':{c:trie[0,ids[c]] for c in alphabet}}
def fold(g,distinct=True):
    edges=g['edges'];obs=g['observations'];n=len(g['ancestry']);parent=list(range(n));size=[1]*n;markers=[None]*n;out=[{} for _ in range(n)];events=collections.deque();proof=[];processed=0;begin=time.monotonic()
    for i,(a,label,b) in enumerate(edges):assert label not in out[a];out[a][label]=i
    def root(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    representatives={}
    for i,(node,label) in enumerate(obs):
        if markers[node] is not None and obs[markers[node]][1]!=label:return {'status':'REJECT_OBSERVATION_IDENTITY','merges':[],'conflict':{'observations':[markers[node],i]},'processed':0}
        if markers[node] is None:markers[node]=i
        if label in representatives:events.append([0,representatives[label],i])
        else:representatives[label]=i
    while events:
        if processed>=1000000 or processed%1024==0 and time.monotonic()-begin>60:return {'status':'UNKNOWN_FOLD_BUDGET','merges':proof,'processed':processed}
        reason=events.popleft();processed+=1;kind,i,j=reason
        if kind==0:a,b=obs[i][0],obs[j][0]
        else:a,b=edges[i][2],edges[j][2]
        a,b=root(a),root(b)
        if a==b:continue
        if markers[a] is not None and markers[b] is not None and obs[markers[a]][1]!=obs[markers[b]][1]:return {'status':'REJECT_ORDINARY_ASSIGNMENT','merges':proof,'processed':processed,'conflict':{'reason':reason,'observations':[markers[a],markers[b]]}}
        proof.append(reason)
        if size[a]<size[b] or size[a]==size[b] and a>b:a,b=b,a
        parent[b]=a;size[a]+=size[b]
        if markers[a] is None:markers[a]=markers[b]
        for label,oldedge in out[b].items():
            if label in out[a]:events.append([1,out[a][label],oldedge])
            else:out[a][label]=oldedge
        out[b].clear()
    roots=[root(i) for i in range(n)]
    if distinct:
        seen={}
        for c,node in g['heads'].items():
            component=roots[node]
            if component in seen:return {'status':'REJECT_DISTINCT_HEAD_ASSIGNMENT','merges':proof,'processed':processed,'conflict':{'letters':[seen[component],c]},'roots':roots}
            seen[component]=c
    return {'status':'NO_FORCED_CONTRADICTION','merges':proof,'processed':processed,'roots':roots,'folded_vertices':len(set(roots))}
def analyze(plain,raw,u,distinct=True):
    try:g=graph(plain,raw,u)
    except TimeoutError as e:return {'status':'UNKNOWN_'+str(e)}
    result=fold(g,distinct);result.update(initial_vertices=len(g['ancestry']),edges=len(g['edges']),graph_sha256=digest(g));return result
