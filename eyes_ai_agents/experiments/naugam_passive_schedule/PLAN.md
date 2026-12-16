# N926 scheduling compulsory passive swaps

Test the fixed Naugam model at n83 D33 right S8 K41, first head unrestricted.
Use all 1,036 cells of the Eyes and each full N913 planted source, with
the saved N921 slot domains. For each consecutive pair of occurrences
of one card within a panel, project that card's trajectory across the
gap, including its known endpoint emissions. Calculate the minimum
passive move count and the set of raw steps that can be passive on ANY
legal projected trajectory. Convert every positive minimum into a
scheduling demand on those steps. Since one physical step can passively
move only one card, solve a bipartite job/time max flow for each panel.
The initial decks may be independent for this test's underlying
occupancy argument, though its saved domains use a common root.

This differs from N845's scalar bound by retaining the timing of each
obligation. Compare the count-only test and all exact eligible-step
assignments. Also count steps occupied in every relaxed schedule by
alternating paths from unoccupied slots. Keep assignments or a
reachable-set deficiency, and compare them to planted passive times.
Do not treat a feasible flow as a physical solution or a proposed key.

Controls use exactly the same panel and gap rules and test all known
traces. Tiny exhaustive one-card path enumeration validates minimum
counts and eligible times. Verify every returned assignment and
forced-time classification independently by recomputing after removing
that step. A contradiction requires complete independent verification
of its paths and flow deficit. Budget 120 seconds per dataset between
panels. All inputs previously exposed. Record hashes and raw zero-based,
header-inclusive coordinates. No plaintext assumptions or fitting.
