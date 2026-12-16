# Reduce the amount of supplied starting-deck information

Keep the same two CNFs and train/reserve split. Rank labels that have more
than one admissible root slot by descending count of training trigger reads,
then descending ordinary training reads and ascending label. No generating
root entry participates in that ordering. Supply the true positions of the
first 24 ranked labels. If that solve yields no exact two-permutation key
and full reserve forecast, supply the first 48 in a separate solve. Use
CryptoMiniSat 5.18.0, 16 workers and 40 seconds per solve, with full logs.
Inputs other than the selected starting positions are unchanged. Check the
entire returned model and freeze the key before replaying W4/E5.

These privileged reveals measure sensitivity of synthesis to root
information. No true root information is available for the Eyes. Caps
do not establish the minimum sufficient number of reveals.
