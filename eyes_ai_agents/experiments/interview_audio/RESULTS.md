# N178: unheard interview recovered as machine text; no Eyes constraint admitted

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
| PROTOCOL.md | 068ce15023eb72c2f3bcf7d68501b089ccae0c2395812815d88dd249419c31ab |
| acquire.ps1 | 07d062fa2dd6cdf47ca7241f3439327eb0168598eb581fd4c801f665595ed879 |
| acquisition.json | 6ab058d06adeeb88e5c3c6766194530829417e55752a3698536e423f553a62a2 |
| acquisition_context.json | 3599765061319d2c975aa4c88d640ee400d5382c845b611a3d5cec8d73a2501d |
| transcribe.py | e56764b0f80e07f0321977f46dcc84e3342aeb75de1c1d0f13d00f3bf8f37433 |
| transcribe_startup_failure.py | f85dc205e5b86e5d47cdd3ae13f437ba1aad46595d1dee4d355171d35a68ad56 |
| STARTUP_FAILURE.json | 5a4b7107f2572d707d7d34c99540e48f9c9e64a1bb8523e465fa8ae6eaff0cde |
| environment.txt | 1e4e86160f5ab0e87218b79475e1ac61e55ce18fd5cafa002bfb2c27a8c3be86 |
| transcription.json | 6d49ec60f7b66a198eb1c2fe4d4fda04cde1e4569a0d4b96f3310ad11bae36c0 |
| index.py | ca6e5d8615752bc560d93eaddd4ba84a20a566e4c1489123d928535e92112749 |
| index.json | f4b78725c7454d985f5ea483e63204f38096b5f152aec400d7b65375e3ec2000 |
| lineage.json | 71eac76710fb5f4ff4d931bdea0152a2a6ff6b0ac5a995df7667605dd38a79b3 |
| check.py | 17ec0fc1a1e4fdfd848e3f5cb3e5f116b54772de219546c534c1fa8798207568 |
| audit.json | 945f37810bb29494ffd39ecb95239c2bc4f51e412ffa8639a8431a1db03f2826 |
| REVIEW.json | 2218cf97c111a031c96c3780d064d068215ab4b8b0b866bccde239035e74f1c6 |
| episode.mp3 | 18e04bfde9f49211e8b42f5dd323ed08f2ded038d233ca04ca2b296c68b68b88 |
| decoded_float32le | cd8f0fe83010e91e594bd0f8838e904666c05fe1b787f159b522ffe40546be4d |
| model checkpoint | aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a |
| data/corpus.json | 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 |
