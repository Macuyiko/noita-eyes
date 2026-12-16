"""Record completed manual text review; independently reconstruct artifact coverage."""
import csv
import hashlib
import io
import json
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
OLD = P.parent / 'interview_audio'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding='utf8'))
manifest = read(P / 'manifest.json')
for name, digest in manifest['bindings'].items():
    assert sha(ROOT / name) == digest, name
audit = read(OLD / 'audit.json')
assert audit['status'] == 'PASS_AUDIO_ARTIFACT_COVERAGE_AUDIT'
for name, digest in audit['hashes'].items():
    assert sha(OLD / name) == digest, name
index = read(OLD / 'index.json')
transcription = read(OLD / 'transcription.json')
segments = []
for block in transcription['blocks']:
    assert sha(OLD / block['file']) == block['sha256']
    raw = read(OLD / block['file'])
    for s in raw['segments']:
        segments.append(dict(id=len(segments), block=block['index'],
            start=raw['audio_start_seconds'] + s['start'],
            end=raw['audio_start_seconds'] + s['end'],
            **{k: s[k] for k in ('text', 'avg_logprob', 'no_speech_prob', 'compression_ratio')}))
assert segments == index['segments'] and len(segments) == 1324
previous = set()
for context in index['contexts']:
    ids = [s['id'] for s in segments if s['end'] >= context['start'] and s['start'] <= context['end']]
    assert ids == context['segment_ids']
    assert sha(OLD / context['file']) == context['sha256']
    previous.update(ids)
assert read(OLD / 'REVIEW.json')['reviewed_context_ids'] == list(range(20))
remaining = sorted(set(range(1324)) - previous)
runs = []
for i in remaining:
    if runs and runs[-1][-1] + 1 == i:
        runs[-1].append(i)
    else:
        runs.append([i])
neighbors = {i for run in runs for i in (run[0]-1, run[-1]+1) if 0 <= i < 1324} - set(remaining)
assert sorted(previous) == manifest['old_reviewed_segment_ids']
assert remaining == manifest['remaining_segment_ids'] and runs == manifest['contiguous_runs']
assert sorted(neighbors) == manifest['boundary_neighbor_ids']
groups = [[]]
words = 0
for i in sorted(set(remaining) | neighbors):
    size = len(segments[i]['text'].split())
    if groups[-1] and words + size > 1800:
        groups.append([])
        words = 0
    groups[-1].append(i)
    words += size
assert len(groups) == len(manifest['bundles']) == 7
topics = [
    'Play styles, Sisu, speed/pacifist runs, perks and balancing.',
    'Play styles, emergent perks, world boundaries and generic magician false-solution theory. No admission of Eyes misdirection.',
    'World boundaries, early access, modding and personal wand/loadout files, perks and liquids. No Eyes link for loadout files.',
    'Balance changes, orbs and boss scaling, watching streams, modding, restart debugging, achievements and jetpack origin.',
    'Movement decisions, prototypes, physics/permadeath, Soldat and Finnish game influences.',
    'Pixel art, simulation performance, wand systems, floating-point design and physical interactions. Generic number discussion is not a cipher rule.',
    'Player-induced crashes, autosave/save-scumming, spoiler rewards and hypothetical connected worlds.'
]
review = []
for j, (ids, bundle) in enumerate(zip(groups, manifest['bundles'])):
    assert bundle['id'] == j and bundle['segment_ids'] == ids
    expected = ''.join(f"[{i} {segments[i]['start']:.2f}:{segments[i]['end']:.2f}] {segments[i]['text']}\n" for i in ids)
    assert (P / bundle['file']).read_text(encoding='utf8') == expected
    assert sha(P / bundle['file']) == bundle['sha256']
    assert bundle['words'] == sum(len(segments[i]['text'].split()) for i in ids)
    review.append(dict(bundle_id=j, sha256=bundle['sha256'], segment_ids=ids,
        recorded_read_complete=True, topics=topics[j], eyes_specific_candidates=[]))
assert sum(len(segments[i]['text'].split()) for i in remaining) == manifest['remaining_words'] == 10824
assert len(previous) == 708 and len(remaining) == 616 and len(neighbors) == 38
assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
result = dict(status='RECORDED_COMPLETE_REMAINDER_TEXT_REVIEW', bundles=review,
    manual_review_scope='All seven bundles read by agent; bundle03 reread in two parts after truncated display. Software cannot verify reading or ASR truth.',
    previous_segments=708, newly_reviewed_segments=616, boundary_neighbors=38,
    union_segments=1324, admitted_cipher_constraints=0,
    auditory_verification=False, speaker_verification=False,
    limitation='No explicit Eyes construction clue found in this machine text. Not proof of absence in original speech; no cipher exclusion or solution.')
(P / 'REVIEW.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf8')
receipt = dict(status='PASS_REMAINDER_ARTIFACT_COVERAGE', segments=1324,
    original_blocks=len(transcription['blocks']), remaining_segments=616,
    manifest_sha256=sha(P / 'manifest.json'), review_sha256=sha(P / 'REVIEW.json'),
    checker_sha256=sha(Path(__file__)), corpus_sha256=sha(ROOT / 'data/corpus.json'),
    scope='Artifact integrity and complete segment coverage, not human reading, ASR wording, speaker identity or cipher evidence.')
(P / 'audit.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf8')
print(json.dumps(receipt))
