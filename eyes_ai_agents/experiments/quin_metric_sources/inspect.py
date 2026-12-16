"""Targeted source excerpts, not a bulk history import."""
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

HERE=Path(__file__).resolve().parent


class Readme(HTMLParser):
    def __init__(self):super().__init__();self.depth=0;self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag=='article':self.depth+=1
    def handle_endtag(self,tag):
        if tag=='article':self.depth-=1
        if self.depth and tag in ['p','li','h1','h2','h3','pre']:self.parts.append('\n')
    def handle_data(self,data):
        if self.depth:self.parts.append(data)


for sid in ['A01','A02']:
    data=(HERE/'sources'/f'{sid}.body').read_text(encoding='utf-8')
    parser=Readme();parser.feed(data)
    print(sid,'README', ''.join(parser.parts)[:6500])
    paths=sorted(set(html.unescape(p) for p in re.findall(r'href="([^"]+/(?:blob|tree)/[^"]+)"',data)))
    print('VISIBLE PATHS',json.dumps(paths[:40]))
text=(HERE/'sources/A03.body').read_text(encoding='utf-8')
lines=text.splitlines()
selected=[]
for i,line in enumerate(lines):
    if re.search(r'75\s*(?:%|percent)|quinary|mod\s*25|collision.fix|first\s+(?:quin|digit)',line,re.I):
        selected.append({'line':i+1,'context_start':max(0,i-2)+1,'context':'\n'.join(lines[max(0,i-2):i+4])})
print('A03 TARGETED',json.dumps(selected,ensure_ascii=True)[:14000])
