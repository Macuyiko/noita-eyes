import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'receipt.json').read_text())
assert r['requested_commit']=='b36d8775dfaa1dec68702d27484300ebe3870213'
assert r['code_sha256']==sha(P/'fetch.py') and r['plan_sha256']==sha(P/'PLAN.md')
assert r['corpus_sha256']==sha(ROOT/'data/corpus.json')
assert [x['path'] for x in r['files']]==['cube/cipher.lua','cube/init.lua','wandstreaming/data.lua','wandstreaming/init.lua']
for item in r['files']:
    f=P/'source'/item['path'];assert item['state']=='READ' and item['status']==200
    assert f.stat().st_size==item['bytes']<=131072 and sha(f)==item['sha256']
    assert item['url']=='https://git.ignore.pl/noita-eyes/plain/'+item['path']+'?id='+r['requested_commit']
    assert item['content_type'].startswith('text/plain')
cube=(P/'source/cube/cipher.lua').read_text(encoding='utf-8')
data=(P/'source/wandstreaming/data.lua').read_text(encoding='utf-8')
wand=(P/'source/wandstreaming/init.lua').read_text(encoding='utf-8')
for text,needles in [(cube,['if #bet ~= 24 then','text = text:gsub("j", "i"):gsub("v", "u")','result = result .. read(state)']),
                     (data,['for i=1,83 do','deal(i, i - 1)','wand:reset()','local budget = 82','budget = budget + 3','wand:cast(budget, 3, value)','budget = budget - value']),
                     (wand,['math.randomseed(55, 66)','for i=1,83 do','self.value = self.value + value','action.cost <= self.budget','self.budget = self.budget - action.cost'])]:
    for needle in needles:assert needle in text
assert '% 83' not in wand and '%83' not in wand
out=dict(status='PASS_SOURCE_RECEIPT_AND_LITERAL_BINDINGS',receipt_sha256=sha(P/'receipt.json'),
         audit_code_sha256=sha(Path(__file__)),files=4,bytes=sum(x['bytes'] for x in r['files']),
         boundary='Not Git object authentication, runtime replay, creator identity or cipher validation')
(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
