import csv,gzip,hashlib,html,io,itertools,json,random,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
def build(plain,raw,u):
    alphabet=sorted(set(''.join(plain.values())));ids={c:i+1 for i,c in enumerate(alphabet)};children=[{}];ancestry=[None];edges=[];observations=[[0,u]];coordinates=[['ROOT',0]]
    for name,text in plain.items():
        assert len(text)==len(raw[name])
        for stop in range(1,len(text)+1):
            at=0
            for c in text[0:stop][::-1]:
                label=ids[c]
                if label not in children[at]:
                    child=len(children);children.append({});ancestry.append([at,label]);children[at][label]=child;edges.append([at,label,child]);edges.append([child,-label,at])
                at=children[at][label]
            observations.append([at,raw[name][stop-1]]);coordinates.append([name,stop])
    return {'alphabet':alphabet,'edges':edges,'ancestry':ancestry,'observations':observations,'observation_coordinates':coordinates,'heads':{c:children[0][ids[c]] for c in alphabet}}
def verify(g,result,points=None,distinct=True):
    assert result['initial_vertices']==len(g['ancestry']) and result['edges']==len(g['edges']) and result['graph_sha256']==digest(g);n=len(g['ancestry']);parent=list(range(n));obs=g['observations'];edges=g['edges']
    def root(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    def reason(pair):
        kind,i,j=pair
        if kind==0:assert obs[i][1]==obs[j][1];return obs[i][0],obs[j][0]
        assert kind==1 and edges[i][1]==edges[j][1] and root(edges[i][0])==root(edges[j][0]);return edges[i][2],edges[j][2]
    for pair in result['merges']:
        a,b=reason(pair);a,b=root(a),root(b);assert a!=b
        if points is not None:assert points[a]==points[b]
        parent[max(a,b)]=min(a,b)
    status=result['status']
    if status=='REJECT_OBSERVATION_IDENTITY':
        assert not result['merges'];a,b=result['conflict']['observations'];assert obs[a][0]==obs[b][0] and obs[a][1]!=obs[b][1]
    elif status=='REJECT_ORDINARY_ASSIGNMENT':
        a,b=reason(result['conflict']['reason']);x,y=result['conflict']['observations'];assert obs[x][1]!=obs[y][1] and {root(a),root(b)}=={root(obs[x][0]),root(obs[y][0])}
    else:
        actual=[root(i) for i in range(n)];forward={};backward={}
        for a,b in zip(actual,result['roots']):assert forward.get(a,b)==b and backward.get(b,a)==a;forward[a]=b;backward[b]=a
        labels={};reps={}
        for node,label in obs:
            a=root(node);assert labels.get(a,label)==label and reps.get(label,a)==a;labels[a]=label;reps[label]=a
        transitions={}
        for a,label,b in edges:
            key=root(a),label;assert transitions.get(key,root(b))==root(b);transitions[key]=root(b)
        if status=='REJECT_DISTINCT_HEAD_ASSIGNMENT':
            a,b=result['conflict']['letters'];assert a!=b and root(g['heads'][a])==root(g['heads'][b])
        else:
            assert status=='NO_FORCED_CONTRADICTION' and result['folded_vertices']==len(set(actual))
            if distinct:assert len({root(v) for v in g['heads'].values()})==len(g['heads'])
        if points is not None:
            color={}
            for node,a in enumerate(actual):assert color.get(a,points[node])==points[node];color[a]=points[node]
    return len(result['merges'])
def undo(full,u):
    out={}
    for name,row in full.items():
        q=list(range(83));q[u],q[row[0]]=q[row[0]],q[u];out[name]=[q[v] for v in row[1:]]
    return out
def points(g,perms):
    result=[0]*len(g['ancestry'])
    for i,entry in enumerate(g['ancestry']):
        if entry is not None:a,label=entry;result[i]=perms[g['alphabet'][label-1]][result[a]]
    return result
def norm(text,mode):
    s=html.unescape(unicodedata.normalize('NFC',text).lower())
    for a,b in [('\\n','\n'),('\\r','\r'),('\\t','\t')]:s=s.replace(a,b)
    s=re.sub('<[^>]*>','',s)
    if mode=='letters':return ''.join(c for c in s if 'a'<=c<='z')
    if mode=='space':return ' '.join(re.sub('[^a-z]',' ',s).split())
    return ' '.join(s.split())
def main():
    rawbytes=gzip.decompress((P/'result.json.gz').read_bytes());r=json.loads(rawbytes);assert r['terminal']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    priorpath=ROOT/'experiments/book_iv_swap_prefix/result.json';assert sha(priorpath)=='b1c3a68cda8fffeaeb35533eaf279d163c100b4790a8bad3186371468846154a';prior=json.loads(priorpath.read_text());tiny=0
    for record in r['tiny']:
        n=record['n'];gs=record['permutations'];plain={'A':'ababa','B':'bbaab','C':'aabba'};raw={}
        for name,text in plain.items():
            row=[]
            for stop in range(1,len(text)+1):
                x=0
                for c in reversed(text[:stop]):x=gs[ord(c)-97][x]
                row.append(x)
            raw[name]=row
        assert digest([plain,raw])==record['input_sha256'];g=build(plain,raw,0);assert len(g['ancestry'])==record['vertices'];coords=points(g,dict(zip('ab',gs)));assert all(coords[v]==label for v,label in g['observations']);parent=list(range(len(coords)))
        def find(a):
            while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
            return a
        def merge(a,b):
            a,b=find(a),find(b)
            if a==b:return False
            assert coords[a]==coords[b];parent[max(a,b)]=min(a,b);return True
        representatives={}
        for node,label in g['observations']:
            if label in representatives:merge(node,representatives[label])
            else:representatives[label]=node
        while True:
            changed=False;seen={}
            for a,label,b in g['edges']:
                key=find(a),label
                if key in seen:changed=merge(b,seen[key]) or changed
                else:seen[key]=b
            if not changed:break
        assert len({find(v) for v in range(len(coords))})==record['folded_vertices'];tiny+=1
    assert tiny==612;neg=build({'A':'a','B':'a'},{'A':[1],'B':[2]},0);verify(neg,r['negative'])
    merges=0;plantvertices=[]
    for old,plant in zip(prior['plants'],r['plants']):
        u=old['deck'][0];g=build(old['plaintext'],undo(old['raw'],u),u);coords=points(g,old['permutations']);assert old['seed']==plant['seed'] and old['key_sha256']==plant['source_key_sha256'];assert all(old['deck'][coords[node]]==label for node,label in g['observations']);assert plant['result']['status']=='NO_FORCED_CONTRADICTION';merges+=verify(g,plant['result'],coords);plantvertices.append(plant['result']['folded_vertices'])
    full=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036;source=ROOT/'experiments/book_source/resources/common.csv';stream=io.StringIO(source.read_text(encoding='utf-8-sig'),newline='');header=next(csv.reader(stream));keycol='__key__';reader=csv.DictReader(stream,fieldnames=[keycol]+header[1:]);fields={row[keycol]:row['en'] for row in reader if row[keycol] and ('book' in row[keycol].lower() or 'tablet' in row[keycol].lower())};assert len(fields)==63;graphs=[];orders=[];expected=[]
    for mode,profile in prior['profiles'].items():
        for u,key in enumerate(prior['head_geometry']):
            if profile['answers'][key]['status']=='PREFIX_RELAXATION_WITNESS':expected.append((mode,u))
    assert [(c['profile'],c['u']) for c in r['cases']]==expected and len(expected)==11
    for case in r['cases']:
        mode=case['profile'];u=case['u'];pool={key:norm(text,mode) for key,text in fields.items()};assert digest(pool)==prior['profiles'][mode]['pool_sha256'];witness=prior['profiles'][mode]['answers'][prior['head_geometry'][u]]['witness'];assert witness==case['witness'];plain={name:pool[key][start:start+len(full[name])-1] for name,(key,start) in witness.items()};assert plain==case['passages'];raw=undo(full,u);assert digest([plain,raw,u])==case['input_sha256'];g=build(plain,raw,u);graphs.append(g);orders.append(list(plain));assert case['result']['status']=='REJECT_ORDINARY_ASSIGNMENT';merges+=verify(g,case['result'])
    for i,control in enumerate(r['controls']):
        rename=list(range(83));random.Random(350100+i).shuffle(rename);assert rename==control['rename'];changed={name:[rename[v] for v in row] for name,row in full.items()};assert digest(changed)==control['input_sha256']
        for case,g,h in zip(r['cases'],graphs,control['graph_sha256']):
            raw=undo(changed,rename[case['u']]);obs=[]
            for (node,label),(name,length) in zip(g['observations'],g['observation_coordinates']):
                wanted=rename[case['u']] if name=='ROOT' else raw[name][length-1];assert wanted==rename[label];obs.append([node,wanted])
            changedgraph=dict(g,observations=obs);assert digest(changedgraph)==h;verify(changedgraph,dict(case['result'],graph_sha256=h))
    out={'status':'PASS','compressed_result_sha256':sha(P/'result.json.gz'),'uncompressed_result_sha256':hashlib.sha256(rawbytes).hexdigest(),'checker_sha256':sha(Path(__file__)),'tiny_actions':tiny,'physical_key_cases':8,'physical_folded_vertices':plantvertices,'frozen_assignments_rejected':11,'verified_merge_reasons':merges,'case_graph_panel_orders':orders,'scope':'Independent trie rebuilding/word-direction physical maps/naive tiny closure/every stored union reason/collision or complete closure/source-normalizer/witness/frame/16rename/hash checks. Eleven fixed assignments only; no global source exclusion or83point quotient/key recovery.'};(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='case_graph_panel_orders'},indent=2))
if __name__=='__main__':main()
