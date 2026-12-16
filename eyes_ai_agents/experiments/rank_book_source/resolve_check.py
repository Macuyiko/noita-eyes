import csv
import hashlib
import io
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=(HERE/'check.py').read_text(encoding='utf-8')
old="reader=csv.DictReader(io.StringIO(content.decode('utf-8-sig'),newline=''));first=reader.fieldnames[0];pool={}\n    for row in reader:\n        key=row[first]\n        if re.search('book|tablet',key,re.I):assert key not in pool;pool[key]=row['en']"
new="stream=io.StringIO(content.decode('utf-8-sig'),newline='');header=next(csv.reader(stream));assert header.count('en')==1;english=header.index('en');reader=csv.DictReader(stream,fieldnames=[f'column_{i}' for i in range(len(header))]);pool={}\n    for row in reader:\n        key=row['column_0']\n        if re.search('book|tablet',key,re.I):assert key not in pool;pool[key]=row[f'column_{english}']"
assert source.count(old)==1;result=source.replace(old,new)
with (HERE/'check_resolved.py').open('x',encoding='utf-8') as f:f.write(result)
path=ROOT/'experiments/book_source/resources/common.csv';header=next(csv.reader(io.StringIO(path.read_text(encoding='utf-8-sig'),newline='')));assert header.count('')==2
receipt=dict(original_checker_sha256=sha(HERE/'check.py'),resolved_checker_sha256=sha(HERE/'check_resolved.py'),resolver_sha256=sha(__file__),source_sha256=sha(path),source_header=header,original_failure='exit1 AssertionError at len(pool)==63; DictReader duplicate empty header replaces key column, selected0',exact_old=old,exact_new=new,changed_scope='CSV fieldnames only; no source/model/normalization/result change')
with (HERE/'results/parser_resolution.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2)
print('Preserved failed checker; unique-column DictReader derivative written.')
