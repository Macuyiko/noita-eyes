import csv,gzip,hashlib,html,io,itertools,json,random,re,sys,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.book_iv_common_fold.check import build,verify,points
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
def norm(text,mode):
    s=html.unescape(unicodedata.normalize('NFC',text).lower())
    for a,b in [('\\n','\n'),('\\r','\r'),('\\t','\t')]:s=s.replace(a,b)
    s=re.sub('<[^>]*>','',s)
    if mode=='letters':return ''.join(c for c in s if 'a'<=c<='z')
    if mode=='space':return ' '.join(re.sub('[^a-z]',' ',s).split())
    return ' '.join(s.split())
def pattern(row):
    seen={};out=[]
    for v in row:
        if v not in seen:seen[v]=len(seen)
        out.append(seen[v])
    return out
def partial(g,result):
    parent=list(range(len(g['ancestry'])));obs=g['observations'];edges=g['edges']
    def root(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    for kind,i,j in result.get('merges',[]):
        if kind==0:assert obs[i][1]==obs[j][1];a,b=obs[i][0],obs[j][0]
        else:assert kind==1 and edges[i][1]==edges[j][1] and root(edges[i][0])==root(edges[j][0]);a,b=edges[i][2],edges[j][2]
        a,b=root(a),root(b);parent[max(a,b)]=min(a,b)
def main():
    calibration_only='--calibration-only' in sys.argv
    bytesraw=gzip.decompress((P/'result.json.gz').read_bytes());r=json.loads(bytesraw);assert calibration_only or r['terminal']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    assert sha(ROOT/'experiments/book_iv_common_fold/check.py')=='d2046c7d9449fe10bcaf2e4c5c8e63c9a640ad1e23f482dbb898310d1d9ff6f4';priorcheck=json.loads((ROOT/'experiments/book_iv_common_fold/check.json').read_text());assert priorcheck['status']=='PASS' and priorcheck['checker_sha256']==sha(ROOT/'experiments/book_iv_common_fold/check.py')
    prior=json.loads((ROOT/'experiments/book_iv_swap_prefix/result.json').read_text());plants={p['seed']:p for p in prior['plants']};calmerges=0
    for c in r['calibration']:
        plant=plants[c['seed']];name=c['panel'];plain={name:plant['plaintext'][name]};row=plant['raw'][name];g=build(plain,{name:row[1:]},row[0]);coords=points(g,plant['permutations']);deck=plant['deck'][:];j=deck.index(row[0]);deck[0],deck[j]=deck[j],deck[0];assert c['key_sha256']==plant['key_sha256'] and all(deck[coords[node]]==label for node,label in g['observations']);assert c['result']['status']=='NO_FORCED_CONTRADICTION';calmerges+=verify(g,c['result'],coords)
        text=plain[name];body=row[1:]
        for a,b in itertools.combinations(range(1,len(body)),2):
            length=next((i for i,(x,y) in enumerate(zip(text[a:],text[b:])) if x!=y),min(len(text)-a,len(text)-b))
            assert pattern(body[a-1:a+length])==pattern(body[b-1:b+length])
    assert len(r['calibration'])==72
    if calibration_only:
        out={'status':'PASS_CALIBRATION_ONLY','source_snapshot_sha256':hashlib.sha256(bytesraw).hexdigest(),'calibration_sha256':digest(r['calibration']),'checker_sha256':sha(Path(__file__)),'physical_single_panel_cases':72,'merge_reasons_verified':calmerges,'scope':'Only retained known-key mechanics; target/profile outcomes NOTaudited, run may still be live.'};(P/'calibration.check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return
    full=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036;source=ROOT/'experiments/book_source/resources/common.csv';stream=io.StringIO(source.read_text(encoding='utf-8-sig'),newline='');header=next(csv.reader(stream));reader=csv.DictReader(stream,fieldnames=['__key__']+header[1:]);fields={row['__key__']:row['en'] for row in reader if row['__key__'] and ('book' in row['__key__'].lower() or 'tablet' in row['__key__'].lower())};assert len(fields)==63;old=json.loads((ROOT/'experiments/book_arbitrary_iv/result.json').read_text());stats={};newmerges=0;oldcerts=0;folds=0
    for mode,profile in r['profiles'].items():
        pool={key:norm(text,mode) for key,text in fields.items()};oldcase=next(c for c in old['cases'] if c['profile']==mode and c['name']=='actual');assert digest(pool)==profile['pool_sha256']==oldcase['pool_sha256'];data=oldcase['result'];assert profile['order']==sorted(full,key=lambda n:(len(data['domains'][n]),n));panelstats={};count=0;decisive=[]
        for name,panel in profile['panels'].items():
            candidates=[[key,start] for key,text in sorted(pool.items()) for start in range(max(0,len(text)-len(full[name])+2))];assert candidates==data['candidates'][name] and len(candidates)==len(data['selfcases'][name])==panel['eligible'];kept=[];body=full[name][1:]
            for index,((key,start),certificate) in enumerate(zip(candidates,data['selfcases'][name])):
                if certificate is None:kept.append(index);continue
                i,j,k=certificate;text=pool[key][start:start+len(body)];assert 1<=i<j<len(body) and k>=1 and text[i:i+k]==text[j:j+k] and len(text[i:i+k])==len(text[j:j+k])==k;assert pattern(body[i-1:i+k])!=pattern(body[j-1:j+k]);oldcerts+=1
            assert kept==data['domains'][name] and panel['prefilter_rejected']==len(candidates)-len(kept);done=[e['candidate_index'] for e in panel['folded']];assert done==kept[:len(done)];remaining=[];unknown=[];kinds={}
            for entry in panel['folded']:
                index=entry['candidate_index'];key,start=candidates[index];plain={name:pool[key][start:start+len(body)]};answer=entry['result'];status=answer['status'];kinds[status]=kinds.get(status,0)+1;g=build(plain,{name:body},full[name][0])
                if status.startswith('UNKNOWN'):
                    unknown.append(index);partial(g,answer)
                else:
                    newmerges+=verify(g,answer)
                    if status=='NO_FORCED_CONTRADICTION':remaining.append(index)
                count+=1;folds+=1
            assert remaining==panel['remaining'] and unknown==panel['unknown'];assert panel['complete']==(len(done)==len(kept))
            unrun=kept[len(done):];possible=sorted(remaining+unknown+unrun)
            if not possible:assert panel['complete'];decisive.append(name)
            panelstats[name]={'eligible':len(candidates),'old_word_rejected':len(candidates)-len(kept),'folded':len(done),'fold_statuses':kinds,'no_obstruction':len(remaining),'unknown':len(unknown),'unrun':len(unrun),'possible_including_unrun':len(possible),'complete':panel['complete']}
        assert count==profile['folds']<=2000
        if profile['status']=='EXCLUDED_BY_PANEL':assert profile['decisive_panel'] in decisive
        elif profile['status']=='UNKNOWN_PROFILE_BUDGET':assert not decisive and (count==2000 or profile['seconds']>=300)
        else:assert profile['status']=='NO_SINGLE_PANEL_EXCLUSION' and not decisive and set(profile['panels'])==set(full) and all(p['complete'] for p in profile['panels'].values())
        stats[mode]={'status':profile['status'],'folds':count,'panels':panelstats,'unrun_panels':[n for n in profile['order'] if n not in profile['panels']]}
        print('AUDITED',mode,'folds',count,profile['status'],flush=True)
    for i,c in enumerate(r['controls']):
        rename=list(range(83));random.Random(351100+i).shuffle(rename);assert rename==c['rename'];changed={name:[rename[v] for v in row] for name,row in full.items()};assert digest(changed)==c['input_sha256'] and all(pattern(row)==pattern(changed[name]) for name,row in full.items())
    out={'status':'PASS','compressed_result_sha256':sha(P/'result.json.gz'),'uncompressed_result_sha256':hashlib.sha256(bytesraw).hexdigest(),'checker_sha256':sha(Path(__file__)),'physical_single_panel_cases':72,'prior_word_certificates_verified':oldcerts,'new_fold_results_verified':folds,'new_merge_reasons_verified':newmerges,'physical_merge_reasons_verified':calmerges,'profiles':stats,'scope':'Complete eligible start regeneration and reused self-word certificates for visited panels; every new completed certificate/closure using pinned independent N350verifier, partialUNKNOWNproofs, knowncoordinate maps and equality-transport/hash checks. Unrun candidates retained possible; not global source exclusion without an empty complete panel or key recovery.'};(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='profiles'},indent=2));print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
