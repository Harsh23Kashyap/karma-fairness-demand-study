# Substance

## What an expert learns

On Snowset-derived demand with warehouses as users, Karma's fairness lead over per-quantum max-min appears when every user has the same average demand (9 of 9 windows) and mostly disappears when users keep their relative sizes (2 of 9), so the lead tracks the equal-average-demand setting of Karma's long-term fairness argument.

## Strongest objection

The demand series is ours, not the authors': per-second summed memoryUsed from a 1.4% query sample, with warehouses standing in for customers, and our baseline missed the paper's levels (Karma fairness about 0.30 against 0.67). The common-scaling result may reflect a skew our derivation introduces rather than anything in the real workload, and n = 9 is under the 21 windows the power analysis asked for.

## Auditor verdict

Accept (auditor, 2026-12-01, quick depth). 10 of 10 claims trace to their evidence and appear verbatim on the site. The study is under-powered (9 of 21 needed windows) and its baseline missed the paper's levels; both limits are stated on the site and in FINDINGS.md. Not parked as thin: the sealed contrast, the separate validator (29 of 29) and the clean rerun (312 of 312) carry a specific, checkable result. Public release is blocked by the privacy scan (see AUDIT.md), which does not change the research verdict.
