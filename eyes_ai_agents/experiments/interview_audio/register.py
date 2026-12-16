"""Record a source-access/ASR coverage result, never ASR as creator truth."""
import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());review=json.loads((P/'REVIEW.json').read_text());t=json.loads((P/'transcription.json').read_text())
    assert a['status']=='PASS_AUDIO_ARTIFACT_COVERAGE_AUDIT' and review['status']=='NO_USABLE_EYES_CONSTRAINT_ADMITTED_FROM_ASR_REVIEW'
    for n,h in a['hashes'].items():assert sha(P/n)==h
    assert review['reviewed_context_ids']==list(range(20)) and not review['direct_auditory_verification'] and review['secondary_model_passes']==0
    text='''# N178: unheard interview recovered as machine text; no Eyes constraint admitted

The original-feed-linked audio for Eggplant Into the Depths: Noita Part5 is now
downloaded and completely processed by local ASR. This resolves N64's audio
access/processing gap, not the accuracy or speaker-authentication gap. No
mechanism, language, key, plaintext crib or construction constraint is admitted.

One original episode/source chain, selected by exact cached RSS enclosure:
https://traffic.libsyn.com/secure/thespelunkyshowlike/SSepITD5.mp3?dest-id=790494
The original page is https://eggplant.show/into-the-depths-noita-part-5 . Its
current web-tool request timed out; this failure is preserved as UNKNOWN.
The cached publisher feed gives2020-05-29,episode14623841 and02:01:21; these
are metadata, not authenticated original2020 audio bytes or creator testimony.
Current HTTPS media retrieval uses default Windows certificate validation,
one explicit GET with automatic redirects. Requested/final URLs are recorded;
complete redirect-hop history is unavailable. HTTP200 audio/mpeg bytes87721737
match the cached feed's enclosure size. SHA256
18e04bfde9f49211e8b42f5dd323ed08f2ded038d233ca04ca2b296c68b68b88.

Local decoding gives116485643 mono16k float32 samples,7280.3526875seconds.
Whisper turbo processes all25 contiguous nonoverlapping blocks in384.391seconds,
using English,temperature0,beam5,no prior-text conditioning and no expected
quotation/cipher prompt. All1324 resulting machine segments are retained.
Model/checkpoint/code/options/package hashes and block coverage bind the run.
Pinned PyTorch2.9.0CUDA12.8,openai-whisper20250625,PyAV16.0.1; full environment
freeze retained. Standard ASR libraries executed locally, no remote audio upload
or foreign cipher code. The optional second-model pass was NOTused.

Before any ASR result, contiguous300sec processing/checkpoint details were
specified in the protocol after acquisition. The1800sec safety check was not
reached. An initial invocation failed BEFORE decoding/model download on a bad
Python codec spelling utf8-sig. That original program and failure are preserved;
the subsequent invocation corrects only that spelling to utf-8-sig. This is not
described as the failed original invocation passing or as a second ASR pass.

The fixed keyword index has53 matching segments and20 merged context windows,
including introduction/end. All20 contexts were read as MACHINE TEXT, covering
3767.5726875seconds of requested windows, about51.75percent of the audio. The
rest was processed/searched automatically, not manually read or listened to.
Some hits are false positives caused by joining whitespace-separated words;
the original index/outcomes are retained without post-outcome filter changes.
Missed or mistranscribed words, especially names and homophones, remain possible.

| Approximate audio time | Machine-text topic | Admission boundary |
|---|---|---|
| 19:13..21:20 | Magician false-solution theory and general game design | No explicit Eyes recipe or connection identified |
| 26:44..30:21 | Discovery and general secrets/world design | No Eyes key/language/self-containedness constraint identified |
| 111:11..113:36 | Packaged game-data encryption, proposed hacker leaderboard and message-discovery patch | No explicit Eyes link, algorithm/mode/key identified; not save-file AES identification |

These descriptions are tentative paraphrases of ASR, not direct quotations or
authenticated individual speech. The late passage cannot be promoted into a
claim that all game secrets, the Eyes solution, or a save cipher key are in
the data files. Generic design/magic/card interests cannot identify a cipher.
REVIEW.json records every context classification and limits. No verbatim
full transcript is presented as an endorsed publisher transcript.

Offline audit checks audio/source/feed lineage and hashes, package/checkpoint
bindings, every completed block and segment index/context, original-startup-code
correction, and repeated STREAMING decoding/sample hash rather than producer
concatenation. Wrong source hash, missing processing block and invented context
membership are rejected. This verifies artifact integrity and full processing,
NOT ASR word accuracy, speaker attribution, historical authenticity or intent.
There are no timestamp-overrun flags beyond the audit tolerance.

No new source search queries, contact, logged-in access, account changes, game
execution or ciphertext fitting. Two official tooling docs were opened/searched;
they are not Noita evidence. Sole data/corpus.json remains unchanged all1036
symbols. Cipher coordinates remain zero-based/header-inclusive/half-open;
audio positions here are explicitly seconds. All actual ciphertext previously
exposed. N64/N65/N160 original results/budgets and access failures remain unchanged.
No globally absent dialogue, cipher-family exclusion or solution is claimed.

| Artifact | SHA256 |
|---|---|
'''
    names=list(a['hashes'])+['audit.json','REVIEW.json']
    for n in names:text+=f'| {n} | {sha(P/n)} |\n'
    text+='| episode.mp3 | '+a['audio_sha256']+' |\n| decoded_float32le | '+t['decoded_float32le_sha256']+' |\n| model checkpoint | '+t['checkpoint_sha256']+' |\n| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N177'
    scope='N64unheard ORIGINALfeedlinkedepisode14623841 media recovered:1explicitHTTPSGET/200/defaultWindowsTLS/finalURLonly/nofullredirecthistory/87721737bytes matchingcachedfeedsize. Full7280.3526875sec/116485643mono16k samples LOCALWhisperturbo ASR25blocks1324segments384.391sec/options-hashesbound; ZEROword-speaker-authentication/directlistening. ALL20keywordcontexts53hits/3767.57sec(~51.75percent) machineTEXTread; remaindersearchedNOTmanual. Tentativegenericmagic/worlddiscovery/gameDATAencryption-message-leaderboardpatch passages NOexplicitEyesconstraintadmitted; NOTsaveAESkeylink. Originalindexfalsejoined-wordhitsretained. Artifactlineage/streamingdecode/blockcoverage/3negativesPASS NOTspeechtruth. PRE-ASRstartupcodecerrorpreserved+one-spellingcorrectednewinvocation/noparameterretune/secondarypass0. CurrentpagewebtimeoutUNKNOWN;2officialtoolingdocsNOTEyes/noqueries-uploads-contact-fits-cribs. Solefull1036unchanged/previouslyexposed/nohistoricalkey-language-meaning-solution. AuditSHA256'+sha(P/'audit.json')+'.'
    row=['N178','Original developer interview audio acquisition and bounded local machine-transcript context review','OBSERVED',scope,'experiments/interview_audio/RESULTS.md','Explicit Eyes-specific source-audio/context with speaker and wording verification, or substantively different calibrated cryptanalysis; not generic magic/encryption talk as Eyes method, machine transcript as verbatim/attributed truth, or keyword absence as absent dialogue.']
    buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
    for line in pins.splitlines(keepends=True):
        if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
        updated.append(line)
    assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
    ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N178: audio processing gap resolved, no Eyes constraint admitted; unsolved.')
if __name__=='__main__':main()
