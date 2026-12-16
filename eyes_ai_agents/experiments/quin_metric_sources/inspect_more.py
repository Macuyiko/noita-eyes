"""Inspect only code/metric passages relevant to N78."""
import json
import re
from pathlib import Path

here=Path(__file__).resolve().parent
book=json.loads((here/'sources/A04.body').read_text(encoding='utf-8'))
for i,cell in enumerate(book['cells']):
    s=''.join(cell.get('source',[]))
    if re.search(r'isomorph|quin|mod\s*25|%\s*25|75\s*%|fraction|percent|def ',s,re.I):
        print('A04 CELL',i,cell['cell_type'],s[:2600])
        for o in cell.get('outputs',[]):
            t=''.join(o.get('text',[]))
            if t:print('TEXT OUTPUT',t[:600])
text=(here/'sources/A05.body').read_text(encoding='utf-8')
lines=text.splitlines()
for i,line in enumerate(lines):
    if re.search(r'quin|digit|75\s*%|biject|CP.SAT|recover|cut.based',line,re.I):
        print('A05 LINE',i+1,'\n'.join(lines[max(0,i-1):i+3])[:1200])
text=(here/'sources/A03.body').read_text(encoding='utf-8')
lines=text.splitlines()
print('A03 COLLISION PASSAGE\n','\n'.join(lines[65:107]))
