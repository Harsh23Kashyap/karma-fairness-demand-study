# Ideas

## Candidates

1. Demand heterogeneity: compare the Karma minus max-min fairness gap when users have equal average demand (per-user scaling) and when they keep their relative sizes (common scaling). Mechanism: Karma equalizes long-run totals through credit ordering, which maps to equal welfare only when average demands are equal. Chosen.
2. Free-credit rule: replace the simulator's redistribution of shared-pool earnings with the flat (1 - alpha) x f free credits per quantum of Algorithm 1, and measure the fairness change at alpha 0.5 and 0. Not chosen: needs a code change to the authors' allocator, more than the quick time box.
3. Credit budget: lower initial credits from 900,000 to a few hundred so borrowers can run dry, and test whether fairness falls toward strict partitioning. Not chosen: the first idea tests the paper's stated assumption more directly.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the Karma paper itself (OSDI 2023), whose Figure 8(c) varies alpha and Section 5.2 varies the conformant share; neither varies average-demand heterogeneity. The companion technical report [71] cited in the paper was not read.

## Chosen hypothesis

Karma's fairness advantage over per-quantum max-min comes from the equal-average-demand setting of its long-term fairness argument. Prediction: on the same windows and the same 100 warehouses, D = fairness(Karma) minus fairness(max-min) is larger under per-user scaling than under common scaling, contrast at least 0.05. Mechanism check: under per-user scaling the max over min ratio of per-user total allocation is lower for Karma than for max-min in most windows. Outcomes that can be told apart: contrast at least 0.05 with interval above 0 (supported), interval within plus or minus 0.03 (tie: Karma's advantage does not depend on demand heterogeneity), interval below 0 (refuted).
