"""Artifact/coverage audit, explicitly not speech or speaker authentication."""
import copy,hashlib,json,math,re,xml.etree.ElementTree as ET
from pathlib import Path
import av,numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def source_check(acquisition):
    assert acquisition['status']=='DOWNLOADED' and acquisition['status_code']==200 and acquisition['bytes']==(P/'episode.mp3').stat().st_size==87721737 and acquisition['sha256']==sha(P/'episode.mp3')
    assert acquisition['requested_url']=='https://traffic.libsyn.com/secure/thespelunkyshowlike/SSepITD5.mp3?dest-id=790494' and acquisition['final_url'].startswith('https://content.libsyn.com/') and acquisition['downloader_sha256']==sha(P/'acquire.ps1')
def coverage_check(report):
    assert report['status']=='COMPLETE_MACHINE_ASR' and report['audio_sha256']==sha(P/'episode.mp3') and report['acquisition_sha256']==sha(P/'acquisition.json') and report['code_sha256']==sha(P/'transcribe.py') and report['protocol_sha256']==sha(P/'PROTOCOL.md') and report['sample_rate']==16000 and report['samples']/16000==report['duration_seconds'] and len(report['blocks'])==math.ceil(report['duration_seconds']/300)
    assert report['options']=={'language':'en','task':'transcribe','temperature':0.0,'beam_size':5,'condition_on_previous_text':False,'initial_prompt':None,'verbose':None,'fp16':True} and report['block_seconds']==300
    for j,b in enumerate(report['blocks']):
        assert b['index']==j and b['start_sample']==j*300*16000 and b['end_sample']==min(report['samples'],(j+1)*300*16000) and b['file']==f'block{j:03d}.json' and sha(P/b['file'])==b['sha256']
        raw=json.loads((P/b['file']).read_text());assert raw['audio_start_seconds']==b['start_sample']/16000 and raw['audio_end_seconds']==b['end_sample']/16000 and raw['block_index']==j and raw['audio_sha256']==report['audio_sha256'] and raw['language']=='en'
        assert all(s['start']<=s['end'] and s['start']>=0 for s in raw['segments']);assert all(a['start']<=z['start'] for a,z in zip(raw['segments'],raw['segments'][1:]))
def context_check(index):
    terms=('eye','eyes','cipher','encrypt','decrypt','code','puzzle','secret','card','deck','unsolved','solve','mystery','mysteries','datamin');assert index['terms']==list(terms);hits=[];intervals=[(0,min(180,index['total_seconds'])),(max(0,index['total_seconds']-180),index['total_seconds'])]
    for s in index['segments']:
        matched=[t for t in terms if t in ''.join(s['text'].lower().split())]
        if matched:hits.append({'segment_id':s['id'],'terms':matched});intervals.append((max(0,s['start']-60),min(index['total_seconds'],s['end']+60)))
    assert hits==index['hits'];merged=[]
    for start,end in sorted(intervals):
        if merged and start<=merged[-1][1]:merged[-1][1]=max(end,merged[-1][1])
        else:merged.append([start,end])
    assert len(index['contexts'])==len(merged) and math.isclose(index['context_seconds'],sum(b-a for a,b in merged))
    for j,((start,end),c) in enumerate(zip(merged,index['contexts'])):
        selected=[s for s in index['segments'] if s['end']>=start and s['start']<=end];assert c['id']==j and c['start']==start and c['end']==end and c['segment_ids']==[s['id'] for s in selected] and c['sha256']==sha(P/c['file']);expected='\n'.join('[%.2f:%.2f] %s'%(s['start'],s['end'],s['text']) for s in selected)+'\n';assert (P/c['file']).read_text(encoding='utf8')==expected
def main():
    acquisition=json.loads((P/'acquisition.json').read_text(encoding='utf-8-sig'));source_check(acquisition);report=json.loads((P/'transcription.json').read_text());coverage_check(report);index=json.loads((P/'index.json').read_text());assert index['transcription_sha256']==sha(P/'transcription.json') and index['indexer_sha256']==sha(P/'index.py') and index['lineage_sha256']==sha(P/'lineage.json');context_check(index)
    assert report['versions']['torch']=='2.9.0+cu128' and report['versions']['openai-whisper']=='20250625' and report['versions']['av']=='16.0.1' and report['model']=='turbo' and sha(P/'models'/Path(report['model_url']).name)==report['checkpoint_sha256']==report['model_url'].split('/')[-2]
    # Repeat decoding/hash using streaming frame bytes rather than concatenation.
    container=av.open(str(P/'episode.mp3'));resampler=av.AudioResampler(format='fltp',layout='mono',rate=16000);roll=hashlib.sha256();count=0
    for frame in container.decode(audio=0):
        for converted in resampler.resample(frame):
            value=converted.to_ndarray().astype('<f4').ravel();assert np.isfinite(value).all();roll.update(value.tobytes());count+=len(value)
    for converted in resampler.resample(None):value=converted.to_ndarray().astype('<f4').ravel();roll.update(value.tobytes());count+=len(value)
    container.close();assert count==report['samples'] and roll.hexdigest()==report['decoded_float32le_sha256']
    feedpath=ROOT/'experiments/interview_sources/resources/A07.body';lineage=json.loads((P/'lineage.json').read_text());assert lineage['cached_feed_sha256']==sha(feedpath);feed=ET.parse(feedpath);item=next(x for x in feed.iter('item') if x.findtext('link')==lineage['link']);assert lineage['selected_item_sha256']==hashlib.sha256(ET.tostring(item,encoding='utf8')).hexdigest() and lineage['enclosure']==item.find('enclosure').attrib and lineage['enclosure']['url']==acquisition['requested_url'] and int(lineage['enclosure']['length'])==acquisition['bytes'] and lineage['duration']=='02:01:21' and abs(report['duration_seconds']-7281)<2
    # Rebuild every indexed segment from immutable individual ASR blocks.
    rebuilt=[];timestamp_flags=[]
    for b in report['blocks']:
        raw=json.loads((P/b['file']).read_text());base=b['start_sample']/16000
        for s in raw['segments']:
            v={'id':len(rebuilt),'block':b['index'],'start':base+s['start'],'end':base+s['end'],'text':s['text'],'avg_logprob':s['avg_logprob'],'no_speech_prob':s['no_speech_prob'],'compression_ratio':s['compression_ratio']};rebuilt.append(v)
            if v['end']>b['end_sample']/16000+1:timestamp_flags.append(v['id'])
    assert rebuilt==index['segments'];original=(P/'transcribe_startup_failure.py').read_text();assert original.replace("encoding='utf8-sig'","encoding='utf-8-sig'")==(P/'transcribe.py').read_text();failure=json.loads((P/'STARTUP_FAILURE.json').read_text());assert failure['exit_code']==1 and failure['error']=='LookupError: unknown encoding: utf8-sig'
    negatives=0
    for kind in range(3):
        try:
            if kind==0:bad=copy.deepcopy(acquisition);bad['sha256']='0'*64;source_check(bad)
            elif kind==1:bad=copy.deepcopy(report);bad['blocks']=bad['blocks'][:-1];coverage_check(bad)
            else:bad=copy.deepcopy(index);bad['contexts'][0]['segment_ids'].append(999999);context_check(bad)
        except AssertionError:negatives+=1
    assert negatives==3
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    files=('PROTOCOL.md','acquire.ps1','acquisition.json','acquisition_context.json','transcribe.py','transcribe_startup_failure.py','STARTUP_FAILURE.json','environment.txt','transcription.json','index.py','index.json','lineage.json','check.py')
    out={'status':'PASS_AUDIO_ARTIFACT_COVERAGE_AUDIT','audio_bytes':acquisition['bytes'],'decoded_samples':count,'duration_seconds':report['duration_seconds'],'blocks':len(report['blocks']),'segments':len(rebuilt),'keyword_segments':len(index['hits']),'contexts':len(index['contexts']),'context_seconds':index['context_seconds'],'timestamp_flags':timestamp_flags,'negative_cases':negatives,'hashes':{n:sha(P/n) for n in files},'audio_sha256':sha(P/'episode.mp3'),'scope':'Integrity/lineage/complete processing coverage only, not ASR words/speakers/intent authentication. No ciphertext fit, recovered key or solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
