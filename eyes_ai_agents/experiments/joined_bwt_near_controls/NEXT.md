# A distinct established transform to inspect, without repairing the corpus

A bounded public primary-source lookup after the control result identified the
bijective Burrows-Wheeler transform (BBWT). This is not the cyclic BWT tested by
N315. Gil and Scott's abstract states that its inverse exists for every string:
https://arxiv.org/abs/1201.3077
The2020 research-paper abstract explains that it applies extended BWT to Lyndon
factors and recovers the original text by ordering those factors non-increasingly:
https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CPM.2020.21
Only these primary abstracts and search snippets have been read at this point;
no full algorithm is authenticated/implemented here, and no transformed target
has been evaluated. The explanatory survey was discovered but not adopted as
an independent original construction source.

This suggests a different fixed inverse that could retain all symbols rather
than pretending the cyclic-format failure succeeds after removing a singleton.
It supplies no Noita creator link and does not establish BWT-family membership.
Because every last column has a BBWT inverse, inverse existence/roundtrip alone
would prove nothing about the Eyes. A future test would need correct independent
forward/inverse calibration and a meaningful decoded consequence, with controls
and the same selection budget; it must not use its guaranteed bijection as
format evidence or a recovered historical key. No implementation or test is
launched solely by this note. N315's four format exclusions remain unchanged.
