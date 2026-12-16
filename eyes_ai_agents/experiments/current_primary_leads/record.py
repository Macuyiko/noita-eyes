"""Record bounded rendered-source triage; no network or cipher fitting."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;OUT=HERE/'results';ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
texts={f:read(OUT/f) for f in ['search.json','open.json','read_more.json']};assert all(isinstance(s,str) for s in texts.values())
pages=[dict(url='https://github.com/mvelzel/eye-vibe',judgment='Author disclaims plaintext; header/factoradic structure is an inspectable follow-up lead, not authenticated construction or body decoding.'),
       dict(url='https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/main/README.md',judgment='Author disclaims solve; own mapping/impossibility/family judgments not adopted here.'),
       dict(url='https://github.com/trapperl/noita-eye-puzzle',judgment='Known N78source revisited; author disclaims solve. Broad family/header/exclusivity claims not locally inherited.'),
       dict(url='https://steamcommunity.com/app/881100/discussions/0/4852155152090234980/',judgment='Original title claims solve, but author withholds evidence; no inspectable mechanism/key/plaintext supplied in viewed post.')]
for p in pages:assert p['url'] in texts['open.json']
anchors={'mvelzel_no_plaintext':'does not claim a plaintext','mvelzel_factoradic':'factoradic','mvelzel_control_count':'12,096',
         'mvelzel_no_body':'not as a body decoder','hans_no_solve':"doesn't claim to have solved anything",'trapperl_no_solve':'It did not solve the puzzle.',
         'steam_no_method':'no i wont tell you, kbye.'}
combined='\n'.join(texts.values());assert all(v in combined for v in anchors.values())
lead=dict(url='https://github.com/mvelzel/eye-vibe/blob/main/docs/discord-factoradic-audit-2026-07-22.md',status='UNVERIFIED_FOLLOWUP_NOT_OPENED_IN_N96',
          claim_scope='Finite header-permutation relations and graph-conditioned enumeration claimed; body remains undecoded.',
          reason='A specific finite construction/metadata claim can be independently rebuilt, unlike another unrestricted solver encoding.')
queries=['"Noita" "eyes" "solved" cipher github','site:github.com "Noita" "eyes" "plaintext"','site:github.com/trapperl/noita-eye-puzzle','site:github.com "Noita" "eyes" "decrypt"']
report=dict(experiment='N96',search_queries=queries,unique_primary_pages=4,open_requests=10,pages=pages,literal_anchors=anchors,lead=lead,
    usable_full_decoder_found=False,authenticated_creator_construction_found=False,actual_cipher_fits=0,foreign_execution=False,solution_claim=False,
    transcript_hashes={f:sha(OUT/f) for f in texts},protocol_sha256=sha(HERE/'PROTOCOL.md'),recorder_sha256=sha(__file__),
    corpus_sha256=sha(ROOT/'data/corpus.json'),retention='4initial page views saved;3intermediate cached line views were displayed without JSONcapture, then same3page references repeated and saved. Count all10open requests,4uniqueURLs. No new URL/query on replay.',
    limitations='Rendered tool outputs, not raw HTTP/commit bytes/authorship. Partial page windows only, not whole repos or exhaustive public status. No freshness-since-N78 claim. Remote instructions ignored.')
with (OUT/'report.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
print('N96fourqueries/fourprimarypages;noinspectablefulldecoder;oneunverifiedfactoradicfollowuplead.')
