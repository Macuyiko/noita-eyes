# Seven tied skips are uncommon under the tested generators

The proven Eyes threshold of at least seven distinct skipped
trigrams occurred in 0.45% to 2.64% of the synthetic traces,
depending on how the nonzero inputs were generated.

| Input profile | Trials at or above seven | Fraction | Mean tied skips | Maximum |
| --- | ---: | ---: | ---: | ---: |
| Uniform, 41 codes | 37 / 8,192 | 0.45% | 2.02 | 9 |
| Uniform, 37 codes | 39 / 8,192 | 0.48% | 2.03 | 8 |
| Ranked weights proportional to 1/r, 37 codes | 87 / 8,192 | 1.06% | 2.05 | 11 |
| 25% chance of repeating the most recent nonzero code, 37 codes | 216 / 8,192 | 2.64% | 2.04 | 13 |

The code counts include zero. Each full control shares the Eyes
panel lengths, openings, exact five lag-two return locations and
93 input ties, covering 166 tied cells. The five returns fix the
zero inputs. Each trial draws its own arbitrary ring and book,
with 17 and 36 normalized to ranks 0 and 1 and the book containing
both 1 and -1. Zero appears exactly in the imposed locations.
The 37-code variants remove four other nonzero codes from a
sampled 41-code book.

The repeating profile applies its repeat chance only on the
first visit to a new nonzero equality class. It preserves input
ties on all later visits. The four profiles have similar means,
but the frequency of reaching seven increases with uneven or
repeating inputs. Each profile produces valid examples reaching
the Eyes threshold.

These are frequencies for four specified generators, without
conditioning on the exact four observed 17↔36 anchor triples or
the target's full isomorph structure. They provide no p-value
for the historical cipher. The Eyes count itself was never
observed and could exceed the lower bound of seven. All data and
the threshold were exposed before the experiment.

The independent checker regenerated all 32,768 trials and
verified 64,576 inverse steps across the 64 saved traces.
Every case uses the full 1,036-cell shape with zero-based,
header-inclusive, half-open coordinates. Exact hashes, seeds
and histograms are in result.json and audit.json.
