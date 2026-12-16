# Native character-table consumer remains unidentified

The N261 63-character literal has one exact 32-bit pointer occurrence in each
installed executable. Neither of the two fixed entry-anchor gates identifies
its consumer. This is **UNKNOWN**, not evidence that no consumer exists.

| Image | Alphabet pointer, file offset | GuiTextInput name pointer, file offset |
|---|---:|---:|
| release | 2986350 | 4109987 |
| development | 3205553 | 4558634 |

The initial gate found no strict `55 8B EC` function prologue within the preceding
512 bytes of either alphabet reference. Its result and source are preserved
unchanged as `result_initial_prologue.json` and `run_initial_prologue.py`.

A separately recorded follow-up used one named hypothesis from the shipped API
documentation: `GuiTextInput` accepts an `allowed_characters` string. The document
does not give this alphabet. Its exact name has one pointer occurrence in each
image, but neither reference satisfies the frozen adjacent-`push imm32` callback
registration grammar. No callback was therefore traced, and no alphabet-to-API
binding was obtained. There was no third entry strategy or callee walk.

The suggested UI interpretation remains a hypothesis. This result supplies no
Eyes-specific alphabet, key, mechanism, plaintext, language or authored intent.
It does not justify a 26-character limit or exclude larger input alphabets.
The two installed executable copies are not independent creator provenance.

`check.py` independently rechecks the complete pointer inventories with sliding
byte comparisons, PE address/section arithmetic, absence of each fixed entry
anchor, source/document hashes and exact documentation excerpt. It needs no
disassembler because neither gate produced a CFG. `audit.json` binds the checker,
both results, plans, code, prior result, documentation and executable bytes.
Capstone 5.0.6 was used by the initial runner; no game code was executed.

The sole full 1036-symbol corpus is hash/count-checked but otherwise unused.
There is no fitting, held-out prediction, statistical claim, ciphertext-key
search, or claim of historical build authentication. Native file offsets and
32-bit virtual addresses are explicitly distinct from corpus coordinates.

Reproduce the audit:

```text
uv.exe run --no-project python -X utf8 -B experiments/native_alphabet_consumer/check.py
```

Park this branch unless an independent consumer anchor makes it relevant.
