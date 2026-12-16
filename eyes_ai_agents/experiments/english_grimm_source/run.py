import gzip,hashlib,importlib.util,json,random,re,unicodedata,urllib.request
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
helper=P.parent/'omission_two_readings/run.py';spec=importlib.util.spec_from_file_location('two_readings_gate',helper);omission=importlib.util.module_from_spec(spec);spec.loader.exec_module(omission)

def known_ranks(row):
    seen=[];out=[]
    for c in row[1:]:
        out.append(seen.index(c) if c in seen else None)
        if c in seen:seen.remove(c)
        seen.insert(0,c)
    return out

def rank_scan(row,text):
    ranks=known_ranks(row);anchors={};constraints=[]
    for i,value in enumerate(ranks):
        if value is None:continue
        if value in anchors:constraints.append([value,anchors[value],i])
        else:anchors[value]=i
    count=max(0,len(text)-(len(row)-1)+1);live=np.arange(count,dtype=np.int64);failed=np.zeros(count,dtype='<u2');values=np.fromiter(map(ord,text),dtype=np.uint32)
    for cid,(value,i,j) in enumerate(constraints,1):
        bad=values[live+i]!=values[live+j];failed[live[bad]]=cid;live=live[~bad]
        if not len(live):break
    return dict(body_length=len(row)-1,candidate_starts=count,constraints=constraints,survivors=live.tolist(),rejected=count-len(live)),failed

def scan(model,row,text):return rank_scan(row,text) if model=='endpoint_rank' else omission.scan(row,text)

def source():
    path=P/'raw_2591.txt';receipt=P/'source_receipt.json';url='https://www.gutenberg.org/ebooks/2591.txt.utf-8'
    if path.exists():
        record=json.loads(receipt.read_text());assert record['requested_url']==url and record['sha256']==sha(path.read_bytes())
    else:
        with urllib.request.urlopen(url,timeout=30) as response:
            raw=response.read(1_500_001);assert len(raw)<=1_500_000
            record=dict(requested_url=url,final_url=response.geturl(),status=response.status,bytes=len(raw),sha256=sha(raw),retrieved_utc=datetime.now(timezone.utc).isoformat())
        path.write_bytes(raw);receipt.write_text(json.dumps(record,indent=2)+'\n')
    text=path.read_text(encoding='utf-8-sig');assert 'snowdrop' in text.lower() and 'grimm' in text.lower()
    start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M);assert start and end and start.end()<end.start()
    body=unicodedata.normalize('NFC',text[start.end():end.start()]).lower()
    return dict(en_letters=''.join(c for c in body if 'a'<=c<='z'),en_space=' '.join(''.join(c if 'a'<=c<='z' else ' ' for c in body).split()),en_text=' '.join(body.split()))

def calibration(model,profile,text,lengths,seed):
    rng=random.Random(seed);starts={n:rng.randrange(len(text)-(length-1)+1) for n,length in lengths.items()}
    payloads={n:text[s:s+lengths[n]-1] for n,s in starts.items()};alphabet=sorted(set(''.join(payloads.values())))
    if len(alphabet)>82:return dict(status='UNKNOWN_INVENTORY',model=model,profile=profile,characters=len(alphabet))
    order=list(range(83));rng.shuffle(order);rankmap=[alphabet[i%len(alphabet)] for i in range(82)];rng.shuffle(rankmap);rankmap.append(rng.choice(alphabet))
    slots={ch:[i for i,c in enumerate(rankmap[:82] if model=='previous_omission' else rankmap) if c==ch] for ch in alphabet};raw={};records={}
    for name,payload in payloads.items():
        row=[rng.randrange(83)];deck=list(order)
        for ch in payload:
            rank=rng.choice(slots[ch])
            if model=='endpoint_rank':c=deck.pop(rank);deck.insert(0,c)
            else:c=[x for x in order if x!=row[-1]][rank]
            row.append(c)
        raw[name]=row;record,_=scan(model,row,text);assert starts[name] in record['survivors'];records[name]=record
    assert sum(map(len,raw.values()))==1036
    key=dict(order=order,rankmap=rankmap)
    return dict(status='PASS_SUPPLIED_KEY',model=model,profile=profile,seed=seed,source_sha256=sha(text.encode()),starts=starts,payloads=payloads,raw=raw,key=key,key_sha256=sha(canonical(key)),records=records)

def main():
    # Short known-rank sanity: label7is at rank2on both repeated appearances.
    assert known_ranks([99,7,8,9,7,8,9,7])==[None,None,None,2,2,2,2]
    assert omission.triples([99,7,7,7])==[[0,1,2]]
    cp=R/'data/corpus.json';raw=cp.read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(raw)['full'];assert sum(map(len,full.values()))==1036;profiles=source();lengths={n:len(row) for n,row in full.items()}
    normalized={}
    for name,text in profiles.items():
        path=P/(name+'.txt');path.write_text(text,encoding='utf-8');normalized[name]=dict(path=path.name,characters=len(text),sha256=sha(text.encode()))
    fixtures=[]
    for i,(mode,text) in enumerate(profiles.items()):
        for j,model in enumerate(['endpoint_rank','previous_omission']):
            fixtures.append(calibration(model,mode,text,lengths,277000+10*i+j))
    if any(f['status']!='PASS_SUPPLIED_KEY' for f in fixtures):
        (P/'calibration_unknown.json').write_text(json.dumps(fixtures,indent=2)+'\n');raise RuntimeError('UNKNOWN calibration; actual source matching UNRUN')
    actual={}
    for mode,text in profiles.items():
        actual[mode]={}
        for model in ['endpoint_rank','previous_omission']:
            records={}
            for name,row in full.items():
                record,failed=scan(model,row,text);blob=gzip.compress(failed.tobytes(),mtime=0);file=P/(mode+'_'+model+'_'+name+'.u16le.gz');file.write_bytes(blob)
                record.update(certificate_file=file.name,certificate_sha256=sha(blob));records[name]=record
            actual[mode][model]=records
    deps=[cp,Path(__file__),P/'PLAN.md',helper,P/'raw_2591.txt',P/'source_receipt.json']
    result=dict(dependencies={str(p.relative_to(R)):sha(p.read_bytes()) for p in deps},numpy=np.__version__,normalized=normalized,fixtures=fixtures,actual=actual,coordinates='raw0basedheaderinclusivehalfopen;normalizedsource_start alignsraw1;allconstraints payloadindices(raw-1)',certificate_encoding='gzip littleendianuint16/source_start=arrayindex/0survivor/positive1basedconstraint',scope='One English Grimm collection, threefixedprofiles, twoexistingnecessarysourceconditions; no source/language/key identification or general family exclusion')
    (P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(profiles=normalized,calibrations=len(fixtures),survivors={mode:{model:{n:len(c['survivors']) for n,c in records.items()} for model,records in models.items()} for mode,models in actual.items()})))
if __name__=='__main__':main()
