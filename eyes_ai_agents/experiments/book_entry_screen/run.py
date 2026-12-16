import csv,gzip,hashlib,io,json,random,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'experiments/book_iv_common_fold'));sys.path.insert(0,str(ROOT))
from experiments.book_passage_prefix.run import normalize
from experiments.source_nine_traces.run import raw_rules
from engine import analyze,graph,digest
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    cp=ROOT/'data/corpus.json';full=json.loads(cp.read_text())['full'];assert sum(map(len,full.values()))==1036;pp=ROOT/'experiments/book_iv_swap_prefix/result.json';prior=json.loads(pp.read_text());oldp=ROOT/'experiments/book_arbitrary_iv/result.json';old=json.loads(oldp.read_text());source=ROOT/'experiments/book_source/resources/common.csv';reader=csv.reader(io.StringIO(source.read_text(encoding='utf-8-sig'),newline=''));header=next(reader);col=header.index('en');fields={row[0]:row[col] for row in reader if row and ('book' in row[0].lower() or 'tablet' in row[0].lower())};assert len(fields)==63;cal=[]
    for plant in prior['plants']:
        for name,text in plant['plaintext'].items():
            row=plant['raw'][name];rr=raw_rules({name:row[1:]},name,name);assert not any(text[i:i+k]==text[j:j+k] for i,j,k in rr);result=analyze({name:text},{name:row[1:]},row[0]);assert result['status']=='NO_FORCED_CONTRADICTION';g=graph({name:text},{name:row[1:]},row[0]);points=[0]*len(g['ancestry'])
            for at,pair in enumerate(g['ancestry']):
                if pair is not None:parent,label=pair;points[at]=plant['permutations'][g['alphabet'][label-1]][points[parent]]
            deck=plant['deck'][:];j=deck.index(row[0]);deck[0],deck[j]=deck[j],deck[0];assert all(deck[points[node]]==label for node,label in g['observations']);colors={}
            for node,root in enumerate(result['roots']):assert root not in colors or colors[root]==points[node];colors[root]=points[node]
            cal.append({'seed':plant['seed'],'panel':name,'key_sha256':plant['key_sha256'],'result':result})
    deps=[cp,pp,oldp,source,ROOT/'experiments/book_iv_common_fold/engine.py',ROOT/'experiments/book_iv_common_fold/check.py',ROOT/'experiments/book_iv_common_fold/check.json',ROOT/'experiments/book_passage_prefix/run.py',ROOT/'experiments/source_nine_traces/run.py',P/'PLAN.md',Path(__file__)]
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'calibration':cal,'profiles':{}}
    def save():(P/'result.json.gz').write_bytes(gzip.compress(json.dumps(r,sort_keys=True,separators=(',',':')).encode(),compresslevel=6,mtime=0))
    save()
    for mode in ['letters','space','printable']:
        pool={key:normalize(text,mode) for key,text in fields.items()};oldcase=next(c for c in old['cases'] if c['profile']==mode and c['name']=='actual');assert digest(pool)==oldcase['pool_sha256'];data=oldcase['result'];order=sorted(full,key=lambda n:(len(data['domains'][n]),n));profile={'pool_sha256':digest(pool),'order':order,'panels':{},'status':'RUNNING','folds':0};r['profiles'][mode]=profile;begin=time.monotonic();stop=False
        for name in order:
            candidates=data['candidates'][name];assert candidates==[[key,start] for key,text in sorted(pool.items()) for start in range(max(0,len(text)-len(full[name])+2))];kept=[i for i,c in enumerate(data['selfcases'][name]) if c is None];assert kept==data['domains'][name];panel={'eligible':len(candidates),'prefilter_rejected':len(candidates)-len(kept),'folded':[],'remaining':[],'unknown':[],'complete':False};profile['panels'][name]=panel
            for index in kept:
                if profile['folds']>=2000 or time.monotonic()-begin>=300:profile['status']='UNKNOWN_PROFILE_BUDGET';stop=True;break
                key,start=candidates[index];text=pool[key][start:start+len(full[name])-1];answer=analyze({name:text},{name:full[name][1:]},full[name][0]);panel['folded'].append({'candidate_index':index,'result':answer});profile['folds']+=1
                if answer['status']=='NO_FORCED_CONTRADICTION':panel['remaining'].append(index)
                elif answer['status'].startswith('UNKNOWN'):panel['unknown'].append(index)
                else:assert answer['status'] in ['REJECT_OBSERVATION_IDENTITY','REJECT_ORDINARY_ASSIGNMENT','REJECT_DISTINCT_HEAD_ASSIGNMENT']
                if profile['folds']%50==0:save();print(mode,name,'folds',profile['folds'],'remaining',len(panel['remaining']),'unknown',len(panel['unknown']),flush=True)
            if stop:break
            panel['complete']=True
            if not panel['remaining'] and not panel['unknown']:profile['status']='EXCLUDED_BY_PANEL';profile['decisive_panel']=name;break
        else:profile['status']='NO_SINGLE_PANEL_EXCLUSION'
        profile['seconds']=time.monotonic()-begin;save();print(mode,profile['status'],'folds',profile['folds'],profile.get('decisive_panel'),flush=True)
    controls=[]
    for i in range(16):
        rename=list(range(83));random.Random(351100+i).shuffle(rename);changed={name:[rename[v] for v in row] for name,row in full.items()};assert all((x==y)==(rename[x]==rename[y]) for row in full.values() for x in row for y in row);controls.append({'seed':351100+i,'rename':rename,'input_sha256':digest(changed)})
    r['controls']=controls;r['terminal']=True;save();print('COMPLETE',flush=True)
if __name__=='__main__':main()
