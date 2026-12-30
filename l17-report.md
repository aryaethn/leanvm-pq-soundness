# L17: re-pinning the analysis to leanVM main `982946bf6b` (draft v0.11)

The analysis (draft v0.10 and sections 8.2 and 8.3 of v0.11; `l15-report.md`, `params_v03.py`) was pinned to `bc52cb9742` (2026-12-15). This report re-reads leanVM at `982946bf6b` (2026-12-29, `PROTOCOL_VERSION` 20, 55 commits later).

- **[V]** read in code at `982946bf6b`, with file:line (paths relative to the leanVM root; Lean paths under `formal/`).
- **[M]** measured, method stated.
- **[I]** inferred.

## Headline

**Nothing in the arithmetic of the headline moves.** At the pin, the bound is at most 1 up to `t = 2^59.84` (Theorem A_I through Thm. 11.3), `2^60.84` (Theorem A_II direct, Theorem C_I at N = 1, Theorems C_II and C_I at fan-out 32, depths 0 to 3) at `C = 80`, and `2^60.71` and `2^61.71` at `C = 24`: the same figures as at `bc52cb9742`, to four decimals (`repin_v11_check.py`, below).

**What changed** (the structure the draft rests on is the same):
- **The stack can be `2^32` words** (`MAX_STACKED_LOG` 30 to 32, #1280). So a proof has up to **7 Merkle trees** (`k_c` = 7, 8 with the IV; was 6 and 7), tree depths up to 30, and Lean's static query bound is **13787** (was 12767).
- **The bus replaced the table constraints** (#1237, #1239). The front phase has different groups: the bus fingerprint is one group of 5 calls, the public `r_m` group is 3 calls (was 9), and Lean's numerator for it is `64 L/|E|` (was `9 L/|E|`). Every front group is still at most `2^-128`.
- **Static longest group `m_max` = 33** (was 34): level-0 queries are 223 at rate 1 and stack_log 30 to 32; zero-rate run `L` = 32.
- **The guest is now written in Lean** (#756) and aggregates leanPCS openings (#1251, #1286); the node budget is 800,000 (#1280).
- **`/formal` was reorganized** (#1006): every Lean path moved from `formal/lean_vm/...` to `formal/Proofs/lean_vm/...`, with `Spec/` and `Security/` beside it.

**What did not change:** `|E| = 2^192`, `SECURITY_BITS = 128`, the single 17-bit grind before each WHIR query message, 24-byte scalars, the duplex, the seed, the 192-bit challenge, the proof of work in lane 3, 64- and 48-word leaves, the IV (493,448 Keccak-f calls), `MAX_RECURSIONS = 32`, `anyCert_bound` at `2^-128`, the route through `keccak256_transfer2`, the (shape) hypothesis. The README still says "128-bit ROM (64-bit QROM) soundness".

**Lean:** `PQBridge` rebased onto the pin as `pq-bridge-v11` (head `491356cc15`); one mechanical fix; builds with no `sorry`, standard axioms only. A new section L9 proves draft section 8.3's (prefix) hypothesis for returning histories, which is what the section needs (§5).

**One thing to correct in an earlier report:** `l15-report.md` §6 says the transfer term at `Q = 2^60` is "about `2^-368`". It is `Q^2/2^508 = 2^-388` (§1).

## 0. Pin and commits

**Pin** [V]: `origin/main` of `leanEthereum/leanVM` at the time of the run (after `git fetch origin` in `work/leanVM`), `982946bf6b0b49253ab427531560723dc5967a58`, dated 2026-12-29 23:25:16 +0100, "feat(protocol): leanPCS at 67e63be, a commitment of its root alone (#1286)". `PROTOCOL_VERSION = 20` (`crates/aggregation/src/lib.rs:78`). The expected `9c35d83920` (2026-12-22, "docs(leanvm): clarify the KECCAK table's cell reads") is in the history, 17 commits before the pin; the pin is later, as the task allowed.

**Worktree:** `work/leanVM-main-v11`, detached at the pin, read only (clean apart from `.DS_Store`). `work/leanVM-main` (`bc52cb9742`) and the other worktrees were not changed. (The `-v11` worktrees already existed from an earlier, interrupted run of this task; I checked each is at the pin before using it.)

**Commits from `bc52cb9742` to the pin: 55.** The 39 not listed are bindings releases and build or CI changes, the experimental prover's performance changes (#1180, #1214, #1216), docs, and `/formal` tooling and scanner fixes (#942, #1079, #1196, #1256 to #1262). I did not read them in detail; none changes Lean's `verifierQueries` (checked on every commit), and by path none touches the verifier crate except a comment (`e56da99d48`, `da.rs`). Those that matter, one line each:

| Commit | PR | What it changes | Can it affect a Part 2 parameter? |
|---|---|---|---|
| `f8e8dad18e` | #1182 | leanXMSS and leanSPHINCS at 160 bits; `bytecode.rs` (22 lines), guest statement digests | Lean `verifierQueries` 12767 to 12770. Transcript unchanged; IV measured unchanged |
| `2387e214aa` | #1006 | `/formal` reorganized: `Spec`, `Security`, `Bridge`, `Proofs`; paths move | No parameter. Every Lean citation changes path |
| `825354ef41` | #1207 | guest checks children's proofs in a loop of their own and opens every WHIR query | Guest only. No verifier parameter |
| `1dc254984e` | #1210 | one prover (tiers removed) | No |
| `17e7af99ca` | #1221 | leanXMSS at `lean-xmss@627950c`: key `P ‖ root`, big-endian leaf index | Claim bytes only. No |
| `029b584a0d` | #1223 | node size budget, arity 32 | `MAX_RECURSIONS = 32`, node budget (recursion parameters, §1) |
| `55333f2b79` | #1228 | hardcode the proof-of-work nonce bound | No (Lean 12770 here) |
| `ce9d18fe26` | #1230 | pruned leanXMSS key takes only `b` (bindings) | No |
| `e3869eba4a` | #1237 | **table constraints replaced by a bus interaction**; `bus.rs`, `layout.rs`, `lib.rs` | **Yes**: group list, `k`, `m` of the front phase |
| `345fad6194` | #1239 | bus slots and KECCAK words batched with fewer challenges; `bus.rs`, `lib.rs`, `transcript.rs` (doc) | **Yes**: front groups, `pubLead`; Lean 12770 to 12745 |
| `652b0d5b70` | #1094 | prove the pinned verifier on x86-64 and AArch64 | No parameter; changes `LIMITATIONS.md` |
| `a6dbe02005` | #756 | **guest and its compiler written in Lean** | New guest bytecode; `NodeRelation` is the guest's statement (§1 recursion, §8) |
| `eb4376b65a` | #1258 | guest cheaper to prove | Guest only |
| `c9cce8b576` | #1251 | aggregate leanPCS openings; `NodeStatement` gains a leanPCS list | Guest and aggregation only (leanPCS has its own verifier, `securityBits = 160`) |
| `80f9566a8c` | #1280 | **2^32 stack**, 800,000 node budget, leanPCS statements of 64 claims | **Yes**: `MAX_STACKED_LOG` 30 to 32, WHIR table 15 to 17 columns, `k_c` 7, Lean 12745 to 13787, `NODE_BUDGET` |
| `982946bf6b` | #1286 | leanPCS at `67e63be`, a commitment of its root alone | Aggregation only |

## 1. Static parameters

Every row is [V] unless marked. Paths: `crates/verifier/src/` for Rust unless stated.

| Parameter | `bc52cb9742` | `982946bf6b` | Where at the pin |
|---|---|---|---|
| `\|E\|` | `2^192` | `2^192` | `field.rs:112-131` (three `u64` limbs); `transcript.rs:97-100` |
| `SECURITY_BITS` | 128 | 128 | `transcript.rs:100`; Lean `Spec/Verifier/Parameters.lean:147` |
| `QUERY_GRINDING_BITS` | 17 | 17 | `whir.rs:25`; Lean `Parameters.lean:56` |
| Every other grind | none | none: `fold_grinding_bits = vec![0; ..]` (`whir.rs:118`), `grind_check(0)` returns at once (`transcript.rs:195-198`); the only non-trivial calls are `whir.rs:363`, `:394` | |
| `CHALLENGE_BITS` | 192 (lanes 0 to 3) | 192 | `transcript.rs:82-85` |
| Scalar | 24 B | 24 B | `transcript.rs:5` |
| Leaf words | 64 (level 0), 48 | 64, 48 | `whir.rs:350` |
| Keccak-f per leaf | 4, 3 | 4, 3 (`⌊8w/136⌋ + 1`) | `hash.rs:7` |
| Node | 64 B, 1 call | 64 B, 1 call | `merkle.rs:7-10` |
| Challenge lanes / PoW lane | 0 to 3 / 3 | 0 to 3 / 3 | `transcript.rs:82-85`, `:93` |
| Rate scalars, tag | 4, `DS_OBSERVE = 1`, `DS_POW_NONCE = 4` | same | `transcript.rs:17-20` |
| `MAX_STACKED_LOG` / `MIN_STACKED_LOG` | 30 / 16 | **32** / 16 | `layout.rs:102-103` |
| `MAX_STACKED_CLAIMS` | 512 | 512 | `lib.rs:133` |
| Ring switch group | 17 calls | 17 calls | `ring_switch.rs:9,73` |
| **`LEAN_QV_BOUND`** | 12767 | **13787** | `Verifier/Cost.lean:956-959`, `Errors.lean:37`, `ErrorBounds.lean:24` |
| `verifierPermCalls` | `12767·2^30` | `13787·2^30` | `Errors.lean:44`, `ErrorBounds.lean:26` |
| `IV_KECCAK_F` | 493,448 | 493,448 [M: every run prints `IV Keccak-f calls=493448`, 67,108,873 B] | `bytecode.rs:40-47` |
| Static `m_max` / `L` | 34 / 33 | **33** / **32** | model below; [V static] |
| Merkle trees `k_c` | 6 (7 with IV) | **7** (8 with IV) | `whir.rs` ladder at stack_log 31, 32 |
| Tree depths, rate 1 | 25..20 (s = 30) | 27, 26, 25, 24, 23, 22, 21 (s = 32); unchanged at s = 30 | `whir.rs:347` |
| Tree depths, rate 4 | 28..23 (s = 30) | 30, 29, 28, 27, 26, 25, 24 (s = 32) | |
| Level-0 queries, rate 1 | 223 to 226 | 222 to 223 | `whir.rs:36-41` |
| Max leaf hashes / node hashes (s = 32, rate 1) | 369 / 8,894 (s = 30) | 378 / 9,803 | model below |

**`LEAN_QV_BOUND` history** [V: `git grep` of `verifierQueries` on every commit]: 12767 at `bc52cb9742`; **12770** at `f8e8dad18e` (#1182) and still at `55333f2b79`; **12745** from `345fad6194` (#1239); **13787** from `80f9566a8c` (#1280, the `2^32` stack: `leanVmQueryBound = 1 + 1 + leanVmCost/4`, `leanVmQueryBound_eq`, `Verifier/Cost.lean:956-959`). This matches your notes: 12770 at `55333f2b` and 12745 later, and at the pin 13787.

**`anyCert_bound`** [V]: `Proofs/lean_vm/LeanVM/Protocol/EndToEnd/Sound/Statements.lean:532`, `(2⁻¹)^min(grindBits h, 64) · (anyCert O).ε h ≤ εmsg`, `εmsg = 2^-securityBits` (`Compile/SpecRules/Grind.lean:37`), `securityBits = 128`. **Yes, every Fiat-Shamir group still has error at most `2^-128` after its grind.** The cap `min(·, 64)` is inactive: `grindBits_le_of_reachable` gives `grindBits ≤ 64` (`Sound/Moves.lean:807`), and the verifier's only grinds are `Whir.queryGrindingBits = 17` (`Moves.lean:284`).

**Front groups** [V]: Lean's numerators are `≤ 2^-128` for `L ≤ 2^12` candidates (`Front/Spec.lean:26,41,213-219`): the bus fingerprint `N = L·2^(μ_bus+2) ≤ 2^12·2^43`; the public lead `pubLead L = 64 L/|E|` (`:35,148-151`, was `9L/|E|`). WHIR groups: `Whir/Params/Deployed.lean:35-51`, not recomputed.

**Static `m_max`, `L`, trees** [V static, with a model checked against the measurements]. The model is `params_v04.py` (`whir_groups`, `ladder`, `tree_shapes`, from the query table at `whir.rs:36-41`, the ladder at `whir.rs:61-75` and `sample_queries`, `whir.rs:176-195`). It reproduces the longest group of every measured run (asserted in `params_v04.py`, §6). Over all admitted shapes (rate 1 to 4, stack_log 16 to 32): **`m_max = 33`** at rate 1 and stack_log 30 to 32 (the query message that opens the level-0 tree, named `L1` in the logs: 223 queries, depth 27 at s = 32, 7 positions per challenge, 32 samples, one more for `λ`); the root OOD group is `stack_log` calls (32 at most); the ring-switch group is 17. **`L = 32`**. At most **7 trees**.

**`keccak256_transfer2`** [V]: still the route. `Proofs/lean_vm/LeanVM/Protocol/LeanVMRpm.lean:30-40` ("`Common.keccak256_transfer2` moves the event to the two-oracle random-oracle model, at a cost of `q²/2^508`"), `Proofs/common/Common/Keccak.lean:493`, `rpmError q = q²/2^508` (`Errors.lean:49`). **Cost term at the pin:** `soundnessErrorAS Q + (Q + 13787·2^30)²/2^508` (`LeanVMRpm.lean:40`). At `Q = 2^60` that is `(2^60 + 2^43.75)^2/2^508 ≈ 2^-388`. (`l15-report.md` §6 wrote `2^-368` for the same expression at 12767; that is a slip, the exponent is `-388` at both pins.)

**README security lines, verbatim** (`README.md:42-49`):

> ## security
>
> leanVM is designed for security:
>
>  * 128-bit ROM (64-bit QROM) soundness
>  * no proximity gap conjecture
>  * end-to-end formal verification
>  * a traditional hash function (Keccak-256)

**`formal/LIMITATIONS.md`, verbatim:**

> # Limitations
>
> What the end statements (`Security/Theorems.lean`) do not prove.
>
> ## The two key assumptions
>
> 1. **Keccak-f[1600] behaves like a random permutation.** The security bounds are proved with an ideal random permutation in its place. For leanVM this is the Fiat-Shamir heuristic.
> 2. **Recursion composes.** The guest's theorems cover one aggregation step. A node verifies its children with the real Keccak, so the whole tree follows from assumption 1 at every level, not from a theorem.
>
> ## The rest
>
> - Classical adversaries only, no quantum security.
> - The security of leanXMSS, leanSPHINCS and LeanDA is out of scope: here leanXMSS and leanSPHINCS are only their verifiers (`Spec/Schemes/LeanXmss.lean`, `Spec/Schemes/LeanSphincs.lean`), and LeanDA only what the guest's statements need of it, its commitment and its membership test (`Spec/Schemes/LeanDa.lean`): its encoding and its cell openings have no Lean specification.
> - leanXMSS's and leanSPHINCS's key generation and signers have no Lean specification here: nothing checks the Rust signers against one, only against their own known answers.
> - A statement's digest binds the statement only up to a Keccak-256 collision.
> - The Rust verifier and prover are tested against the Lean, not proved equal to it. Soundness depends on no honest prover, `Spec/Prover/` or `Spec/Guest/Prover.lean` (`tools/statement-scan.py` checks it): a difference between the Rust prover and the Lean one can cost completeness, not soundness.
> - Completeness assumes the node's witness: not proved that an honest prover can always build the batching hints, nor that `AggregateProof::verify` accepts an honest root.
> - The machine-code proofs cover the leanSPHINCS, leanXMSS and leanVM verifiers on x86-64 and AArch64 as the pinned builds compile them (`Bridge/rustc/build.sh`, `Bridge/rustc_vm/build.sh`), not as a workspace build with `target-cpu=native` does. The leanVM proof covers the pinned verifier's verdict and memory confinement, given a prepared program and the required memory regions. It does not cover the aggregation wrapper. The bindings run the proved code on Linux x86-64 and AArch64 only, and only in a binary whose link keeps the proved instructions. The proofs rest on what [`Proofs/lean_sig_asm/TCB.md`](Proofs/lean_sig_asm/TCB.md) and [`Proofs/lean_vm_asm/TCB.md`](Proofs/lean_vm_asm/TCB.md) list as checked or trusted, not proved: Kraken's instruction semantics and parsers, the assembler, the linker and the loader among them. Kraken's x86-64 `ret` reaches a non-canonical return address, where a processor faults ([AeneasVerif/kraken#301](https://github.com/AeneasVerif/kraken/issues/301)), so for a caller whose return address is non-canonical the x86-64 theorems describe a return the processor does not make (`TCB.md`, "x86-64 return to a non-canonical address").
> - The kernel checks each declaration once, when the build adds it. `lean.yml`'s nightly and manual runs replay every project's compiled modules through the kernel (`tools/kernel-replay.sh`); pull requests and pushes to `main` do not, and `check-all.sh` replays only `Bridge`, `elf`, `lean_sig_asm` and `lean_vm_asm`. The scans (`formal/tools`) forbid the ways to skip that check they can see in the source, but a metaprogram that builds an option name from pieces is out of their reach until the next nightly run.

**The (shape) hypothesis** [V static, as `l15-report.md` §3]. **Yes: every group's block count is still independent of the prover's move.** Method: every transcript read and sample site was listed (`git grep` for `next_scalars`, `next_scalar`, `next_digest`, `samples`, `sample`, `sumcheck`, `merkle`, `open`, `sample_queries` in `bus.rs`, `keccak.rs`, `lib.rs`, `ring_switch.rs`, `whir.rs`) and each count traced:
- `bus.rs:24-48`: the layer loop runs from `depth` (a function of the layout) down, with `step` from `layer % 2`; the children read `1 << step` scalars; `count` and `shared` are read values, not counts.
- `bus.rs:132`, `ring_switch.rs:73`, `keccak.rs:362,402,510,529`, `lib.rs:172,242-243,261`: constants (`BUS_BITS`, `2·RING_MAP_WIDTH`, `PRODUCT_BITS`, `LANE_BITS`, `K_BITS`) or `log_steps`/`segment_bits` from the shape.
- `bus.rs:262`: `table.width()`, from the table. `lib.rs:274-285`: the eight announced scalars come first, then `build_layout`, then the first root (`lib.rs:293`).
- `whir.rs`: counts from `WhirConfig` (`queries[level]`, `folds`, `mu`, `depth`), derived from `(stack_log, log_inv_rate)` before the level's root; the proof has no length fields (`transcript.rs` header).
The new bus changes the group *list*, not this property. Not machine-checked at the Rust level; at the Lean level `fits_leanVmVerifierProgram` and `same_sizes_same_skeleton` (§4) state it for the Lean verifier program.

**Recursion** [V]:
- **`MAX_RECURSIONS = 32`**: `aggregation/src/lib.rs:75`; enforced by `aggregate` (`node.rs:75-77`) and the Lean spec (`Spec/Aggregate.lean:340`). The guest's own limit: `Guest/Batch.maxRecursions` (`Spec/Aggregate.lean:338`); Lean `NodeRelation` takes at most 32 children (`Guest/Limits.lean:13-26,63`).
- **Node budget**: `NODE_BUDGET = 800_000` (`node.rs:32`), weight `8200` a child, `800` a blob, `16` a raw leanXMSS claim, `100` a raw leanSPHINCS claim, `12500` a raw leanPCS opening proof, `1` a child's claim (`node.rs:130-135`). **Checked by the prover only** (`node.rs:136`, and `nodeBudget` in the Lean spec of `aggregate`, `Spec/Aggregate.lean:352`): `Guest/Limits.lean:13-21` says the budget "`aggregate` enforces and the guest does not". The guest's proofs take the limits as hypotheses (`DeployedLimits`). The verifier does not check it either.
- **Depth**: **`NodeStatement` has no depth counter.** It is `⟨claims : NodeClaims, deferredClaim : BytecodeClaim⟩` (`Spec/Guest/Node.lean:63-66`), and `NodeClaims` is `⟨xmss, sphincs, leanPcs, daDigest⟩` (`:56-61`). Nothing bounds tree depth, as at `55333f2b`; the node budget bounds a node's fan-in, not the tree. So (depth) / (nodes) of sections 8.2 and 8.3 remain hypotheses.
- **Child-batching sub-transcript**: its own sponge, seeded from the hash of a label (`Spec/Guest/Batching.lean:105-127`: `seedInput (keccak256 batchingLabel)`), which absorbs the child count and the children's padded claim words, squeezes `λ`, then runs a sumcheck whose rounds each absorb two scalars and squeeze one. **Every group has length `m = 1`** (the group is one squeeze; `Guest/Batch/Transcript.lean:224-225` fixes `M = 33`, the guest's `2^23`-word bytecode, `QV = 467`). **Lean's bound:** `batch_sound_aux`, `Guest/Batch/Transcript.lean:219-235`: probability at most `(Q + 2^9)·2^-186 + (Q + 2^9)^2·2^-255` (from `63·2^-192 ≤ 2^-186` per query, `batch_node_sound`). It is a term outside Theorem C_I: it belongs to the aggregation-soundness hypothesis of §8.2 and §8.3.

## 2. Measured counts [M]

**Method.** `work/leanVM-main-fs-v11`: a scratch worktree at the pin with counters in `Sponge` and `Transcript` (`crates/verifier/src/transcript.rs`, `lib.rs`, `whir.rs`; a port of `work/fs-counters.patch`, which does not apply to this tree), printed when `LEANVM_FS_COUNT` is set, in checked walks only. Build: `cargo +1.99.0 build --release -p leanvm-bench` (Rust 1.99.0; the default 1.88 cannot build the workspace). Run: `LEANVM_FS_COUNT=1 leanvm-bench --log-inv-rate 1 aggregate --xmss N` (the `--prover` flag no longer exists: one prover, #1210), one native verification of the proof the bench produced. Logs: `work/logs/v11/agg{16,64,256,1024,1300,2048}.log`; the numbers are in `params_v04.py` (`RUNS`). The runs were made one at a time (this machine has 8 GB of RAM).

| signatures | stack_log | `l` | `k` | `m_max` | `L` | groups `m>1` | trees | Merkle Keccak-256 | `q_V` (Lean units) | `q_V` (perm) | proof |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 16 | 21 | 773 | 430 | 21 | 20 | 22 | 4 | 3177 | 3951 | 498,284 | 251.6 KiB |
| 64 | 22 | 822 | 469 | 22 | 21 | 23 | 4 | 3525 | 4348 | 498,681 | 282.5 KiB |
| 256 | 24 | 895 | 523 | 24 | 23 | 26 | 5 | 4389 | 5285 | 499,657 | 305.1 KiB |
| 1024 | 26 | 956 | 564 | 26 | 25 | 26 | 5 | 5107 | 6064 | 500,436 | 328.7 KiB |
| 1300 | 26 | 971 | 577 | 26 | 25 | 27 | 5 | 5123 | 6095 | 500,467 | 344.4 KiB |
| 2048 | 27 | 998 | 592 | 29 | 28 | 27 | 5 | 5438 | 6437 | 500,811 | 341.7 KiB |
| 4096 | (28) | not measured | | | | | | | | | |

- **`l`** = 1 seed + duplex permutations of the transcript. `q_V` (Lean) = 1 IV + 1 seed + duplex + Merkle Keccak-256; `q_V` (perm) = 493,448 IV + 1 + duplex + Merkle Keccak-f. Every run: grinds `{17: 4}` (stack_log 21, 22) or `{17: 5}`, one per tree; **no group's first permutation has an empty buffer** (counter 0 in every run).
- **The same shapes now give a larger `stack_log`** than at `bc52cb9742` (1024 signatures: 26, was 25; 2048: 27, was 26) [I: the guest and the witness layout changed; I did not trace which commit].
- **4096 signatures: not measured.** This machine has 8 GB of RAM and swap capped near 12 GB. An earlier attempt (with other jobs running) reported a peak footprint of 12.5 GB and ended abnormally, and the laptop reset when several jobs ran together; a guarded `--low-memory` attempt was killed at 8.5 GB of swap. The 2048 run, alone, peaks at 7.9 GB footprint (2.36 GiB resident). 4096 would be stack_log 28. The static model covers it.
- **Time and memory** of the 2048 run: 19.3 s proving, 2.36 GiB peak (bench), 7.9 GB footprint.
- **Group lists** (`agg1300.log`, stack_log 26): `L0 OOD` m = 26; bus: 145 groups of m = 1, 2 of m = 2, 11 of m = 3, 1 of m = 5 (the fingerprint: slot point 4 plus `β`); Keccak reduction: 359 of m = 1, 1 of m = 2; public `r_m`: m = 3; ring switch + `λ_0`: m = 17; table `ξ` + sumcheck: 20 of m = 1; WHIR: 6 fold groups, then per level OOD (m = 20, 16, 12, 8) and query-with-`λ` (26, 8, 5, 4; the 17-bit grind before each) with 4 fold groups per level, and the final queries (m = 2).

**Extrapolation to stack_log 32** [I]. `k`: +27 per stack_log step (430 at 21 to 592 at 27); about 727 at 32, plus about 12 for the two extra WHIR levels. **Static bound used: `k = 850`** (v0.10 used 800 for about 700 at stack_log 30). `l`: +38 per step (773 at 21, 998 at 27): about 1,190 at 32, `l` below `2^11`. `q_V` (perm): about 501,000 to 502,000 (IV 493,448 plus `l` plus Merkle Keccak-f at most `1,357 + 9,803`); Lean's `verifierPermCalls = 13787·2^30` is the static bound. The shapes up to stack_log 32 cannot be proved on this machine.

## 3. Lean: `PQBridge` rebased onto the pin

**Branch `pq-bridge-v11`** (worktree `work/leanVM-pq-bridge-v11`; `pq-bridge-main` untouched); pushed to the fork `aryaethn/leanVM` only (never `leanEthereum`). Head **`491356cc15`** (`1db0e22be8`: the fix; `cede1e46e6`: L9; `491356cc15`: the stated target).

**The rebase:** the branch holds the six `pq-bridge-main` commits on top of the pin (made in the earlier, interrupted run of this task; I verified that `git merge-base` with `origin/main` is the pin, and that `PQBridge.lean` is byte-identical to `pq-bridge-main`'s and `PQBridge/Run.lean` differs only by the fix below). The files only move from `formal/lean_vm/` to `formal/Proofs/lean_vm/` (#1006). L15's port to 192-bit scalars and 32-byte roots (`e8d83c0435` is `a88007ae49` replayed) needs nothing more at the pin.

**Mechanical fixes needed at the pin** (one):
1. `PQBridge/Run.lean:273`, `rel_climbLevelsWithHash`: `Merkle.pairUp` is now generic in the digest width (`variable {w : ℕ}`, `Protocol/Merkle.lean:32,48`), so `rcases pairUp nodes bytes` left the width a metavariable and did not rewrite the `match` in `climbLevelsWithHash`. Now `rcases Merkle.pairUp (w := 4) nodes bytes with _ | ⟨pairs, bytes'⟩` (commit `1db0e22be8`).

**Build:** `lake build LeanVM.Protocol.PQBridge.Run` in `formal/Proofs/lean_vm`, **exit 0, 9467 jobs, no error**. Dependencies: the toolchain (`leanprover/lean4:v4.36.0`) and every package revision are the same as in the old worktree, so its built `.lake/packages` were cloned (copy-on-write) rather than rebuilt. **Check** (`Lean.collectAxioms` over every constant under `LeanVM.Protocol.PQBridge`): 281 theorem constants (178 written `theorem`/`lemma` declarations before L9, 184 after; the rest are auxiliary), 177 definitions, **no `sorry`**, **axioms: `propext`, `Classical.choice`, `Quot.sound` only**. A text search finds no `sorry`, `admit` or `axiom` in either file.

## 4. O1 to O5 at the pin (draft section 6.8's table)

All five hold at the pin. Lean names, with file:line in `work/leanVM-pq-bridge-v11/formal/Proofs/lean_vm/LeanVM/Protocol/` (`PQBridge.lean` unless stated); every one builds.

| ID | Lean name | Line | Holds |
|---|---|---|---|
| O1 plain messages | (no Lean fact: scalars are 24 B, a root a 32 B digest absorbed as two scalars) | `transcript.rs:171-179` [V] | Yes |
| O2 one transcript oracle | `fits_leanVmVerifierProgram` | `PQBridge.lean:722` | Yes |
| | `same_sizes_same_skeleton` | `:729` | Yes |
| | `stream_unique` | `:584` | Yes |
| | `group_start_along` | `:1094` | Yes |
| O3 statement binding | IV = `keccak(tag ‖ bytecode)`, 493,448 Keccak-f [M] | `bytecode.rs:40-47` [V] | Yes, unchanged |
| O4 shared Merkle oracle, shapes before roots | static: `whir.rs:347-350`, `lib.rs:274-293`; `k_c` = 7 | | Yes (§1, the (shape) paragraph) |
| O5 CDHZ's relaxed RBR knowledge soundness | `KState` | `PQBridge.lean:1257` | Yes |
| | `kstate_prover_move` | `:1539` | Yes |
| | `kstate_group` | `:1608` | Yes |
| | `accept_not_doomed_of_not_good` | `:1405` | Yes |
| | `D_at_first_commit'` | `:905` | Yes |
| | `node_at_C0` | `:1332` | Yes |
| | `no_challenge_C0` | `:1353` | Yes |
| | `anyCert_bound` | `EndToEnd/Sound/Statements.lean:532` | Yes: `≤ 2^-128` |

Changes since draft §6.8's table, which are now out of date there: the public `r_m` group has **3** calls and Lean's numerator `64L/|E|` (not 9 and `9L/|E|`); `k_c` is 7 trees (8 with the IV); a deeper leaf is still 384 B (3 calls); the group-start fact `Compile/Rom/Final.lean:1070` is unchanged; `grindBits ≤ 64` is `Moves.lean:807`.

## 5. `(prefix)`: do `stream_unique` and `group_start_along` give it?

**The hypothesis** (draft section 8.3, Setting): for `j < i`, group `j`'s input `x̂_j` is a function of group `i`'s input `x̂_i`.

**The two statements, verbatim** (`PQBridge.lean`):

```lean
theorem stream_unique (F : KeccakState → KeccakState) (ops ops' : List SOp) (sp : Sponge)
    (l : List KeccakState) (ho : ∀ o ∈ ops, o.Valid) (ho' : ∀ o ∈ ops', o.Valid)
    (hv : ValidPending sp.pending)
    (hlog : ((runOps F ops sp).run l).2 = ((runOps F ops' sp).run l).2)
    (hpend : ((runOps F ops sp).run l).1.pending = ((runOps F ops' sp).run l).1.pending) :
    ops.flatMap SOp.stream = ops'.flatMap SOp.stream
```
(`:584`): two runs from one sponge that log the same blocks and end with the same waiting scalars absorbed the same scalars and nonces.

```lean
theorem group_start_along (F : KeccakState → KeccakState) (sup : Supply) (σ : KeccakState)
    (bytecode : List K) (pd : Digest256) {h : List Ev}
    (hr : (leanVmVerifierProgram bytecode pd).Reachable h) (hb : Boundary h) (hne : h ≠ []) :
    ∃ sp l, (runHist F sup 0 h ⟨σ, [], none⟩).run [] = (sp, l) ∧ ValidPending sp.pending ∧
      ((((∃ h' x, h = h' ++ [Ev.read x]) ∨ ∃ h' ht w W, h = h' ++ [Ev.commit ht w W]) ∧
          sp.pending ≠ [] ∧ sp.ground = none ∧ TagLane (duplexInput sp) ∧
          ((squeeze (logPerm F) sp).run l).2 = l ++ [duplexInput sp]) ∨
        ((∃ h' b, h = h' ++ [Ev.grind b]) ∧ ∃ l' blk, l = l' ++ [blk] ∧ TagLane blk))
```
(`:1094`): at every group start the sponge's next permutation input has a nonzero tag lane.

**Answer: neither implies it, alone or together.** `stream_unique` says the *stream* (scalars and nonces absorbed) is determined by the logged blocks and the waiting scalars: an injectivity of one group's input, not a relation between two groups' inputs. `group_start_along` says each group start is a nonzero-tag block (the premise of Lemma C1: every group is a cell of `T`). Neither says where group `j`'s input ends inside group `i`'s, and neither says that this position is fixed by data in `x̂_i`.

**What does give it** (draft's Model I reading: `x̂` is the stream of tagged scalars and nonces absorbed up to the group start, `stream_from_blocks` recovering it from the blocks):
1. *The stream of a prefix is a prefix of the stream* (by definition of the stream as a `flatMap` over events).
2. *The stream length at the `n`-th event is fixed by the announced sizes*: `same_sizes_same_skeleton` (`:729`) says two returning histories with the same first eight events fit one skeleton, and a skeleton fixes how many scalars each event contributes (read 1, challenge 0, grind 1, commit 2, opening 0).

**Proved in PQBridge, section L9** (commits `cede1e46e6` and `491356cc15`; `PQBridge.lean:1681-1785`, builds, standard axioms only):
- `histStream` (`:1681`): the stream a history absorbs, `evOps`' scalars in order. `histStream_append` (`:1685`): `histStream (h ++ h') = histStream h ++ histStream h'`.
- `fits_streamLen` (`:1722`): `Fits cs p h sk → h.map evStreamLen = sk.map opStreamLen`: a skeleton fixes every event's contribution (`evStreamLen`, `opStreamLen` at `:1697`, `:1705`).
- `stream_prefix_of_sizes` (`:1739`): two histories on which the verifier **returns** and that announce the same sizes absorb the same number of scalars in their first `n` events, for every `n`.
- **`group_stream_prefix` (`:1761`):** for such histories `hist`, `hist'` and any `n`, `∃ L, histStream (hist.take n) = (histStream hist).take L ∧ histStream' (hist'.take n) = (histStream' hist').take L`. So group `j`'s input is the first `L` scalars of group `i`'s, and `L` is a function of the announced sizes (the first eight scalars of `x̂_i`) and of `j`: **(prefix) holds for prefixes of returning histories.**

**What is not proved**, stated as a target with no proof and no `sorry`: `PrefixPartialTarget bytecode pd` (`PQBridge.lean:1776`), (prefix) for two **reachable** histories that announce the same sizes but need not return (a prover that stops, or a run that reaches `VerifierProgram.fail`): their `n`-event streams have the same length. It is a `def ... : Prop`, so the build is unaffected. I did not try to prove it.

**This is not needed by draft section 8.3.** Step 2's winning group sits on a run on which the verifier returns, so the relation `R(x̂, y)` can be restricted to inputs that are prefixes of returning histories; restricting changes neither the density bound of Lemma F_I (T) nor the tuple count of (H). Also not done: the single theorem that identifies `histStream` with the Model-I encoding `enc` of §3 (`stream_from_blocks`, `PQBridge.lean:559`, identifies the blocks' decoding plus the waiting scalars with the stream, which is `histStream`'s `flatMap`; I did not assemble them into one statement).

## 6. `params_v04.py` and `repin_v11_check.py`

**`params_v04.py`** (style of `params_v03.py`): the pin's constants with file:line, the front-phase table, the six measured `RUNS`, the pin's WHIR query table (verbatim, 17 columns), a static model of the groups and trees (asserted against every run's measured longest group and counters), and the two dicts in `theoremA_bounds_v0.10.py`'s format:

```
LEANVM_PIN_V11: log_eps_star=-128, sigma=256, k=850, q_v=13787, q_pi=1024, log_lmax=36, r_min=192
Q2II_PIN_V11:   log_eps_star=-128, log_v_g=11, m=33, log_L=13, log_M=40, log_cap=576, log_s=1600,
                log_ell=24, lam=576.0, s0=1
```

Against `LEANVM_MAIN` (`k=800, q_v=12767, log_lmax=34`) and `Q2II_MAIN` (`m=34`): `k` 800 to 850 [I], `q_v` 12767 to 13787 [V], `log_lmax` 34 to 36 [I: stack_log 32 plus rate 4], `m` 34 to 33 [V static]. `k_c` is an argument, not a key: 7 at the pin (6 before). Each value carries a comment saying where it comes from.

**`repin_v11_check.py` output, verbatim** (`python3 -I repin_v11_check.py`, exit 0; the assertions on the old-dict rows passed):

```
====================================================================================================
bc52cb9742 (v0.10 dicts LEANVM_MAIN, Q2II_MAIN; k_c = 6)
  log_eps_star=-128, sigma=256, k=800, q_v=12767, q_pi=1024, log_lmax=34, r_min=192
====================================================================================================

  C = 80: log2 t with bound <= 1 (<= 1/2)
    Theorem A_I, Thm. 11.3 (theorem_A_KS) :  59.84 ( 59.34)
    Theorem A_II, direct                  :  60.84 ( 60.34)
    Theorem C_I at N = 1 (= A_I direct)   :  60.84 ( 60.34)
    tree, fan-out 32:   d      N_d    C_II               C_I
                      0        1     60.84 ( 60.34)    60.84 ( 60.34)
                      1       33     60.84 ( 60.34)    60.84 ( 60.34)
                      2     1057     60.84 ( 60.34)    60.84 ( 60.34)
                      3    33825     60.84 ( 60.34)    60.84 ( 60.34)

  C = 24  (PROVISIONAL constant 24): log2 t with bound <= 1 (<= 1/2)
    Theorem A_I, Thm. 11.3 (theorem_A_KS) :  60.71 ( 60.21)
    Theorem A_II, direct                  :  61.71 ( 61.21)
    Theorem C_I at N = 1 (= A_I direct)   :  61.71 ( 61.21)
    tree, fan-out 32:   d      N_d    C_II               C_I
                      0        1     61.71 ( 61.21)    61.71 ( 61.21)
                      1       33     61.71 ( 61.21)    61.71 ( 61.21)
                      2     1057     61.71 ( 61.21)    61.71 ( 61.21)
                      3    33825     61.71 ( 61.21)    61.71 ( 61.21)
====================================================================================================
982946bf6b (params_v04.py LEANVM_PIN_V11, Q2II_PIN_V11; k_c = 7)
  log_eps_star=-128, sigma=256, k=850, q_v=13787, q_pi=1024, log_lmax=36, r_min=192
====================================================================================================

  C = 80: log2 t with bound <= 1 (<= 1/2)
    Theorem A_I, Thm. 11.3 (theorem_A_KS) :  59.84 ( 59.34)
    Theorem A_II, direct                  :  60.84 ( 60.34)
    Theorem C_I at N = 1 (= A_I direct)   :  60.84 ( 60.34)
    tree, fan-out 32:   d      N_d    C_II               C_I
                      0        1     60.84 ( 60.34)    60.84 ( 60.34)
                      1       33     60.84 ( 60.34)    60.84 ( 60.34)
                      2     1057     60.84 ( 60.34)    60.84 ( 60.34)
                      3    33825     60.84 ( 60.34)    60.84 ( 60.34)

  C = 24  (PROVISIONAL constant 24): log2 t with bound <= 1 (<= 1/2)
    Theorem A_I, Thm. 11.3 (theorem_A_KS) :  60.71 ( 60.21)
    Theorem A_II, direct                  :  61.71 ( 61.21)
    Theorem C_I at N = 1 (= A_I direct)   :  61.71 ( 61.21)
    tree, fan-out 32:   d      N_d    C_II               C_I
                      0        1     61.71 ( 61.21)    61.71 ( 61.21)
                      1       33     61.71 ( 61.21)    61.71 ( 61.21)
                      2     1057     61.71 ( 61.21)    61.71 ( 61.21)
                      3    33825     61.71 ( 61.21)    61.71 ( 61.21)

old-dict rows reproduce the v0.10 and 8.2/8.3 figures: asserted above (59.84 / 60.84 / 61.71, 60.71, trees 60.84 and 61.71)

change from bc52cb9742 to 982946bf6b, bits at the bound <= 1:
  C = 80: A_I Thm 11.3 +0.0000, A_II direct +0.0000, C_I, N = 1 +0.0000
  C = 24: A_I Thm 11.3 +0.0000, A_II direct +0.0000, C_I, N = 1 +0.0000
```

**Reading.** The old-dict rows reproduce 59.84, 60.84, 61.71 (and 60.71, and the tree columns); the new dicts give the same figures to four decimals. The new parameters enter only terms below `2^-56` at `t = 2^60` (the Merkle terms, `κ_com` through `q_V` and `k_c`, and the guessing term through `k`); the leading term `C (q+1)(t+V) κ*` depends on `κ* = 2^-128` and on `k` only through `t + k`.

## 7. Part 5 (optional, L12): the aggregation guest's in-circuit verifier

**Done, statically and at the statement level only.**
- **What I read:** `Security/GuestSoundness.lean:123-175` and `Guest/Limits.lean`. The guest's statement is `NodeRelation` (`GuestSoundness.lean:123`); the children's part is `ChildrenProven bytecode iv witness := ∀ child ∈ witness.children, verifyDeferred bytecode iv (statementDigest iv child.statement) child.freshClaim child.proof = true` (`:112`), "the deferring verifier (`verifyDeferred`, the guest program's `verify_sub`) accepts its proof". So the in-circuit verifier is **specified as the Lean verifier `verifyDeferred`**, the same specification (`Spec/Verifier/`) that the native verifier is tested against (`LIMITATIONS.md`: "tested against the Lean, not proved equal"; #1094 proves the native verifier's verdict on x86-64 and AArch64 as compiled). The guest program is in `Guest/Program/`, its acceptance proofs in `Guest/B1/VerifySub/AcceptRun.lean` (`childVerifierStart`, `Guest/AcceptableChild.lean:104`).
- **What follows for O4 (j) and O2 at the statement level:** the in-circuit verifier accepts a child iff `verifyDeferred` does, so the tree shapes and the transcript layout the guest checks are those of `Spec/Verifier/` (the WHIR ladder and query table of `Spec/Verifier/Whir.lean` and `Parameters.lean`, the transcript of `Spec/Verifier/Transcript.lean`). The native verifier's shapes (§1) are the same functions of `(stack_log, log_inv_rate, layout)` by the tests that compare them to the Lean spec [I].
- **Guest restrictions on a child** (`Guest/Limits.lean:21-31`): a child's stack log at least 20 and its proof at most 4,096 scalars (`AcceptableChild`).
- **Not done:** a line-by-line comparison of the guest program's tree-shape code against `whir.rs`, and of its sponge discipline against `transcript.rs`. The statement-level argument above is what I can support. `crates/aggregation/src/placeholders.rs` re-derives the native configuration per candidate (`aggregation`'s placeholder emitter, `whir.rs:30-32` comment) and was not read in full.

## 8. Not done, and what to check

- **4096 signatures (stack_log 28) not measured** (memory). The static model covers every shape; the extrapolation of `k` and `l` to stack_log 32 is [I] (§2).
- **`k = 850` is a margin choice** [I], as `k = 800` was in v0.10. It enters only terms below `2^-56`.
- **WHIR numerators** are Lean's `≤ 2^-128`, not recomputed (as in `params_v03.py`).
- **(prefix) for histories that need not return** is a stated target, not proved (`PrefixPartialTarget`, §5); returning histories are proved, which is what section 8.3 needs. The link from `histStream` to the §3 encoding `enc` is by `stream_from_blocks`, not a single theorem.
- **Part 5**: statement-level only (§7).
- **The `-v11` worktrees pre-existed** from an interrupted run; I re-verified each is at the pin, re-ran the 16, 2048 and 4096 benchmarks one at a time, and made the Lean build myself, so the report does not rely on their earlier state. 4096 stopped at the memory watchdog.
- **Draft text to update after this report** (not edited here: the task forbids touching the posted files): draft §6.8's "public `r_m` group now has 9 calls" (now 3, Lean numerator `64L/|E|`), "`k_c = 6`" (7), "`LEAN_QV_BOUND = 12767`" (13787); the `ca09ce81`/`bc52cb9742` pin statements; every `formal/lean_vm/` path (now `formal/Proofs/lean_vm/`); the sentence about the keccak transfer cost `2^-368`.
- **To check next:** that `Q2II_PIN_V11["m"] = 33` and `LEANVM_PIN_V11["k"] = 850` are what the draft wants as conventions (they follow the v0.10 conventions: static `m_max`, `k` a static bound); and whether to carry `k_c = 7` through §6.4 and §8's text.
