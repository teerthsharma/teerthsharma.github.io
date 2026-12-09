"""Write-up text for each merged contribution, used by shortlinks.py.

Main page (index.html) shows what changed. These pages say how: what was
wrong, what changed, what it measured, and how it was checked.
Every number here is from the pull request or its merged diff.

slug: dict(wrong=[paragraphs], change=[paragraphs], result=[items], checked=[items])
"""

WRITEUPS = {
"mujoco-3396": dict(
  wrong=["MuJoCo groups bodies that touch into islands, so each island can be solved on its own. "
         "To find them, it built a dense matrix with one cell for every pair of trees, then flood-filled it. "
         "Scratch memory was 5·ntree² + 36·ntree + 32 bytes: double the trees, four times the memory."],
  change=["The same islands come out of a disjoint-set forest. Every tree gets one entry that points toward a root. "
          "A contact merges two roots. When every pointer reaches its root, each root is an island. "
          "Scratch is now 16·ntree + 32 bytes: it grows in a straight line."],
  result=["84,033,568 bytes → 65,568 bytes at ntree 4,096: 1,281.6× less",
          "Same islands, maximum relative error 0",
          "Credited by name in the MuJoCo 3.11.0 release notes"],
  checked=["1,851 of 1,851 CTest entries passed",
           "300 of 300 shuffled island executions gave the same result",
           "59 of 59 parity checks over 10,000 generated hypergraphs"],
),
"mujoco-warp-1541": dict(
  wrong=["MuJoCo Warp, the GPU version of MuJoCo, had the same pair-matrix island discovery as the CPU code. "
         "Over thousands of parallel worlds, that quadratic scratch sat on the GPU."],
  change=["A linear-memory disjoint-set union on the GPU, in three phases. "
          "None of them allocates, so the whole thing can be captured in a CUDA graph. "
          "Island labels are bitwise identical however the contacts are ordered."],
  result=["Median 156.738 µs → 101.097 µs: 1.513× faster by geometric mean over 2,048 worlds",
          "Scratch 7,929,856 bytes → 180,224 bytes"],
  checked=["99% confidence interval for the speed-up: 1.406× to 1.584×",
           "Faster in 91 of 93 valid pairs, median dense/DSU ratio 2.40",
           "Exact match against the dense kernels in every block"],
),
"mujoco-3450": dict(
  wrong=["When MuJoCo loads a mesh, it builds a graph from the mesh's convex hull. "
         "To find which point a hull vertex was, it scanned the point list every time. "
         "That is a second quadratic scan: at 10,242 vertices it made 314,643,317 probes."],
  change=["An inverted point-id table, built once. Each lookup now jumps straight to its vertex. 16 lines added."],
  result=["15,361× fewer probes at 40,962 vertices",
          "Cold load 134.400 ms → 71.163 ms",
          "Every mesh graph byte-identical"],
  checked=["Probe counters compiled into the loop on main, before and after",
           "Graph checksums identical at every size"],
),
"highway-3244": dict(
  wrong=["Highway's perfect-hash builder checks keys for collisions. "
         "Its collision and scan tests compared pairs of keys that the slice structure had already ruled out: "
         "those pairs could never collide, but they were compared anyway."],
  change=["Pairs are pruned by slice structure before the compare. "
          "Only pairs that could actually collide are checked, and the rejection stays exact."],
  result=["894,081,141 → 13,643,737 comparisons at one million keys: 65.5× fewer",
          "Exactly the same duplicates found"],
  checked=["Atomic counters in the pairwise check, over whole builds",
           "6 paired, interleaved runs",
           "Equal duplicate counts on both builds"],
),
"xnnpack-10801": dict(
  wrong=["XNNPACK runs neural networks on phones and in browsers. Its memory planner places tensors in one arena. "
         "It never looked at the free gap before the first live block, so that space sat empty and the arena grew instead."],
  change=["The planner now considers that leading gap and reuses it. "
          "This is an allocation-policy change; no change to big-O is claimed."],
  result=["Runtime workspace 144 MiB → 112 MiB",
          "MobileNet V1 peak 23.86 → 22.33 MiB: 6.42% lower (FP16: 6.30% lower)",
          "Identical outputs"],
  checked=["memory-planner-test: 23 of 23 passed",
           "30 randomized baseline and candidate MobileNet pairs",
           "Identical output hashes through the public API"],
),
"tensorflow-124410": dict(
  wrong=["In distributed training, TensorFlow orders collective operations with control edges, so every device runs them in the same order. "
         "It then prunes edges that are already implied by a longer path. "
         "The reachability behind that prune was documented as complete but never closed, so a redundant edge survived: "
         "four edges were emitted where the correct answer is three. The extra edge makes the collectives wait more than they need to."],
  change=["Reachability is now an exact closure, stored as a bit matrix, so the prune removes every implied edge. "
          "The edges emitted depend on the model alone."],
  result=["4 control edges → 3, the unique transitive reduction",
          "+362/−26 across 4 files"],
  checked=["The defect reproduced from TensorFlow's existing VLOG output",
           "The unique transitive reduction derived by hand and asserted in a test"],
),
"nemo-relay-481": dict(
  wrong=["NeMo-Relay's adaptive governor learns from past runs, keyed by the request's setup. "
         "The key included the first user message, so the same model, system prompt and tools got a new profile for every task. "
         "Each profile held one observation, and nothing was ever learned."],
  change=["The key is now the stable scaffold: model, system prompt and tool schema. "
          "A fingerprint gate guards it and fails closed on legacy, missing, short or mismatched fingerprints."],
  result=["One setup, one profile: observations now accumulate",
          "Cross-process agreement 0.48 → 1.00",
          "+1,370/−86 across 23 files"],
  checked=["18 test files, 938 lines of tests added",
           "The gate tested on legacy, missing, shorter and mismatched fingerprints"],
),
"triton-kernels-22": dict(
  wrong=["Causal attention computes every block below the diagonal. At long context most of those blocks contribute almost nothing, "
         "but a dense kernel pays for all of them."],
  change=["A new forward-only Triton kernel. It schedules blocks instead of scanning them: "
          "a sink column, a local window, and the blocks a topology-derived salience score picks. "
          "Everything else is skipped."],
  result=["3.48× faster at long context",
          "81% of blocks skipped at 4K",
          "Within 1e-3 of the dense result",
          "804 lines added, 17 tests"],
  checked=["17 tests passed",
           "Correctness checked for 2D inputs and for batched, multi-head inputs",
           "Benchmark runner checked in, so the table reproduces"],
),
"openxla-46539": dict(
  wrong=["XLA compiles models for JAX and TensorFlow. When it grouped GPU reductions, it walked a hash set to choose which value survived each union-find merge. "
         "Hash order changes between runs, so the same program could compile to two different GPU programs."],
  change=["Merges now follow insertion order, not hash order. Five lines across two files. Landed as commit 3d5df1d."],
  result=["Same program, same GPU code, every run",
          "5 lines"],
  checked=["The same program compiled repeatedly: one output after, where there were two before"],
),
"topograph-432": dict(
  wrong=["Topograph's Helm chart gave its API server the same Kubernetes permissions on every install. "
         "An install that never talks to the Kubernetes API, for example provider test with engine slurm, "
         "still got cluster-wide pods list, nodes get/list and daemonsets get."],
  change=["Each RBAC rule is gated on engine.name and provider.name. "
          "When no rule applies, the ClusterRole is not rendered at all."],
  result=["Each install gets only the access its setup uses",
          "+145/−96 across 4 files"],
  checked=["141 of 141 chart unit tests pass",
           "Chart snapshot tests updated across 4 files"],
),
"pyrefly-4180": dict(
  wrong=["Pyrefly, Meta's Python type checker, rechecks only what changed. That recheck has a budget of 100 epochs. "
         "An export change can use up the budget, cause another export change during forced invalidation, "
         "and reach commit with that change still pending. Pyrefly then panics: \"Transaction has uncommitted changes\"."],
  change=["A Rust test that builds the failure on purpose: a generated chain of 208 two-module strongly connected components. "
          "The panic is pinned with should_panic, so it cannot come back quietly."],
  result=["The bug isolated and reproducible in one test",
          "Mechanism confirmed by the maintainer; shipped in Pyrefly 1.2.0 via commit 3e90baa"],
  checked=["A chain of 208 two-module SCCs generated inside one Rust test",
           "The failure pinned with should_panic"],
),
"polychrom-79": dict(
  wrong=["polychrom simulates chromosomes as polymers. getLinkingNumber says whether two closed chains are linked, and which way. "
         "It summed the signed crossings into L and returned −L/2, so every linked pair came back with the wrong sign: "
         "against the Gauss linking number, and against its own docstring. It also freed new[] buffers with free() and leaked one."],
  change=["It returns L/2. The buffers are released with delete[], the leak is freed, and a new test pins the sign."],
  result=["11 of 11 test pairs agree with the integral, up from 1 of 11",
          "pytest 64/64 → 65/65",
          "valgrind: 16 mismatched free() contexts → 0; definitely lost 3,192 → 2,712 bytes"],
  checked=["11 pairs against a Gauss-Legendre double integral: the Hopf link in four orientations, T(2,2), T(2,4), T(2,6) in both chiralities, and unlinked rings",
           "test_hopf_link_sign: −1 for the test's Hopf link, +1 with one ring reversed; it fails on master",
           "valgrind on a 30-point Hopf link"],
),
"anyps5-12609": dict(
  wrong=["AnyPS5 ports PS5 executables to Linux and Windows. trace_digest.py turns a frame trace into the summary that issues and pull requests carry. "
         "It ranked the slowest frames one at a time, so a stall several frames long took several lines, and pushed the next stall off the list."],
  change=["Persistent spikes: lower a threshold across the frame-time series and track when each peak appears and when it joins a bigger one. "
          "That is 0-dimensional persistence, computed in one union-find pass. "
          "Each stall is listed once, with its height above the lowest frame that separates it from a longer stall."],
  result=["One line per stall",
          "10^6 frames in 2.1 s",
          "On a public capture, the 2,400.9 ms stall at present 755 is listed once"],
  checked=["79 tests passing on Linux, macOS arm64 and Windows 11, Python 3.9 to 3.15, across four reviewers",
           "A brute-force oracle on 60,000 random series: 0 differences; all 87,381 series of length 0 to 8 over values 0 to 3 agree",
           "A public capture of 167,752 events and 177 presents: all 55 peaks match the oracle",
           "Plateaus, shoulders, ties, flat and empty series pinned in five tests"],
),
"tensorflow-128930": dict(
  wrong=["CombinedNonMaxSuppression picks the top detections. It prefilled its output with padding at score −1.0, then sorted by score alone. "
         "Any real detection scoring below −1.0 lost its slot to padding, and ties came back in heap order. "
         "Example: scores [−2, −3, −4] with b2 suppressed returned [−1.0, −2] instead of [−2, −3]."],
  change=["A total order: real results before padding, then score, class and box index. "
          "Candidates are packed into 64-bit heap keys and only the emitted prefix is sorted, which pays for the extra ordering."],
  result=["All 35,018 oracle cases match, where master missed 10,302",
          "22% faster on detection-like inputs, 24% on 4000×90, 25% when padding-heavy",
          "All-equal scores: 41% slower",
          "+194/−29 across 2 files"],
  checked=["An O(n²) oracle over 18 named cases, 5,000 tie-rich inputs and 30,000 inputs with NaN, ±inf, ±0.0 and zero-area boxes",
           "Median of 61 runs × 3 on a pinned core",
           "ASan and UBSan clean on g++ 15 and clang 21",
           "Four new CombinedNonMaxSuppressionOpTest cases; 19 CI checks passed"],
),
"zstd-4724": dict(
  wrong=["zstd's legacy dictionary trainer builds a table of segments by merging them until nothing changes. "
         "It tracked the entry it was about to absorb by its array slot. "
         "Each merge ends with a sort that can move that slot, so the removal that followed deleted an unrelated live segment "
         "and left the absorbed one behind as a duplicate."],
  change=["The sort now reports how far it moved the slot, and the merge loop re-reads the slot after both the sort and the removal. "
          "No API, format or ranking change."],
  result=["Wrongful deletions over zstd's own lib/: 6, 15 and 30 at 48, 96 and 192 KB, 51 in total → 0",
          "+56/−17 across 2 files"],
  checked=["An executable port of zdict.c lines 137–545, run over zstd's own lib/",
           "tests/fuzzer -i3000: 3000/3000; tests/zstreamtest -i1000: 1001/1001",
           "zstd --train-legacy over 49 headers, then each compressed and decompressed against the 55,860 B dictionary: 49/49 byte-identical",
           "No new warnings under -Wall -Wextra -Wconversion -Wcast-qual -Wstrict-prototypes"],
),
"warp-2421": dict(
  wrong=["Warp colours a graph one connected component at a time. Each time it finished one, it looked for the next unvisited node starting from index 0. "
         "A graph with C components paid C scans over the already-visited prefix, so a scene full of isolated particles coloured in quadratic time."],
  change=["Visited nodes never become unvisited, so the first unvisited index only moves forward. "
          "The scan now resumes from its last hit. Three lines; same node order, same colours."],
  result=["Newton coupled VBD-MPM, 96,848 particles: builder.color() 2.36 s → 13.2 ms",
          "28,774 particles: 219 ms → 9.4 ms",
          "12,153 particles: 53 ms → 8.8 ms",
          "Colour groups hash-identical at all three sizes"],
  checked=["builder.color() only, one pinned core, 15 interleaved runs per side, median",
           "New test test_coloring_mcs_many_isolated_nodes: 20,000 nodes, a valid 3-colouring, 97.6 ms → 0.15 ms",
           "Probe count at most N + C, checked in an instrumented build on random and isolated-heavy graphs",
           "warp/tests/test_coloring.py: 18 passed, 1 skipped. Not tested on a GPU; this code runs on the host"],
),
}
