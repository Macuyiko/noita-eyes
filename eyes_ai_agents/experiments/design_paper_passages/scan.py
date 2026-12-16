import hashlib,json,re
from pathlib import Path
from pypdf import PdfReader
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
p=ROOT/'experiments/visual_revisit/noita_design_history.pdf';reader=PdfReader(p)
rx=re.compile(r'\b(?:eye|eyes|cipher\w*|cryptograph\w*|encrypt\w*|secret\w*)\b',re.I)
pages=[]
for i,page in enumerate(reader.pages):
    text=page.extract_text() or '';matches=list(rx.finditer(text))
    if matches:
        contexts=[text[max(0,m.start()-120):min(len(text),m.end()+240)].replace('\n',' ') for m in matches]
        pages.append(dict(page=i+1,text_sha256=hashlib.sha256(text.encode()).hexdigest(),matches=[dict(word=m.group(),start=m.start(),end=m.end()) for m in matches],contexts=contexts))
        print('PDF PAGE',i+1,'WORDS',[m.group() for m in matches]);print('\n'.join(contexts[:3]))
out=dict(pdf_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),plan_sha256=hashlib.sha256((P/'PLAN.md').read_bytes()).hexdigest(),page_count=len(reader.pages),pages=pages,scope='Textscanonly/fullpagecontextnotyetreviewed')
(P/'scan.json').write_text(json.dumps(out,indent=2)+'\n')
print('PAGES',len(reader.pages),'MATCHED',len(pages))
