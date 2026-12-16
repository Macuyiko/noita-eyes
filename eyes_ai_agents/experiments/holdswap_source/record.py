"""Receipt/context audit of the original mechanism proposal; no cipher search."""
import copy,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(i):
    x=json.loads((P/f'open{i}.json').read_text());return x if isinstance(x,str) else json.dumps(x,ensure_ascii=False)
def segment(text,url):
    # Bind URL to its own rendered response section, not another search result.
    sections=text.split('--------------------------------------------------------------------------------')
    matches=[s for s in sections if f'({url})' in s and 'Source: open(' in s]
    assert len(matches)==1;return matches[0]
URL='https://steamcommunity.com/app/881100/discussions/0/4700161534027181070/?ctp=2&l=english'
ROOTURL='https://steamcommunity.com/app/881100/discussions/0/4700161534027181070/'
claims=[
 {'cache':1,'url':URL,'needle':'Aug 3, 2025 @ 6:08am','meaning':'Rendered post16 date; not authenticated historical timestamp.'},
 {'cache':1,'url':URL,'needle':'-Part A is the "classical" part, which is that, like you say, the cipher alphabet rotates.','meaning':'Rotation is part of the proposed mechanism; schedule and amount not specified in this passage.'},
 {'cache':1,'url':URL,'needle':'Each plaintext character has a "hold" box containing one ciphertext character. Whenever a ciphertext character is used, it is swapped with the ciphertext character in the "hold" box of the plaintext character it was used to encipher.','meaning':'Original proposal explicitly identifies per-plaintext box and swap partner, not a complete initialized encoder.'},
 {'cache':1,'url':URL,'needle':'The ciphertext alphabet is actually 82 characters long, and the 83rd character is kept in a "hold" box.','meaning':'This describes separately named single Holdswap; it does not specify the Array active/hold partition.'},
 {'cache':1,'url':URL,'needle':'If i were to obtain the full list of such words or sequences of words','meaning':'Author describes a prospective crib search, not an established source text or recovered key.'},
 {'cache':4,'url':ROOTURL,'needle':'My personal pet candidate is a cipher that rotates the cipher alphabet after every letter and permutes it after every word.','meaning':'Distinct simplesmiler suggestion, not a completed Holdswap rule or developer clue.'},
 {'cache':4,'url':ROOTURL,'needle':'There is still hope that it is a small-ish group with minor plaintext or ciphertext corruption','meaning':'Community conjecture, not a locally adopted group/corruption fact.'}
]
def check(claim):
    s=segment(read(claim['cache']),claim['url']);assert claim['needle'] in s
    if claim['cache']==1:assert 'Perseus' in s and '-Holdswap Array-' in s and '【23†#16】' in s
    else:assert 'simplesmiler' in s and 'Aug 2, 2025' in s
    return hashlib.sha256(s.encode()).hexdigest()
def main():
    checked=[]
    for c in claims:checked.append({**c,'section_sha256':check(c)})
    damages=0
    for key,value in [('needle','This is the verified Noita decoder.'),('url','https://example.invalid/holdswap'),('cache',3)]:
        bad=copy.deepcopy(claims[2]);bad[key]=value
        try:check(bad)
        except AssertionError:damages+=1
    assert damages==3
    queried=['"Holdswap" "Noita"','"Holdswap Array" cipher','"Holdswap Array" -site:steamcommunity.com','"Perseus" "Holdswap" cipher code','"noita" "hold" "Perseus" cipher -site:steamcommunity.com','"Holdswap Array" implementation OR algorithm OR github']
    attempts=[{'url':URL,'status':'RENDERED_PRIMARY_POST16'},
      {'url':ROOTURL+'?l=english','status':'UNKNOWN_TOOL_INACCESSIBLE'},
      {'url':ROOTURL+'?ctp=1&l=english','status':'UNKNOWN_TOOL_INACCESSIBLE'},
      {'url':ROOTURL,'status':'RENDERED_PRIMARY_COMMENTS1_15'},
      {'url':ROOTURL+'?ctp=1','status':'UNKNOWN_TOOL_INACCESSIBLE'}]
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    report={'status':'ORIGINAL_PROPOSAL_FOUND_EXECUTABLE_SEMANTICS_INCOMPLETE','queries':queried,'unique_url_opens':attempts,'same_page_clicks':1,'same_page_expanded_reads':1,'unused_unique_open_budget':5,'claims':checked,'damaged_claims_rejected':damages,'source_chains':1,'source_caches':{f'open{i}.json':sha(P/f'open{i}.json') for i in range(1,5)},'limitations':['Rendered tool responses, not raw HTTP/commit/timestamp authentication.','Initial search response not cached; exact six query strings recorded; later search responses mixed with opens in open2/open3.','Original proposal found; no complete initialization/rotation schedule/output/decode procedure established.','No code executed, corpus fits, plaintext identities, source probabilities, global exclusions or developer hints adopted.'],'protocol_sha256':sha(P/'PROTOCOL.md'),'code_sha256':sha(__file__),'corpus_sha256':sha(ROOT/'data/corpus.json')}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'claims':len(checked),'damage_cases':damages,'queries':len(queried),'unique_open_attempts':len(attempts)}))
if __name__=='__main__':main()
