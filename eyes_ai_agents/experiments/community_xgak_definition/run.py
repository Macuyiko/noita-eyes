import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()

def main():
    corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes());assert sum(map(len,corpus['full'].values()))==1036
    sources=[
      dict(name='Home',url='https://github.com/Lymm37/eye-messages/wiki',cache='home.txt',date='Dec 23, 2025',anchors=['Assuming the eyes are','our current best guess','plaintext alphabet']),
      dict(name='XGAK',url='https://github.com/Lymm37/eye-messages/wiki/Extended-Group-Autokey-(XGAK)',cache='definitions.txt',date='Dec 24, 2025',anchors=['fixed permutation','fixed position','same permutation for multiple cards']),
      dict(name='GAK',url='https://github.com/Lymm37/eye-messages/wiki/Group-Autokey-(GAK)',cache='definitions.txt',date='Dec 6, 2025',anchors=['The plaintext mapping','The ciphertext mapping','An initial state']),
      dict(name='Deck Cipher',url='https://github.com/Lymm37/eye-messages/wiki/Deck-Cipher',cache='deck_detail.txt',date='Nov 13, 2025',anchors=['apply the shuffle associated','top of the deck','small amount']),
      dict(name='No Doubles',url='https://github.com/Lymm37/eye-messages/wiki/No-Doubles',cache='no_doubles.txt',date='Nov 9, 2025',anchors=['There are no doubled ciphertext symbols','selecting the','permutations']),
    ]
    for source in sources:
        data=(P/source['cache']).read_bytes();text=data.decode();assert source['date'] in text
        for anchor in source['anchors']:assert anchor in text,(source['name'],anchor)
        source.update(cache_sha256=sha(data),cache_bytes=len(data),kind='rendered_web_tool_text_not_raw_HTTP')
    receipt=dict(status='COMPLETE_BOUNDED_LOOKUP',corpus_sha256=sha(corpuspath.read_bytes()),corpus_cells=1036,corpus_fits=0,
      queries=['Lymm XGAK Noita cipher','Noita XGAK encoder generator','Noita GAK "Lymm"','"XGAK" "permutation"'],distinct_primary_pages=5,primary_open_requests=6,
      caches={p:sha((P/p).read_bytes()) for p in ['search.txt','home.txt','definitions.txt','no_doubles.txt','deck_detail.txt']},sources=sources,
      identified='general fixed-per-input permutation and output-head framework',not_identified=['actual Eyes plaintext alphabet','actual Eyes update permutations','actual Eyes output heads','actual Eyes initial-state/header policy','actual Eyes language'],
      source_executed=False,remote_actions=False,optional_specific_recipe_question_sent=True,
      code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()))
    (P/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:receipt[k] for k in ['status','distinct_primary_pages','primary_open_requests','corpus_fits','identified','not_identified']},indent=2))

if __name__=='__main__':main()
