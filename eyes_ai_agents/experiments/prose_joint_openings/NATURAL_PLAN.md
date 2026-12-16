# Remove the spliced-word confound

The original four fixtures put E1 and W2 on different symbols at raw 1,
whereas the actual two branches share two body symbols. Two also spliced
nonwords into the opening. Make a separate, prospective test of *unmodified*
cached Grimm prose at word boundaries with the exact observed nine-panel
opening hierarchy. No text is joined, no suffix from a different passage
is spliced in, and no vocabulary filter is used to select examples.

Index eligible word starts in the central 80% of normalized Grimm. Require
three starts sharing 24 symbols with three distinct next symbols (A). For
B, require a three-way fork after 20 symbols, a fourth start that diverges
after nine, and two more starts on distinct branches after five. A and B
must agree for exactly two symbols. Check all 36 first divergence positions
against data/corpus.json. Disallow overlapping passages within a fixture.
If no exact nine-panel assignment exists, report that fact about this book;
do not quietly relax it. On failure of the nine-panel condition, the separate
prespecified fallback is to match the measured E1/W2 two-symbol fork only
and take seven independent continuous passages. This still tests the paired
decoder under natural prose, not nine-clade recovery.

Take two fresh random draws with seeds 118321/2, one per fixed action, where
possible. Apply the full seven-panel pair-lookahead beam exactly as frozen,
including caps and the relabel check on the first. As a comparator run the
same million beam without future evidence. Do not change the LM, rank, pins,
stride, width, or training/reserve split. Report ties and caveats if the
source supports few templates. This is a calibration follow-up only.
