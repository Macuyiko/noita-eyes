# N178: recover the previously unheard original interview dialogue

Question: does the audio of Eggplant Into the Depths: Noita Part5 contain an
explicit Eyes/cipher construction statement that can distinguish models?
N64 located episode14623841,2020-05-29,duration02:01:21 but inspected no audio.
N65 separately completed the Arvi Q&A; that is not this source. N160's unchanged
repository chains are not searched again. No cipher/language/key is presumed.

Exact audio URL from cached original feed A07:
https://traffic.libsyn.com/secure/thespelunkyshowlike/SSepITD5.mp3?dest-id=790494
Original page https://eggplant.show/into-the-depths-noita-part-5 was attempted
through web tool this turn and timed out before this record. Two official
software documentation pages were opened and searched for tooling only; not
Noita evidence. No broad new source search or inference from descriptions.

Implementation detail added after audio acquisition but BEFORE any ASR output:
process the complete decoded waveform in contiguous nonoverlapping300sec blocks,
save each completed block before the next, and keep all raw timestamps/scores.
The1800sec safety check occurs between blocks; a started block may finish.
Block coverage, not speech-only segment endpoints, measures complete processing.
No output-driven block selection or restart from a different parameter setting.

Budget: one ordinary HTTPS audio GET (redirects recorded), max120MiB, default
Windows certificate validation,180sec request timeout. No authentication,
challenge bypass, messages, uploads or foreign repository execution. Standard
published ASR libraries are tooling, not adopted cipher code. Install pinned
PyTorch2.9.0CUDA12.8/openai-whisper20250625/PyAV16.0.1 in experiment-local venv;
official torch index/PyPI. Local GPU. Whisper turbo one complete pass, English,
temperature0,beam5,condition_on_previous_text=False. No cipher prompt or supplied
expected quotations. Max1800sec transcription; interrupted/incomplete UNKNOWN,
never no-relevant-dialogue. Preserve per-segment outputs and times for recovery.
One optional second-model pass ONLY on candidate passages, <=10minutes total,
not a rewrite of first-pass words. Record every version/timing/model/hash.

Decode audio locally to mono16k float32 using PyAV, no external media execution.
Check duration/channel/sample count, SHA256 compressed audio and decoded samples.
Save model URL/checkpoint hash, package versions and program hashes. Seek machine
text using eye/eyes/cipher/encrypt/decrypt/code/puzzle/secret/card/deck/unsolved/
solve/mystery/mysteries/datamin substrings; read every hit with at least60sec
surrounding context plus introduction/end. May inspect other dialogue as context,
not silently claim whole manual listening. Document unreviewed coverage.

ASR is fallible and has no speaker diarization. Topic words can be wrong or
missed. A machine rendering is NOT an exact quote, authentic speaker assignment,
developer construction fact, or evidence of absent statements. A potentially
useful statement remains tentative until source-audio/context verification and
speaker attribution. Generic design/magic/card interests are not Eyes rules.
No ciphertext fitting or source-text crib admission in this acquisition.

Literal offline checks: source URL/feed lineage, download metadata/hash/size,
duration/sample count, complete segment coverage/order and runtime/model/code
bindings; negative mutations for wrong source hash, incomplete coverage and
invented context. These verify artifact integrity, NOT ASR word accuracy or
speaker intent. One episode is one source chain. No statistical controls,
planted cryptanalytic recovery or untouched target split apply to retrieval.

Sole actual corpus data/corpus.json unchanged all1036 symbols SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Default coordinates zero-based/header-inclusive/half-open; audio times are
explicitly seconds, not cipher positions. All target data previously exposed.
Record scoped ledger result and baseline verify; no solution claim from metadata
or a transcript search. Old source failures/budgets remain unchanged.
