"""Resolve one literal-title fixture to the actual index filename, preserving failure."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;source=HERE/'record.py';raw=source.read_bytes();text=raw.decode('utf-8')
old="'Public noita-eyes proposal census'";new="'public-noita-eyes-proposal-census-2026-07-30.md'";assert text.count(old)==1
derived=text.replace(old,new);target=HERE/'record_resolved.py'
with target.open('xb') as f:f.write(derived.encode('utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
receipt=dict(original_status='EXIT1_ValueError_substring_not_found',original_checker_sha256=sha(source),resolved_checker_sha256=sha(target),replacements=[dict(old=old,new=new)],reason='Evidence index renders the linked filename, not the prose title used in the quote fixture. All source responses, claims/scopes, query/open budgets and semantic conclusions unchanged. Original recorder preserved; no ledger/report had been written before failure.')
with (HERE/'checker_resolution.json').open('x') as f:json.dump(receipt,f,indent=2)
print('Original literal-fixture failure preserved; one exact filename replacement recorded.')
