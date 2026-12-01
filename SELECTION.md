# Paper selection

Speed-first selection (Harsh, 1 Dec): at most 2 candidates, take the first that passes the gate. The professor did not name or offer a paper. Candidates came from the official publications page, checked 2026-12-01. Gate: CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment under 30 minutes on a CPU, no compile-from-source toolchain, no wall-clock timing claim, no live network measurement.

## Candidate 1: Karma: Resource Allocation for Dynamic Demands (chosen)

- Venue and year: USENIX OSDI 2023, pages 645 to 662.
- Authors (from the paper PDF): Midhul Vuppalapati (Cornell University), Giannis Fikioris (Cornell University), Rachit Agarwal (Cornell University), Asaf Cidon (Columbia University), Anurag Khandelwal (Yale University), Éva Tardos (Cornell University). Agarwal is third of six authors; the publications page lists the paper under his name.
- Open-access PDF: https://www.cs.cornell.edu/~ragarwal/pubs/karma.pdf (sha256 de74604db0e57982d6dd3f998cec9fd272948fe7b6305159ae89073b41fc4351, 18 pages).
- Code: https://github.com/resource-disaggregation/karma, commit 731207035191079cea414575a82756b6fccdc9e6. Root LICENSE file read: Apache License 2.0. The `simulator/` folder is pure Python (standard library only: `copy`, `pickle`, `random`, `math`) with Karma, max-min and static (strict partitioning) allocators. The `jiffy-implementation/` folder is a C++ CMake build with its own LICENSE and is excluded.
- Data: Snowflake dataset (Snowset), https://github.com/resource-disaggregation/snowset. Its LICENSE file is Apache License 2.0 and the README says it is "open to the public for use in research and education purposes". The main CSV is 7,574,674,365 bytes gzip-compressed (Content-Length checked 2026-12-01), so a later stage must stream a slice rather than download it whole. The paper's per-user memory demand series derived from Snowset is not released; the simulator's loader expects a 5-column CSV whose preparation script is not in the repo.
- Feasibility gate:
  - Authorship: pass (Agarwal is an author, Cornell affiliation in the PDF).
  - Access: pass (PDF on the official page).
  - Artifact: pass (Apache 2.0 Python simulator, no compile step).
  - Data: pass with a caveat (public, Apache 2.0, but 7.6 GB; demand derivation from raw query rows must be written by us and is a fidelity risk).
  - Compute fit: pass. The allocation-level result (Figure 6(e), Figure 8(a) and 8(c): usage and min/max welfare fairness for 100 users, 900 one-second quanta, fair share 10 slices, 1000 slices) is a per-quantum loop over 100 users; expected seconds to minutes on a CPU, not yet run.
  - Scale: pass. The paper's own default is 100 users and 900 quanta, which runs at full scale here. The EC2 throughput and latency results (Figure 6(a) to 6(d), 6(f)) are wall-clock measurements on 32 c5n.9xlarge instances with S3 and are out of scope.
- Substance scores: scientific value 24/30 (a fairness mechanism with proofs and a production-trace evaluation), centrality 22/25 (credit-based allocation sits in the "Efficiency" box on his homepage and builds on his Snowset work), headroom 15/20 (the paper leaves α > 0 theory, multi-resource allocation and non-conformant user mixes open), scale invariance 14/15 (the allocation metrics do not depend on testbed hardware), application and fit 8/10. Total 83/100.

## Candidate 2: Incentives in Dominant Resource Fair Allocation under Dynamic Demands (not taken)

- Venue and year: SAGT 2024. Authors listed on the publications page: Giannis Fikioris, Rachit Agarwal, Éva Tardos.
- PDF: https://www.cs.cornell.edu/~ragarwal/pubs/dynamic-drf.pdf (not downloaded).
- Code and data: none linked on the publications page. Not gated further, because candidate 1 passed first and the speed-first rule says take the first that passes. Not scored.

## Winner

Karma (OSDI 2023) is the chosen paper. It passed the gate first: Apache 2.0 pure-Python simulator, Apache 2.0 public trace, and an allocation-level primary result (fairness as min over users of welfare divided by max over users of welfare, plus usage) that runs at the paper's own scale on a CPU. The reproduction target is Figure 6(e) and Figure 8(c), not the EC2 throughput and latency figures.
