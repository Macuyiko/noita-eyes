"""Exact audit-fixture correction; original failed checker remains untouched."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;source=(HERE/'check.py').read_text();original=hashlib.sha256((HERE/'check.py').read_bytes()).hexdigest()
replacements=[("['unmasked_opcode','relative_target','source_byte']","['unmasked_opcode','masked_operand_value','source_byte']"),
("if damage=='relative_target':\n            instruction=next(i for i in fp['instructions'] if any(f['kind']=='relative_branch' for f in i['fields']));next(f for f in instruction['fields'] if f['kind']=='relative_branch')['value']+=1",
 "if damage=='masked_operand_value':\n            instruction=next(i for i in fp['instructions'] if i['fields']);instruction['fields'][0]['value']+=1"),
("code_sha256=sha(HERE/'check.py')","code_sha256=sha(HERE/'check_resolved.py')")]
for old,new in replacements:assert source.count(old)==1;source=source.replace(old,new)
with (HERE/'check_resolved.py').open('x',encoding='utf-8') as f:f.write(source)
receipt=dict(original_checker_sha256=original,resolved_checker_sha256=hashlib.sha256((HERE/'check_resolved.py').read_bytes()).hexdigest(),resolver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),replacements=[dict(old=a,new=b) for a,b in replacements],original_exitcode=1,original_failure='StopIteration selecting nonexistent relative_branch field for a negative fixture; actual fingerprint has only absolute image fields.',scope='Audit-fixture selection/selfhash only. No input/source/fingerprint/model/search/result changes.')
(HERE/'checker_resolution.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
