# Native restart of the fair-search caps

Port the N1221 bounded-depth relaxation to C++ while retaining
the same domain narrowing, phase test, branching order and
initial-quartet completion. Check exact result and node-count
agreement on the two full-size plants and a small frozen
sample of completed target-prefix and negative cases. The
Python and native implementation must recover both known
plant schedules. Verify any native witnesses independently.

Run only the fair-search capped histories. Restart each at
its capped depth and advance to eight and then full panels
when a witness allows it. Use up to 2,000,000 nodes or
18 seconds per stage and up to eight OpenMP workers. A fair
restart NO already proven at any depth stays removed. Any
native cap remains unresolved. Use all panels and the
prior explicit reset conventions. All target cells were
already exposed. Exact physically grouped homophones and
predictive verification are needed for a decryption claim.
