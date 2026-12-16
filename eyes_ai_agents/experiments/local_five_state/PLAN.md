# Five-state test through short ciphertext fragments

Fit a five-state decoder with one partial deterministic transition per
eye label. Whenever a label is emitted the destination may never emit
that label, so doubles are impossible under any input. Permit arbitrary
initial and final states for each fragment, any outgoing palette size,
and arbitrary code identities. Reversibility for an input or an output
would further constrain this relaxation.

Use the distinct length-two and length-three fragments separately for
both raw-0 treatments. An independently checked UNSAT for either length
excludes the five-state decoder. A SAT witness will be tested against
complete panels to measure what it explains. Repeat the process on a
five-state planted decoder and a panel-wise directed-pair-preserving
shuffle. For those controls and the first framing of the target, also fit
the first seven panels and evaluate frozen fragment and complete-panel
acceptance on W4 and E5. Eyes panels were previously seen.

Use a fixed 300,000-conflict budget per formula in CaDiCaL. Record native
status and verify proofs before counting any exclusion. The physical
planted case uses the already exposed N786 five-state 37-input key and
full shape. Convert and pin its exact transition table in a separate
SAT solve to test the encoding. Only the independent blind solve is
used to assess ambiguity and prediction.
