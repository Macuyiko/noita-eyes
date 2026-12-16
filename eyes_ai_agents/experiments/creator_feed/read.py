import hashlib,json,re,urllib.request,xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,s):self.parts.append(s)
    def value(self):return ' '.join(' '.join(self.parts).split())
url='https://mastodon.gamedev.place/@PetriPurho.rss'
out=dict(url=url,plan_sha256=sha(P/'PLAN.md'),code_sha256=sha(Path(__file__)),corpus_sha256=sha(ROOT/'data/corpus.json'))
try:
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Public-source-review/1.0'}),timeout=15) as response:
        raw=response.read(262145);assert len(raw)<=262144
        (P/'feed.xml').write_bytes(raw)
        out.update(status=response.status,content_type=response.headers.get('Content-Type'),source_sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
    root=ET.fromstring(raw);channel=root.find('channel');assert channel is not None
    items=[]
    for item in channel.findall('item')[:20]:
        parser=Text();parser.feed(item.findtext('description',''))
        record=dict(title=item.findtext('title'),url=item.findtext('link'),published=item.findtext('pubDate'),text=parser.value())
        record['terms']=re.findall(r'\b(?:eye|eyes|cipher|cryptograph\w*|puzzl\w*|secret\w*|noita)\b|silmä|salakiel',record['text'],re.I)
        items.append(record)
    out.update(state='READ',title=channel.findtext('title'),items=items,items_available=len(channel.findall('item')))
except Exception as exc:out.update(state='UNKNOWN',error=type(exc).__name__+': '+str(exc))
(P/'report.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='items'},ensure_ascii=False))
for item in out.get('items',[]):
    if item['terms']:print(json.dumps(item,ensure_ascii=False))
