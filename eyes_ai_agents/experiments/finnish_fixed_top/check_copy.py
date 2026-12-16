"""Verify declared source copies/replacements without changing fitting inputs."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;BASE=P.parent/'fixed_top_iv'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    mapping=json.loads((P/'copy_map.json').read_text());assert mapping['setup_sha256']==sha(P/'setup.py');same=[];changed=[]
    for rec in mapping['files']:
        source=BASE/rec['name'];target=P/rec['name'];assert sha(source)==rec['source_sha256'] and sha(target)==rec['result_sha256']
        if not rec['replacements']:assert source.read_bytes()==target.read_bytes();same.append(rec['name']);continue
        text=source.read_text()
        for change in rec['replacements']:assert text.count(change['old'])==change['count'];text=text.replace(change['old'],change['new'])
        assert target.read_text()==text;changed.append(rec['name'])
    resource=P.parent/'homophonic_language/resources/fi.txt';assert sha(resource)=='c7e28f88c1ce4da2e6a852ff4a0deb187b250553b7319bdf7a29568331cbe8a2'
    inputs=json.loads((P/'inputs.json').read_text());assert inputs['modes']==['fi_letters','fi_space'] and len(inputs['models']['fi_letters']['alphabet'])==29 and len(inputs['models']['fi_space']['alphabet'])==30
    out={'status':'PASS_EXPLICIT_COPY_LANGUAGE_BINDINGS','byte_identical':same,'changed_as_declared':changed,'mapping_sha256':sha(P/'copy_map.json'),'resource_sha256':sha(resource),'checker_sha256':sha(Path(__file__))};(P/'copy_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
