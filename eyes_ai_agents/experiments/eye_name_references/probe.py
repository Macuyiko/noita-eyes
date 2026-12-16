import hashlib,json
from pathlib import Path
from static import candidates,references
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];CACHE=HERE/'cache'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def main():
    pre=read(HERE/'preflight.json');assert pre['status']=='PASS_POINTER_FIXTURES'
    for f,h in pre['code'].items():assert sha(HERE/f)==h
    previous=ROOT/'experiments/dev_renderer_trace/report.json';old=read(previous);names=['ThreeEyesAreWatchingYou','SecretsOfTheAllSeeing'];CACHE.mkdir(exist_ok=True);reports=[];docs=[]
    install=Path('D:/SteamLibrary/steamapps/common/Noita')
    for filename in ['lua_api_documentation.txt','lua_api_documentation.html']:
        path=install/'tools_modding'/filename;lines=path.read_text(encoding='utf-8-sig').splitlines();hits=[]
        for n,line in enumerate(lines):
            for name in names:
                if name in line:hits.append(dict(name=name,line=n+1,context=lines[max(0,n-2):n+3]))
        docs.append(dict(path=str(path),sha256=sha(path),lines=len(lines),hits=hits))
    for image,record in enumerate(old['records']):
        data=Path(record['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==record['sha256'];m=record['pe'];entry=dict(filename=record['filename'],path=record['path'],sha256=record['sha256'],pe=m,names=[])
        for name in names:
            string=next(s for s in record['keyword_strings']['selected'] if s['text']==name);assert data[string['file_offset']:string['file_offset']+len(name)+1]==name.encode()+b'\0';refs=references(data,m,string['va']);retained=[];allc=[]
            for n,ref in enumerate(refs[:16]):
                lo=max(0,ref['file_offset']-256);hi=min(len(data),ref['file_offset']+256);path=CACHE/f'ref{image}_{name}_{n}.bin';assert not path.exists();path.write_bytes(data[lo:hi]);cs=candidates(data,m,ref)
                retained.append(dict(ref,window=[lo,hi],cache_path=str(path.relative_to(HERE)),cache_sha256=sha(path),candidates=cs));allc.extend(cs)
            unique={}
            for c in sorted(allc,key=lambda r:(r['distance'],r['pointer_file_offset'])):unique.setdefault(c['target_va'],c)
            entry['names'].append(dict(name=name,string=string,reference_count=len(refs),references_truncated=len(refs)>16,references=retained,candidate_targets=list(unique.values())[:2],candidate_target_count=len(unique)))
        reports.append(entry)
    result=dict(documentation=docs,images=reports,N121_report_sha256=sha(previous),preflight_sha256=sha(HERE/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','static.py','preflight.py','probe.py']},meaning='Literal pointer/table/near-push associations only; semantic roles not yet established.')
    with (HERE/'probe.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
    print('doc hits',[len(d['hits']) for d in docs])
    for record in reports:
        for r in record['names']:print(record['filename'],r['name'],'refs',r['reference_count'],'targets',r['candidate_targets'],flush=True)
if __name__=='__main__':main()
