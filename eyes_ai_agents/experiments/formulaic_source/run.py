from pathlib import Path
import hashlib, importlib.util, json, re, subprocess, sys, time, urllib.request

P=Path(__file__).resolve().parent
R=P.parent.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def helper():
    spec=importlib.util.spec_from_file_location('prefix_screen',P.parent/'source_prefix_tree/run.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def normalize(path):
    raw=path.read_text(encoding='utf-8-sig')
    start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',raw,re.M)
    end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',raw,re.M)
    assert start and end and start.end()<end.start()
    return re.sub('[^a-z]+',' ',raw[start.end():end.start()].lower()).strip()

def main():
    m=helper()
    if len(sys.argv)>1:
        source=Path(sys.argv[1]); dest=Path(sys.argv[2])
        got=m.search(source.read_text())
        dest.write_text(json.dumps(got,indent=2)+'\n')
        return
    raw=P/'bible.raw.txt'
    url='https://www.gutenberg.org/ebooks/10.txt.utf-8'
    request=urllib.request.Request(url,headers={'User-Agent':'EyesResearch/1.0'})
    with urllib.request.urlopen(request,timeout=40) as response:
        content=response.read()
        download={'requested_url':url,'final_url':response.url,'status':response.status}
    raw.write_bytes(content)
    sources={'bible':raw,'holmes':P.parent/'homophonic_language/resources/en.txt'}
    for name,path in sources.items():
        (P/(name+'.normalized.txt')).write_text(normalize(path),encoding='utf-8')
    corpus=json.loads((R/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values()))==1036
    target=m.signature({n:row[1:] for n,row in corpus.items()})
    calibration=json.loads((P.parent/'source_prefix_tree/result.json').read_text())['calibration']
    assert m.signature(calibration['rows'])==m.signature(calibration['encoded'])==target
    cal_results={}
    for name,text in [('positive',calibration['source']),('negative',calibration['damaged']),
                      ('uniform','a'*len(calibration['source']))]:
        cal_results[name]=m.search(text)
        assert (cal_results[name]['witness'] is not None)==(name=='positive')
    paths=[Path(__file__),P/'PLAN.md',R/'data/corpus.json',
           P.parent/'source_prefix_tree/run.py',P.parent/'source_prefix_tree/result.json']
    paths+=list(sources.values())+[P/(n+'.normalized.txt') for n in sources]
    inputs={str(path.relative_to(R)):sha(path) for path in paths}
    (P/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    result={'inputs':inputs,'download':download,'target_signature':target,
            'calibration':cal_results,'sources':{}}
    for name in sources:
        start=time.monotonic()
        try:
            completed=subprocess.run([sys.executable,'-X','utf8','-B',str(Path(__file__)),
                                      str(P/(name+'.normalized.txt')),str(P/(name+'.search.json'))],
                                      capture_output=True,text=True,timeout=180)
            assert completed.returncode==0,completed.stderr
            got=json.loads((P/(name+'.search.json')).read_text())
            result['sources'][name]={'status':'COMPLETE','result':got,'seconds':time.monotonic()-start}
            if got['witness'] is not None:
                text=(P/(name+'.normalized.txt')).read_text()
                selected={n:text[pos:pos+m.LENGTHS[n]] for n,pos in got['witness'].items()}
                assert m.signature(selected)==target
                result['sources'][name]['selected_passages']=selected
            print(name,{key:len(got[key]) for key in ['p24','q20','q_complete']},
                  'witness',got['witness'] is not None,flush=True)
        except subprocess.TimeoutExpired:
            result['sources'][name]={'status':'UNKNOWN_TIMEOUT','seconds':time.monotonic()-start}
            print(name,'UNKNOWN_TIMEOUT',flush=True)
        (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
