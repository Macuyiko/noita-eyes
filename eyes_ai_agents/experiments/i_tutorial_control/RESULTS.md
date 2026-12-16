# The tutorial I also belongs to the control-prompt artwork

This bounded asset inspection fills a specific gap in N195: that comparison
covered the F stone. The user-supplied screenshot's possible FI / header-!Fi
association remains a hypothesis; no cipher test or source campaign follows.

The existing native mountain_hall.lua defines spawn_i to load controls_i.xml
for keyboard and controls_back.xml for controller, selecting different PNG
emitters with the same controls_i tag. The I collision trigger enables the
tagged entity's components. A separately named inventory trigger targets a
different tag. These inspected scripts do not establish actual rebound keys,
the intended gameplay action, or an I-to-rune plaintext relationship.

The paired native backgrounds also change the I-like upper prompt to controller
artwork. In the fixed whole-stone inspection rectangle (183,380,218,429),186
RGBA pixels differ. In the preselected lower-carving rectangle
(183,408,218,429),zero pixels differ. Pixel coordinates are zero-based/half-open
and unrelated to cipher coordinates. This extends the specific keyboard versus
controller comparison to the I region; it is not an equality claim about every
pixel of the stone or all tutorial carvings.

![Keyboard and controller native I-stone crops](comparison.png)

This supports treating the upper I, like the previously checked F, as part of
the control presentation. It weakens using their proximity to the lower art as
an established fixed FI key or carving-to-letter crib. It does not prove the
carvings decorative, exclude intentional double meaning, or establish any link
to header !Fi, Finland, the Eye messages, their language or a decryption key.
The lower carvings' meaning remains open.

Exactly eight named WAK members were copied: I/Back emitter XMLs/PNGs and I/
inventory collision-trigger XMLs/Lua. All were present. No broader payload scan,
Lua/game/foreign-code execution, settings/save edit or source/key search. These
are current installed assets, not authenticated original Eyes-era authoring
files. The source WAK hash is bound in result.json. The previously extracted
placement script and both backgrounds were independently matched to the same
current WAK bytes.

The checker initially failed because it assumed slash-separated paths in JSON;
Windows relative paths use backslashes. check.initial.py preserves that failure.
Only path-separator normalization was corrected; no pixels, rectangles, inputs
or outcomes changed. The corrected checker passes: separate archive-index walk,
all selected bytes/reference attributes, source/code/plan/corpus hashes, flat
pixel comparisons and every123480 enlarged inspection pixel. Pillow11.3.0 is
the shared PNG decoder; visual semantics remain manual inspection. The comparison
uses faithful sixfold nearest-pixel crops over a solid viewing background.

Sole data/corpus.json remains unchanged, full1036 and unused for analysis here.
No statistical claim, new mechanism, actual key/plaintext/language or solution.
This pass stops at the concrete control-art distinction; no parameter sweep
or reading rule is fitted to the carvings.

Result SHA-256: `6270c2831c4ed48f685d27f5b135d1e87fe6875aaea0c75b72a2b1562c6c8ffe`.
Checker SHA-256: `ecadf46df7931af52f3814c77338a0f905e7fed9891c85c8d80bbb1c379288f3`.
Command: `uv run --no-project --with pillow==11.3.0 python -B experiments/i_tutorial_control/check.py`.
