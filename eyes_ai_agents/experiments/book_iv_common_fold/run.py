import csv,gzip,hashlib,io,itertools,json,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.book_iv_swap_prefix.run import normalize,transport
from engine import graph,analyze,digest
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tiny_case(n,gs):
    plain={'A':'ababa','B':'bbaab','C':'aabba'};raw={};u=0
    for index,(name,text) in enumerate(plain.items()):
        deck=list(range(n));deck[0],deck[index]=deck[index],deck[0];out=[index]
        for c in text:deck=[deck[i] for i in gs[ord(c)-97]];out.append(deck[0])
        raw[name]=out
    return plain,transport(raw,u)
def pointmap(g,perms):
    points=[0]*len(g['ancestry'])
    for at,pair in enumerate(g['ancestry']):
        if pair is not None:parent,label=pair;points[at]=perms[g['alphabet'][label-1]][points[parent]]
    return points
def main():
    priorpath=ROOT/'experiments/book_iv_swap_prefix/result.json';assert sha(priorpath)=='b1c3a68cda8fffeaeb35533eaf279d163c100b4790a8bad3186371468846154a';prior=json.loads(priorpath.read_text());tiny=[]
    for n in [3,4]:
        for gs in itertools.product(list(itertools.permutations(range(n))),repeat=2):
            plain,raw=tiny_case(n,gs);g=graph(plain,raw,0);points=pointmap(g,dict(zip('ab',gs)));got=analyze(plain,raw,0,False);assert got['status']=='NO_FORCED_CONTRADICTION';colors={}
            for node,root in enumerate(got['roots']):assert root not in colors or colors[root]==points[node];colors[root]=points[node]
            if gs[0][0]!=gs[1][0]:assert analyze(plain,raw,0,True)['status']=='NO_FORCED_CONTRADICTION'
            tiny.append({'n':n,'permutations':gs,'vertices':got['initial_vertices'],'folded_vertices':got['folded_vertices'],'input_sha256':digest([plain,raw])})
    negative=analyze({'A':'a','B':'a'},{'A':[1],'B':[2]},0);assert negative['status']=='REJECT_OBSERVATION_IDENTITY'
    plants=[]
    for old in prior['plants']:
        plain=old['plaintext'];u=old['deck'][0];raw=transport(old['raw'],u);g=graph(plain,raw,u);got=analyze(plain,raw,u);assert got['status']=='NO_FORCED_CONTRADICTION';points=pointmap(g,old['permutations']);assert all(old['deck'][points[node]]==label for node,label in g['observations']);colors={}
        for node,root in enumerate(got['roots']):assert root not in colors or colors[root]==points[node];colors[root]=points[node]
        plants.append({'seed':old['seed'],'source_key_sha256':old['key_sha256'],'result':got})
    full=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036;source=ROOT/'experiments/book_source/resources/common.csv';reader=csv.reader(io.StringIO(source.read_text(encoding='utf-8-sig'),newline=''));header=next(reader);col=header.index('en');fields={row[0]:row[col] for row in reader if row and ('book' in row[0].lower() or 'tablet' in row[0].lower())};assert len(fields)==63
    deps=[ROOT/'data/corpus.json',source,priorpath,ROOT/'experiments/book_iv_swap_prefix/run.py',ROOT/'experiments/book_passage_prefix/run.py',P/'PLAN.md',P/'engine.py',Path(__file__)]
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'tiny':tiny,'negative':negative,'plants':plants,'cases':[]}
    def save():
        raw=json.dumps(r,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode();(P/'result.json.gz').write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
    save()
    for mode,profile in prior['profiles'].items():
        pool={key:normalize(text,mode) for key,text in fields.items()};assert digest(pool)==profile['pool_sha256']
        for u,key in enumerate(prior['head_geometry']):
            old=profile['answers'][key]
            if old['status']!='PREFIX_RELAXATION_WITNESS':continue
            quote={name:pool[k][start:start+len(full[name])-1] for name,(k,start) in old['witness'].items()};raw=transport(full,u);got=analyze(quote,raw,u);r['cases'].append({'profile':mode,'u':u,'witness':old['witness'],'passages':quote,'input_sha256':digest([quote,raw,u]),'result':got});save();print(mode,u,got['status'],got.get('initial_vertices'),len(got.get('merges',[])),flush=True)
    assert len(r['cases'])==11;controls=[]
    for i in range(16):
        rename=list(range(83));random.Random(350100+i).shuffle(rename);changed={name:[rename[v] for v in row] for name,row in full.items()};keys=[]
        for case in r['cases']:
            a=graph(case['passages'],transport(full,case['u']),case['u']);b=graph(case['passages'],transport(changed,rename[case['u']]),rename[case['u']]);assert a['edges']==b['edges'] and a['ancestry']==b['ancestry'] and b['observations']==[[node,rename[label]] for node,label in a['observations']];keys.append(digest(b))
        controls.append({'seed':350100+i,'rename':rename,'input_sha256':digest(changed),'graph_sha256':keys})
    r['controls']=controls;r['terminal']=True;save();print('COMPLETE',len(r['cases']),flush=True)
if __name__=='__main__':main()
