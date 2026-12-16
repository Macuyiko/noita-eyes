# Complete nine-panel source extension fails under the fixed-operation model

No nine-passage assignment from either unchanged Finnish Grimm normalization
survives the combined exact prefix-tree and entry-inclusive repeated-word
conditions. This rejects the retained Gutenberg45046 source under this exact
ordinary-deck hypothesis, not Finnish, Snow White editions generally, or the
deck-cipher family.

Model: one fixed POSITION permutation per plaintext character; permute then
emit a uniquely labelled top card; common body reset; distinct operation heads;
first raw symbol external metadata; one normalized source character per body
cell. All these are hypotheses. State-dependent/homophonic operation choice,
different initial states, variable-length units, noninjective readout or other
observation timing are outside scope.

## Exhaustive outcome

N250 supplied the complete source prefix-tree candidate universe. N251 supplied
every surviving P-triple after within/cross-P word-trace filtering. This new
continuation was frozen AFTER that positive partial result; it does not rewrite
the earlier prefix-compatible result into a different claim.

- Letters-only: none of its five P triples shares the required root with a
  complete Q-prefix candidate. No full source-tree case remains.
- Spaces retained: three P triples combine with Q prefixes in five cases.
  All candidate starts for every Q panel were enumerated and filtered by
  self-word traces and cross-word traces against all three fixed P passages.
  Every case has an empty E3 domain. Counts before/after E3 filtering are
  respectively1/0,2/0,1/0,1/0,1/0.
- Total space-case candidate pair checks873. No remaining case reaches Q/Q
  DFS because its domains are already empty. Zero budget hits/timeouts; no
  solver UNKNOWN converted to rejection. Limits were1million pair checks and
 1million DFS nodes per source.

Thus a full source assignment cannot escape by choosing a different P witness,
Q-prefix group, or eligible source offset inside the declared source universe.
No key search or language score was involved.

## A small readable contradiction

One source hypothesis assigns the same normalized substring `iel` at
fi_space[373850:373853] in W1 and[117475:117478] in E3. The corresponding
entry-plus-three-output raw traces are:

| Raw trace | Values | Equality pattern |
|---|---|---|
| W1[72:76] | 17,36,13,17 | ABCA |
| E3[23:27] | 74,59,41,80 | ABCD |

The same fixed three-operation word must revisit its entry position in both
traces or in neither. Unique card labels make these observations incompatible,
whatever the initial decks or operation keys. This is ONE illustrative source
rejection; the full enumeration, not this example alone, establishes the scope.
The source word/alignment is a hypothesis, not an observed plaintext crib.

## Validation and boundaries

Before target evaluation, the nine N250 synthetic passages were encoded using
N251's retained supplied random83-card keys (reuse explicit, not fresh unknown
keys). Given its true P triple as staged input, the identical completion
procedure recovers the true full nine assignment; one surviving full witness,
eight DFS nodes,63 candidate pair checks. Key/physical encodings independently
replayed. N251's positive/damaged repeat fixtures remain retained.

Independent checker reconstructs raw first-failure rules using previous-
occurrence signatures rather than producer label maps; independently enumerates
overlapping source occurrences and all six Q domains; checks every recorded
candidate conflict and exact early-empty result; and independently exhausts
the surviving synthetic Q combinations. It binds current prior receipts,
results, source files, code, protocol and supplied-key inputs. Fresh auditPASS.
Prior N250/N251 complete source universes are reused as hashbound audited
inputs; their whole experiments are not re-executed by this checker.

All1036 sole corpus cells loaded, all nine bodies used explicitly raw[1:n],
1027 cells. Word at source[s+t:s+t+k] corresponds to full raw trace[t:t+k+1],
where t>=1 is a body index and entry is included. Raw/source indices zero-based,
intervals half-open, raw header-inclusive. All target/source previously exposed.
No blind forecast, new source edition, normalizer or model change after outcome.

Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/source_nine_traces/run.py
uv.exe run --no-project python -X utf8 -B experiments/source_nine_traces/check.py
```

Result SHA2566894b27b6c97237e55c700f8210cc23e4e81cb5b85d247904fc243b88fe1033a.
Exact corpus, source, prior-stage, key, code and protocol hashes in audit.json
and its hashbound inputs. No recovered mechanism, language, key or plaintext.
