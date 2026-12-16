# Complete target-output assessment

All nine complete bodies in each of fi_letters and fi_space were read from the
audited frozen outputs. Neither set forms nine coherent Finnish messages.
There are wordlike fragments, but many malformed strings and no complete
consistent reading. No spelling edits, spaces added to fi_letters, head/letter
pinning, keyword cribs or suffix repair were performed. Complete literal bodies
and normalized decoder hashes are retained in TARGET_OUTPUT_fi_letters.txt and
TARGET_OUTPUT_fi_space.txt, bound by output_manifest.json.

The letters-only output contains vocabulary of the training book Rautatie.
That is not independent source-text evidence: the language model was trained
on that book, and the observation was made after output inspection. It does
not establish that Noita's plaintext comes from the book or even is Finnish.
No source-window fitting or reinterpretation of those fragments was launched.

Letters-only calibration passage0 is imperfect:627/679prefix317/348suffix on
both related views. It meets the prefrozen90% gate but leaves substantial
character errors, and its selected training score exceeds truth by88.5354nats.
Passage1 is exact character recovery; space-mode passages are also imperfect.
This is limited same-book capability, not a general recovery guarantee. A
heuristic miss and other languages/framings remain possible; no family or
Finnish exclusion follows from manual incoherence or control ranks.

The source truth and prefix head oracles were visible to the investigator in
preparation, and live workers printed candidate heads/scores. Human blinding
is not claimed. Workers received prefix tensors/LM only, never true F/u/oracles
or suffix. Both members of each pair froze before automated evaluation. Actual
outputs were read after all planned fits and the independent audit. Budgets,
seeds, normalizations, gates and fitter code stayed fixed after fitting began.

Control ranks are descriptive: letters7/16train14/16suffix, spaces12/16train
2/16suffix. They are not pvalues, independent overlapping-window replications,
or correction for model selection across the larger research campaign. Physical
replay checks compatibility. No meaningful/historical key or solution is found.
