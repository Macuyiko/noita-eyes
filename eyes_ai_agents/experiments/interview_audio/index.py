"""Index completed machine transcription, retaining exact keyword context."""
import hashlib,json,re,xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
TERMS=('eye','eyes','cipher','encrypt','decrypt','code','puzzle','secret','card','deck','unsolved','solve','mystery','mysteries','datamin')
def main():
    report=json.loads((P/'transcription.json').read_text());assert report['status']=='COMPLETE_MACHINE_ASR';segments=[]
    for block in report['blocks']:
        path=P/block['file'];assert sha(path)==block['sha256'];raw=json.loads(path.read_text());base=raw['audio_start_seconds']
        for segment in raw['segments']:
            segments.append({'id':len(segments),'block':block['index'],'start':base+segment['start'],'end':base+segment['end'],'text':segment['text'],'avg_logprob':segment['avg_logprob'],'no_speech_prob':segment['no_speech_prob'],'compression_ratio':segment['compression_ratio']})
    hits=[];intervals=[(0,min(180,report['duration_seconds'])),(max(0,report['duration_seconds']-180),report['duration_seconds'])]
    for segment in segments:
        words=[t for t in TERMS if t in re.sub(r'\s+','',segment['text'].lower())]
        if words:hits.append({'segment_id':segment['id'],'terms':words});intervals.append((max(0,segment['start']-60),min(report['duration_seconds'],segment['end']+60)))
    merged=[]
    for start,end in sorted(intervals):
        if merged and start<=merged[-1][1]:merged[-1][1]=max(end,merged[-1][1])
        else:merged.append([start,end])
    contexts=[]
    for j,(start,end) in enumerate(merged):
        chosen=[s for s in segments if s['end']>=start and s['start']<=end];text='\n'.join(f"[{s['start']:.2f}:{s['end']:.2f}] {s['text']}" for s in chosen);name=f'context{j:02d}.txt';(P/name).write_text(text+'\n',encoding='utf8');contexts.append({'id':j,'start':start,'end':end,'segment_ids':[s['id'] for s in chosen],'file':name,'sha256':sha(P/name)})
    source=ROOT/'experiments/interview_sources/resources/A07.body';feed=ET.parse(source);item=next(x for x in feed.findall('./channel/item') if x.findtext('link')=='https://eggplant.show/into-the-depths-noita-part-5');enclosure=item.find('enclosure');assert enclosure.attrib['url']==json.loads((P/'acquisition.json').read_text(encoding='utf-8-sig'))['requested_url'];lineage={'cached_feed_sha256':sha(source),'selected_item_sha256':hashlib.sha256(ET.tostring(item,encoding='utf8')).hexdigest(),'title':item.findtext('title'),'pubDate':item.findtext('pubDate'),'link':item.findtext('link'),'enclosure':enclosure.attrib,'duration':item.findtext('{http://www.itunes.com/dtds/podcast-1.0.dtd}duration'),'boundary':'Current served media linked by cached original feed; not authenticated original2020 audio bytes or speaker identities.'};(P/'lineage.json').write_text(json.dumps(lineage,indent=2)+'\n')
    out={'status':'MACHINE_INDEX_ONLY','segments':segments,'terms':TERMS,'hits':hits,'contexts':contexts,'context_seconds':sum(end-start for start,end in merged),'total_seconds':report['duration_seconds'],'transcription_sha256':sha(P/'transcription.json'),'indexer_sha256':sha(Path(__file__)),'lineage_sha256':sha(P/'lineage.json'),'warning':'No speaker attribution or word accuracy validated. Keyword absence is not dialogue absence.'};(P/'index.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'segments':len(segments),'hits':len(hits),'contexts':len(contexts),'context_seconds':out['context_seconds'],'total_seconds':out['total_seconds']}));print(json.dumps([{'id':s['id'],'start':s['start'],'text':s['text']} for s in segments if any(h['segment_id']==s['id'] for h in hits)],ensure_ascii=False))
if __name__=='__main__':main()
