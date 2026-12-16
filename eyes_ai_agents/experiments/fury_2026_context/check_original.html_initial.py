import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def events(path):
    r=json.loads(path.read_text(encoding='utf-8'));out=[]
    for e in r['events']:
        if e.get('segs'):out.append({'t':e.get('tStartMs',0)/1000,'text':''.join(s.get('utf8','') for s in e['segs']).strip()})
    return out
def main():
    r=json.loads((HERE/'original_receipt.json').read_text(encoding='utf-8'))
    for name,v in r['files'].items():
        p=HERE/name;assert p.stat().st_size==v['bytes'] and sha(p)==v['sha256']
    assert sha(ROOT/'data/corpus.json')==r['corpus_sha256']
    frame=json.loads((HERE/'full_frame_receipt.json').read_text())
    assert frame['status']=='FRAME_SAVED' and frame['timestamp_seconds']==90 and frame['format_id']=='299'
    assert frame['width']==1920 and frame['height']==1080
    assert sha(HERE/frame['path'])==frame['sha256']
    for vid,indexfile in [('huMHQGr8PgM','original_indexed_events.json'),('ItzQh6K3hP8','older_clip_events.json')]:
        es=events(HERE/(vid+'.en.json3'));assert es==json.loads((HERE/indexfile).read_text(encoding='utf-8'))
        m=json.loads((HERE/(vid+'.info.json')).read_text(encoding='utf-8'))
        assert m['id']==vid and not m.get('subtitles') and 'en' in m['automatic_captions']
        if vid=='huMHQGr8PgM':
            assert m['uploader']=='Roguelike Celebration' and m['upload_date']=='20211023' and m['duration']==1825
        else:
            assert m['uploader']=='FuryForged' and m['upload_date']=='20220801' and m['duration']==420
            assert 'Arvi Teikari, Hempuli' in m['description'] and 'Roguelike Celebration' in m['description']
            context=[{'index':i,**e} for i,e in enumerate(es) if 290<=e['t']<420 and e['text']]
            assert context==json.loads((HERE/'older_clip_context.json').read_text(encoding='utf-8'))
            text=' '.join(e['text'] for e in context).lower()
            assert 'contain a message' in text and 'meaningless' in text
            assert 'square root of minus one' in text and "i don't know at all" in text
    official=(HERE/'event2021.html').read_text(encoding='utf-8')
    assert 'Arvi Teikari' in official and 'Why Noita Became a Roguelite' in official
    assert r['event_url']=='https://www.roguelike.club/event2021.html' and r['event_status']==200
    assert all(r[k] is False for k in ('face_identification','audio_listened','full_unedited_interview_authenticated','cipher_rule_admitted'))
    out={'status':'PASS','original_receipt_sha256':sha(HERE/'original_receipt.json'),'checker_sha256':sha(Path(__file__)),
         'scope':'Exact native-frame/source hashes, two caption indexes and contextual window, uploader/description/event text. Textual visual-label observation manual; no face/voice or full-session authentication.'}
    (HERE/'original_check.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
if __name__=='__main__':main()
