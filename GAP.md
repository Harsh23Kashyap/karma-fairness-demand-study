# Gap

## Demonstrated

Karma (OSDI 2023) allocates one elastic resource among users whose demands change every quantum, using credits earned by donating and spent by borrowing. On 100 Snowflake-derived users over 900 one-second quanta (fair share 10 slices, capacity 1000, alpha 0.5), Figure 6(e) reports fairness (min over max user welfare) of about 0.67 for Karma, about 0.25 for per-quantum max-min and about 0.15 for strict partitioning, with Karma and max-min both near 95% usage. The theory (Pareto efficiency, online strategy-proofness, long-term fairness) is proved for alpha 0 and for users with the same average demand; alpha above 0 is stated as open.

## Reproducible here

The allocation-level results only: the authors' Python simulator (Apache 2.0) runs in under a second per 900-quantum window on this laptop. The EC2 throughput and latency figures are not reproducible here. The per-user demand trace is not released, so we derive our own from a 1,000,000-row Snowset slice (about 1.4% of the queries), which is the main fidelity risk.

## Weakness

The paper's long-term fairness argument is about users with equal average demand, while the evaluation mixes users whose average demands differ by orders of magnitude after any common scaling. On our development slice the Karma over max-min ordering held in 1 of 2 windows under common scaling (BASELINE_FIDELITY.md). The paper does not separate how much of Karma's advantage comes from the equal-average setting its proofs assume. A second, smaller gap: the released simulator gives free credits by redistributing the shared pool's earnings, not as the flat (1 - alpha) x f per quantum in Algorithm 1.

## Prior work

Not searched (quick depth). The paper's own Section 5.2 varies the conformant share and Figure 8(c) varies alpha; neither varies how heterogeneous the users' average demands are. Closest work met in the reading: per-quantum max-min fairness and strict partitioning (the paper's own baselines) and the DRF line of work cited in Section 6.

## Outcomes

- Useful: the Karma minus max-min fairness gap is larger under per-user (equal-average) scaling than under common scaling by at least 0.05, with a 95% interval above 0.
- Tie: the 95% interval of the contrast lies within plus or minus 0.03.
- Failure of the hypothesis: the contrast is negative with an interval below 0. Anything else is inconclusive.
