# P2-1 PC cross-check addendum — 2026-12-16

**Supersedes:** the pending-PC-cross-check statements in P2_1_RESULTS_20261216.md.

A corrected count-only Python reference completed on rino-pc:

- Environment: Windows 11, CPython 3.14.7.
- A: 43,553 macro states; 679,127 explicitly enumerated microstates; \(\sum_x g(x)=679,127\).
- A2: 43,553 macro states; 217,457 explicitly enumerated microstates; \(\sum_x g(x)=217,457\).
- A3: 43,553 macro states; 1,801,825 explicitly enumerated microstates; \(\sum_x g(x)=1,801,825\).
- Runtime: A 0.647 s; A2 0.220 s; A3 0.297 s.
- In A, the reference also counted 720,752 A-node microstate incidences with site 2 occupied and 938,592 with site 2 free. These are node incidences across microstates, not counts of distinct microstates.

The corrected PC L3/L8 local-star implementation also completed:

- Environment: Windows 11, CPython 3.14.7.
- Runtime: 47.430 s.
- 30 topology signatures.
- All counts match the independent Linux Python 3.13.5 implementation exactly.
- Final failure dictionary is empty; pass=true.

Thus the L2 microstate counts have independent C++/Python agreement, and the L3/L8 local-template counts have independent Linux/Windows Python agreement. The PC did not run the full L2 per-event LDB audit; that exhaustive audit was performed by the independent C++17 implementation in the Linux container.

The earlier PC indexing error and device-busy retries remain in the execution history. The corrected reference completed successfully; no failure is hidden or reclassified as a pass.
