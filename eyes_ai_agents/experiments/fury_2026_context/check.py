import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    r=json.loads((HERE/'receipt.json').read_text(encoding='utf-8'))
    for name,record in r['files'].items():
        p=HERE/name;assert p.stat().st_size==record['bytes'] and sha(p)==record['sha256']
    assert sha(ROOT/'data/corpus.json')==r['corpus_sha256']
    m=json.loads((HERE/'RI9DDwTVcBI.info.json').read_text(encoding='utf-8'))
    assert m['id']==r['video_id']=='RI9DDwTVcBI'
    assert m['webpage_url']==r['official_url']=='https://www.youtube.com/watch?v=RI9DDwTVcBI'
    assert m['uploader']==r['uploader']=='FuryForged'
    assert m['channel_id']==r['channel_id']=='UCqsUgsQ7F4bkv3kbyP36kmg'
    assert m['upload_date']==r['metadata_upload_date']=='20260714'
    assert m['duration']==r['duration_seconds']==2429
    assert not m.get('subtitles') and 'en' in m['automatic_captions']
    raw=json.loads((HERE/'RI9DDwTVcBI.en.json3').read_text(encoding='utf-8'))
    rebuilt=[]
    for e in raw['events']:
        if not e.get('segs'):continue
        parts=[segment.get('utf8','') for segment in e['segs']]
        rebuilt.append({'t':e.get('tStartMs',0)/1000,'text':''.join(parts).strip()})
    assert rebuilt==json.loads((HERE/'indexed_events.json').read_text(encoding='utf-8'))
    assert all(0<=e['t']<=2429 for e in rebuilt)
    contexts=json.loads((HERE/'contexts.json').read_text(encoding='utf-8'))
    expected=[('developer_attributed_excerpt',80.8,103.28),('uploader_narration',103.28,125),('difficulty_question_answer',515,537)]
    assert [(c['role'],*c['seconds']) for c in contexts]==expected
    text=[]
    for c in contexts:
        a,b=c['seconds']
        entries=[{'event_index':i,**e} for i,e in enumerate(rebuilt) if a<=e['t']<b and e['text']]
        assert entries==c['events'];text.append(' '.join(e['text'] for e in entries).lower())
    assert 'contain a message' in text[0] and 'meaningless' in text[0]
    assert 'encrypted message' not in text[0] and 'encrypted message' in text[1]
    assert 'square root of minus one' in text[2] and "i don't know at all" in text[2]
    # These flags are scope restrictions, not proof of the speaker/semantics.
    assert all(r[k] is False for k in ['media_downloaded','audio_listened','speaker_authenticated','cipher_constraint_admitted'])
    result={'status':'PASS','receipt_sha256':sha(HERE/'receipt.json'),'checker_sha256':sha(Path(__file__)),
            'events':len(rebuilt),'reviewed_contexts':len(contexts),'audio_or_identity_authentication':False,
            'scope':'Raw caption/event/window integrity, original metadata and explicit narration/excerpt partition. No hearing verification or historical-speaker authentication.'}
    (HERE/'check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))

if __name__=='__main__':main()
