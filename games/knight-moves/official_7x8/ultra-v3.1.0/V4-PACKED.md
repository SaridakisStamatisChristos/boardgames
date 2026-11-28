# KM4-02: exact packed nominal indices and sparse graph

For a fixed geometry there are C(56,5)*C(51,5)*5*5*2 = 448648848648000 nominal IDs. Both geometries occupy disjoint intervals (897297697296000 IDs, requiring 50 bits). These are not counts of reachable or valid engine states. The nominal index includes simultaneous-goal holes, which strict decoding rejects.

Rank each sorted 5-combination in colex order using sum C(x_i,i) for 1-based i. Rank white blocks in the full board; rank black blocks in the ordered complement of white. Append the two carrier indices and turn via mixed radix, then the geometry offset. Greedy combinadic unranking inverts the first two ranks; quotient/remainder invert the remaining digits. Hence the nominal representation is bijective by construction; all JS intermediate integers are below 2^53. Seven-byte little-endian persistence uses six low bytes and one high byte; range checks reject overflow. In memory, Float64Array stores each exact ID in eight bytes.

The graph backend uses a numeric-key Map and local typed arrays for ID (8 bytes), discovery depth (1), pending degree (4), rank (4) and label (1), totaling 18 bytes per allocated slot, **excluding** Map, predecessor arrays and queue. These remain sparse heap objects. Canonicalization uses the validated KM4-01 transformation; this is not a dense rank of symmetry orbits. The graph exports the same ordinary certificates as KM4-01 and does not apply the quotient to repetition history. No dense array of the entire nominal universe is allocated.

Run:
- node --test test_packed40.js
- node campaign_packed40.js /tmp/km-packed
- python audit_packed40.py /tmp/km-packed

The benchmark compares equal graph roots, depth, and limits with the reference quotient. Timings are descriptive one-shot observations, not speedup claims; the memory figure refers to the typed arrays only, not RSS. External storage and checkpointing are future work. The playable release is unchanged.
