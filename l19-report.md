# L19: re-pinning the analysis to leanVM main `e002d60ef9` (draft v0.11)

The analysis (draft v0.11, `l17-report.md`, `params_v04.py`) was pinned to `982946bf6b` (2026-12-29, `PROTOCOL_VERSION` 20). This report re-reads leanVM at `e002d60ef9` (2026-12-31, `PROTOCOL_VERSION` 24, 7 commits later).

- **[V]** read in code at `e002d60ef9`, with file:line (paths relative to the leanVM root; Lean paths under `formal/`; `Proofs/lean_vm/LeanVM/` abbreviated `LV/`).
- **[M]** measured, method stated (item 7).
- **[I]** inferred.

## Headline

**Nothing in the arithmetic of the headline moves.** `repin_v12_check.py` (new, runs the unedited bound scripts) gives, at `C = 80`, 59.84 (Thm. 11.3) and 60.84 (A_II direct, C_I at N = 1, C_II and C_I at fan-out 32, depths 0 to 3), and at `C = 24` 60.71 and 61.71: the same to four decimals as at `982946bf6b` and `bc52cb9742` (item 7). One constant changed (`verifierQueries` 13787 to 13786), and it enters only terms far below `2^-56`.

**What changed, in the order of your items:**
- **#1289 (a level-0 leaf is the committed lanes, lane 0 first):** a level-0 Merkle leaf is now `8·lanes` bytes with no zero prefix; `lanes` is 33 to 64 for every proof with `stack_log ≥ 17` (measured 47 to 57). **This answers L14 and widens L13**: the seed input is the first Keccak-f input of a level-0 leaf in every such proof (was: only if `lanes = 64`), and a three-call replay (seed, duplex 1, duplex 2) needs `lanes ≥ 51`, which two of the five measured honest shapes have (item 3c). The draft's O4 argument (§6.5, "Level-0 leaves") is stale, its conclusion stands.
- **#1290 (aggregate theorems):** `Security/` now states aggregate knowledge soundness and completeness, in the random-permutation model, for **one** aggregation step; children are verified over the real Keccak-f (item 4).
- **#1293 (LeanDA at 160 bits):** SHAKE256-320 digests enter the node **statement**, never the leanVM verifier's transcript (item 5). leanPCS's own opening-proof transcript is the same duplex code seeded by a SHAKE output; it runs inside the guest.
- **#1298 (public input as two boundary reads on the bus):** the public input's own challenge and its 3-call `public r_m` group are gone; the seed is unchanged. `verifierQueries` is one less, `l` is one less at every shape; `k`, `m_max`, `L` and the tree count are unchanged (item 6, 7).
- **#1294 (DEREF):** 13 columns, not 15. No group changes; the guest's bytecode changes but stays `2^23` words, so the IV is still 493,448 Keccak-f calls [M].
- **README** (`e002d60ef9`): "128-bit soundness in the RPM (Random Permutation Model), ≈ 64-bit QRPM (quantum RPM)", "The QRPM soundness proof is still WIP", and the commit message links your ethresear.ch update. The 64 bits are named there "the generic Grover ceiling on a 2^-128 event, not a proved bound". The draft's ceiling is 63.65 and its proved figures are 59.84 / 60.84 (item 2).
- **Lean:** `PQBridge` rebased onto the pin as `pq-bridge-v12` (head `6b3c7b25f7`). The rebase was not a plain replay: `VerifierProgram.commit` lost its `row` argument. The fix drops that binder in 2 files and changes 2 statements; no proof is rewritten (item 8).

**What did not change:** `|E| = 2^192`, `SECURITY_BITS = 128`, the single 17-bit grind before each WHIR query message, 24-byte scalars, the duplex, the seed input (IV lanes 0 to 3, public input lanes 4 to 7, rest zero), 192-bit challenge, proof of work in lane 3, 64-byte nodes, 48-word deeper leaves, the IV (493,448 Keccak-f), `MAX_STACKED_LOG` 32 (7 trees, 8 with the IV), `MAX_RECURSIONS` 32, the node budget (800,000, prover-checked only), the route through `keccak256_transfer2`, `anyCert_bound` at `2^-128`.

## 0. Setup

- `git fetch origin` in `work/leanVM`; `origin/main` = **`e002d60ef9c6ed454a5f443d66bf050b0925bf72`** ("docs: QRPM soundness is about 64 bits, its proof still WIP", Tom Wambsgans, 2026-12-31). `PROTOCOL_VERSION = 24` (`crates/aggregation/src/lib.rs:78`). Expected hash confirmed [V].
- Worktrees: `work/leanVM-main-v12` (detached at the pin, read only), `work/leanVM-main-fs-v12` (scratch, detached at the pin, the L17 counters patch ported: one conflict in `lib.rs` resolved by dropping the removed `public r_m` phase), `work/leanVM-pq-bridge-v12` (branch `pq-bridge-v12`). `work/leanVM-main-v11`, `-fs-v11`, `-pq-bridge-v11` and the others untouched.
- Pushed to the fork `aryaethn/leanVM` only (never `leanEthereum`): branch `pq-bridge-v12`.
- The machine has 8 GB of RAM. Every build and benchmark ran alone, under a swap watchdog (kill above 9 GB; the peak was 5.6 GB).

## 1. The 7 commits `982946bf6b..e002d60ef9`

Marks: **T** transcript or duplex; **G** Fiat-Shamir groups; **Gr** grinding; **M** Merkle leaf or node hashing; **S** node statement or its digest; **A** aggregation; **F** `formal/Security`; **L** `formal/LIMITATIONS.md`; **R** README's security lines. `PV` = `PROTOCOL_VERSION` after the commit.

| Commit | PR | Date | What | Marks | PV |
|---|---|---|---|---|---|
| `e8ad6137b5` | #1290 | 12-30 | allow empty aggregations (`node.rs`: the "nothing to publish" error is gone), prove aggregate completeness; `Security/AggregateSoundness.lean`, `AggregateCompleteness.lean` new, `Corollaries.lean` deleted, `Theorems.lean` gains both; `Spec/Aggregate.lean` split into `Spec/Aggregate/{Prover,Verifier}.lean` | **A, F, L** (README: the `Security/` row of the formal table only) | 20 |
| `eaeedfd157` | #1289 | 12-30 | a level-0 Merkle leaf is the committed lanes, lane 0 first; `transcript.rs` `open_merkle` loses `row_words`; `whir.rs` `lanes_of`; `keccak256` loses the zero-prefix state; leanPCS commits its 64 lanes lane 0 first; Lean proofs and machine-code proofs ported | **M, T** (reads only; absorbs nothing new), A (`cells.rs`, `child.rs`, `lean_pcs_opening_proofs.rs`) | 21 |
| `4747573cd9` | #1291 | 12-30 | README: the two benchmark tables side by side | README benchmark tables only; **not** R | 21 |
| `0ec93dd9bb` | #1293 | 12-31 | LeanDA at 160 bits, SHAKE256-320 digests; `verifier/src/da.rs` (22 lines), `aggregation/src/statement.rs`, `lean_da`, `Spec/Schemes/LeanDa.lean`, `Security/GuestSoundness.lean` (4 lines) | **S, A, F** | 22 |
| `9f8297c52c` | #1294 | 12-31 | DEREF stores a local word, no store modes: `layout.rs` (13 DEREF columns), `bytecode.rs` (validity), `Security/CostMachine.lean` (3 lines), guest proofs; the README's formal table | **G** (fewer scalars, no group change [M]); IV preimage changes content, not size [M] | 23 |
| `263443b6e3` | #1298 | 12-31 | the public input as two boundary reads on the bus: `bus.rs`, `lib.rs` (the `public_challenge` sample and its 3 column claims removed), `layout.rs`, `Spec/Verifier/{Bus,Lib,Layout}.lean`, `Front/PubPhase.lean` deleted (348 lines), `aggregation/src/claim_pool.rs` | **G, T** (no new absorb: one sample fewer), **A** (`claim_pool.rs`); `verifierQueries` 13787 to 13786 | 24 |
| `e002d60ef9` | — | 12-31 | README: the security bullet and a WIP line | **R** | 24 |

Your known list (#1289, #1290, #1291, #1293, #1294, #1298, `e002d60`) is exactly the range. No commit touches `crates/verifier/src/hash.rs`, `field.rs`, the WHIR query table or any grind [V: `git diff 982946bf6b..HEAD --stat` on those paths is empty].

## 2. Constants and names

| Item | Value | Where at `e002d60ef9` | At `982946bf6b` |
|---|---|---|---|
| `SECURITY_BITS` | 128 | `crates/verifier/src/transcript.rs:100`; Lean `Spec/Verifier/Parameters.lean:147` | same |
| `QUERY_GRINDING_BITS` | 17 | `crates/verifier/src/whir.rs:25`; Lean `Spec/Verifier/Parameters.lean:56`; the two non-trivial grinds `whir.rs:365`, `:397`; fold grinding 0 (no-op) `whir.rs:319`, `transcript.rs:195-200` | `:25`, `:363`, `:394` |
| `MAX_RECURSIONS` | 32 | `crates/aggregation/src/lib.rs:75` | same |
| where the child limit is enforced | — | prover: `crates/aggregation/src/node.rs:76-77`; Lean spec: `Spec/Aggregate/Prover.lean:194`, `Spec/Guest/Batching.lean:62` (`maxRecursions`); **the guest program: `LV/Guest/Program/AggregationNode.lean:160`, `assert log nChildrenG < MAX_RECURSIONS + 1`** (`Config.lean:574`); the verifier crate checks nothing | `node.rs:75-77` |
| `NODE_BUDGET` | 800,000, prover-checked only | `node.rs:33`, `:137`; `LV/Guest/Limits.lean:13-21` | `node.rs:32,136` |
| `PROTOCOL_VERSION` | **24** | `aggregation/src/lib.rs:78` | 20 |
| `MAX_STACKED_LOG` / `MIN` | 32 / 16 | `crates/verifier/src/layout.rs:102-103` | same |
| `verifierQueries` | **13786** | `LV/Protocol/Errors.lean:37`, `ErrorBounds.lean:24`; `verifierPermCalls = 13786 · 2^30` `Errors.lean:44`, `ErrorBounds.lean:26` | 13787 |
| `keccak256_transfer2` | present | `Proofs/common/Common/Keccak.lean:493`; used `LV/Protocol/LeanVMRpm.lean:36-40` (cost `(Q + 13786·2^30)²/2^508`, `rpmError` `Errors.lean:49`) | same, 13787 |
| `pathsOf_ideal2` | present | `Proofs/common/Common/Keccak.lean:350` | same |
| `soundnessErrorAS` | present | `LV/Protocol/LeanVMSoundAS.lean:56`; `soundnessRpmAS_le_statement` `:142` (for `Q ≤ 2^128`) | same |
| `anyCert_bound` | present, statement unchanged | `LV/Protocol/EndToEnd/Sound/Statements.lean:517` (was `:532`): `(2⁻¹)^min(grindBits h, 64) · (anyCert O).ε h ≤ εmsg`; `grindBits_le_of_reachable` `Sound/Moves.lean:616` | `:532` |
| `seedBlock_injective` | **absent in leanVM** | it is a field of VCVio's `DuplexGrindingProtocol` (PR #1509), not a leanVM name; `git grep seedBlock` finds only the unrelated `seedBlockM` (`LV/Ram/Price/Extractor/AsmSponge.lean:165`) | absent |

**README's security bullets, verbatim** (`README.md:34-41`, and the WIP line `:48`):

> ## security
>
> leanVM is designed for security:
>
>  * 128-bit soundness in the RPM (Random Permutation Model), ≈ 64-bit QRPM (quantum RPM)
>  * no proximity gap conjecture
>  * end-to-end formal verification
>  * a traditional hash function (Keccak-256)

> - The QRPM soundness proof is still WIP.

(At `982946bf6b` the first bullet was "128-bit ROM (64-bit QROM) soundness".)

**`formal/LIMITATIONS.md`, verbatim** (`:1-18`; changed since `982946bf6b` by #1290, lines 8, 14, 15, 16):

> # Limitations
>
> What the end statements (`Security/Theorems.lean`) do not prove.
>
> ## The two key assumptions
>
> 1. **Keccak-f[1600] behaves like a random permutation.** The security bounds are proved with an ideal random permutation in its place. For leanVM this is the Fiat-Shamir heuristic.
> 2. **Recursion composes.** The guest's and the aggregation's theorems, soundness and completeness, cover one aggregation step. A node verifies its children with the real Keccak, and a valid request's children verify with it (`Request.Valid`), while the theorems' own proofs are made and verified with the ideal permutation. So the whole tree follows from assumption 1 at every level, not from a theorem.
>
> ## The rest
>
> - Classical adversaries only, no quantum security.
> - The security of leanXMSS, leanSPHINCS and LeanDA is out of scope: here leanXMSS and leanSPHINCS are only their verifiers (`Spec/Schemes/LeanXmss.lean`, `Spec/Schemes/LeanSphincs.lean`), and LeanDA only what the guest's statements need of it, its commitment and its membership test (`Spec/Schemes/LeanDa.lean`): its encoding and its cell openings have no Lean specification.
> - leanXMSS's and leanSPHINCS's key generation and signers have no Lean specification here: nothing checks the Rust signers against one, only against their own known answers. leanPCS's prover has none either.
> - A statement's digest binds the statement, its DA root included, only up to a Keccak-256 collision. A proof can also be accepted for a DA root whose digest is zero, which needs a Keccak-256 preimage of zero.
> - The Rust verifier and prover are tested against the Lean, not proved equal to it. Soundness depends on no honest prover, `Spec/Prover/`, `Spec/Guest/Prover.lean` or `Spec/Aggregate/Prover.lean` (`tools/statement-scan.py` checks it): a difference between the Rust prover and the Lean one can cost completeness, not soundness.
> - The machine-code proofs cover the leanSPHINCS, leanXMSS and leanVM verifiers on x86-64 and AArch64 as the pinned builds compile them (`Bridge/rustc/build.sh`, `Bridge/rustc_vm/build.sh`), not as a workspace build with `target-cpu=native` does. The leanVM proof covers the pinned verifier's verdict and memory confinement, given a prepared program and the required memory regions. It does not cover the aggregation wrapper. The bindings run the proved code on Linux x86-64 and AArch64 only, and only in a binary whose link keeps the proved instructions. The proofs rest on what [`Proofs/lean_sig_asm/TCB.md`](Proofs/lean_sig_asm/TCB.md) and [`Proofs/lean_vm_asm/TCB.md`](Proofs/lean_vm_asm/TCB.md) list as checked or trusted, not proved: Kraken's instruction semantics and parsers, the assembler, the linker and the loader among them. Kraken's x86-64 `ret` reaches a non-canonical return address, where a processor faults ([AeneasVerif/kraken#301](https://github.com/AeneasVerif/kraken/issues/301)), so for a caller whose return address is non-canonical the x86-64 theorems describe a return the processor does not make (`TCB.md`, "x86-64 return to a non-canonical address").
> - The kernel checks each declaration once, when the build adds it. `lean.yml`'s nightly and manual runs replay every project's compiled modules through the kernel (`tools/kernel-replay.sh`); pull requests and pushes to `main` do not, and `check-all.sh` replays only `Bridge`, `elf`, `lean_sig_asm` and `lean_vm_asm`. The scans (`formal/tools`) forbid the ways to skip that check they can see in the source, but a metaprogram that builds an option name from pieces is out of their reach until the next nightly run.

(Gone from `982946bf6b`'s list: "Completeness assumes the node's witness: not proved that an honest prover can always build the batching hints, nor that `AggregateProof::verify` accepts an honest root", now proved as `AggregateCompleteness`.)

## 3. #1289: a level-0 leaf is the committed lanes, lane 0 first

**Code** [V]: `crates/verifier/src/whir.rs:359-361` (`leaf_words = if level == 0 { lanes } else { 3 << fold_count }`); `:163-174` (`lanes_of`: level 0 pads the `lanes` words with zero lanes up to `2^fold_count` after the opening, not in the hash); `transcript.rs:211-240` (`open_merkle` reads `8·leaf_words` bytes per opened position from the back cursor, `:225`; no zero prefix); `merkle.rs:6-13` (`hash_pair`: `left ‖ right`, 64 B; `hash_leaf`: the words' 8-byte little-endian encodings, **no tag, no length prefix**); `crates/keccak256/src/lib.rs` loses `zero_prefix_state` and `hash_from_state`.

### 3a. Byte lengths, and what keeps leaf and node hashes apart

- **Level-0 leaf: `8·lanes` bytes**, `lanes ∈ [1, 64]` in general (`layout.rs:829-834`: `committed_lanes(placed, stack_log) = ⌈placed / 2^(stack_log−6)⌉`, and the test `layout.rs:1060` asserts the range `1..=64`). With `stack_log = max(16, ⌈log2 placed⌉)` (`layout.rs:816-827`, `multilinear.rs:134-144`, blocks laid end to end, largest first, so the total is `placed`), **`stack_log ≥ 17` forces `placed > 2^(stack_log−1)` and so `lanes ∈ [33, 64]`, that is 264 to 512 B** [V]. Only `stack_log = 16` (the floor; the guest requires a child's stack log at least 20, `LV/Guest/Limits.lean:30-33`) allows `lanes < 33`. Measured [M]: 47, 57, 49, 48, 56 words at `stack_log` 21, 22, 24, 26, 26.
- **Deeper leaf: 384 B** (`3 << 4` words, `whir.rs:361`). **Inner node: 64 B** (`merkle.rs:7-9`).
- **Can a level-0 leaf have an inner node's length? Yes**, at `lanes = 8` (64 B), which needs `stack_log = 16` [V lengths; I did not decide reachability: the prover has 7 table heights and the memory size to tune `placed ∈ (7·2^10, 8·2^10]`, so I expect yes]. **It can have a deeper leaf's length** at `lanes = 48` (384 B): that one is **measured**, agg1024 has `leaf_words = 48` at level 0 and 48 at every deeper level [M, `work/logs/v12/agg1024.log`].
- **What keeps their hashes apart: nothing at the hash level.** There is no domain tag, no length prefix, no leaf/node byte: a 64 B leaf and a node with the same 64 bytes have the same digest. What separates them is the verifier's **position in the path**: a path is exactly `height` applications of `hash_pair` above one `hash_leaf`, at the height and leaf width the verifier fixed before it saw the root (3b). Two openings of one root at one index with different leaves give, bottom up, a first level whose two inputs differ and whose outputs agree, a Keccak-256 collision at that level; the level determines whether the inputs are leaves or nodes, so leaf/node length coincidences cannot be used [I, standard fixed-depth argument]. The draft's extractor (`MTExtract` reads down from a root, "the unique rooted pair with the required digest and format", §6.5) uses the depth and the width the same way.

### 3b. Where the verifier gets each root's (height, width)

- **Level 0 (the stack's root)** [V, `crates/verifier/src/lib.rs`]: the prover's announced scalars (`log_memory`, the table row counts, `log_inverse_rate`) are read and absorbed at `:271-279` (`transcript.next_scalars(2 + N_TABLES)`, each checked to have zero high limbs); `build_layout(bytecode, log_memory, &table_rows)` (`:283`) gives `stack_log` and `stack_lanes` (`layout.rs:816-827`, `:925`); only then is the root read, `:290` (`transcript.next_digest()`). The tree's **height** is `mu + level_rate` with `mu = stack_log − 6` (`whir.rs:356-358`, `derive_config(stack_log, log_inv_rate)` `lib.rs:153`), its **width** `leaf_words = stack_lanes` (`lib.rs:141-158`, `whir.rs:361`).
- **Levels ≥ 1**: height from the same configuration (`whir.rs:358`), width `3 << fold_count` = 48, both constants of `(stack_log, log_inv_rate)` [V].
- **So: from data absorbed into the transcript before the root, and from the statement only through the bytecode's size (`log_bytecode`); not from the proof's later bytes.** **The prover chooses the width**, through the announced sizes (within the windows `MIN_LOG_MEMORY = 1..MAX_LOG_MEMORY = 30`, `rows ≤ 2^30`, `layout.rs:95-100`): for `stack_log ≥ 17` any `lanes` in `[33, 64]` that the sizes can reach [V bounds; which are reachable: not enumerated]. **Draft §6.5 step (j) and L10 hold**: shape before root, and the width is not a prover move after the root. The Lean spec says the same (`Spec/Verifier/Layout.lean:713,759,781`, `Spec/Verifier/Whir.lean:113,210`, `commitStack (logN logInvRate lanes)`). The guest reads `(root, height, width)` (commit message; `PathOpens` pins a level-0 row's length to `2^folds − z`); I did not re-read the guest line by line [I].

### 3c. L13 and L14 under the new format

**L13's layout facts** (`l13-report.md` §1-2) are unchanged: the seed input is `IV ‖ PI ‖ 0^72` (`Sponge::new`, `transcript.rs:36-47`; Lean `Spec/Verifier/Transcript.lean:69-71`), Keccak-256's rate is lanes 0 to 16 (17 words), its capacity lanes 17 to 24, the duplex keeps lanes 16 to 24, `K` is `GF(2^64)` as a bare `u64` (`field.rs:57`: every byte string is a valid leaf word). **What #1289 changes is the front of a level-0 leaf**:

| Before (`982946bf6b`) | After (`e002d60ef9`) |
|---|---|
| `64 − lanes` zero words, then `lanes` words; 512 B, 4 Keccak-f | `lanes` words, prover-chosen from word 0; `8·lanes` B, `⌊8·lanes/136⌋ + 1` Keccak-f (2 to 4) |
| first Keccak-f input = seed input only if `lanes = 64` | **first Keccak-f input = seed input iff `w0..w3 = IV`, `w4..w7 = PI`, `w8..w16 = 0`: possible for every `lanes ≥ 17`, so in every proof with `stack_log ≥ 17`** |
| three-call replay (seed, duplex 1, duplex 2) only if `lanes = 64` | **needs `lanes ≥ 51`** (block 2 = words 17..33 with word 33 = 0 replays duplex 1; block 3 = words 34..50 replays duplex 2), reachable: **two of the five honest shapes measured have it (57, 56 words)** [M] |
| L14 (is `lanes = 64` reachable?) open | **moot**: the condition is no longer `lanes = 64` |

- **The first Keccak-f input of a level-0 leaf can equal the seed input, and only the seed input.** Every post-seed duplex input keeps lanes 16 to 24 of an earlier answer, which are pseudo-random; a leaf's first input has lanes 17 to 24 equal to zero. So equality with a non-seed duplex input needs a capacity coincidence (`≈ 2^-512`), as in L13 [I]. The duplex discipline `AdmissibleVm` (`LV/Protocol/Rpm/Duplex.lean:47-48`: lanes 16 to 24 zero, or equal to an earlier input's) holds of the honest verifier's direct calls; the leaf's hash calls are honest `H` calls (non-final blocks, `keccakNF`), covered by the same transfer.
- **Blocks 2 and 3 of a long leaf can replay duplex calls** (replaying a duplex call as a non-final sponge block is XOR with a known value, L13 §3). **Duplex 3 cannot be replayed**: it absorbs the root, which is a hash of the leaves [I, L13 §3].
- **A final (padded) call never coincides**: its last byte is `0x80` or `0x81`, so lane 16 differs (`keccakNF_blockTo`, `not_keccakNF_of_pad`) [I].
- **Not an attack**: the prover can compute every replayed output itself. **Not a hypothesis failure**: Lean's transfer (`keccak256_transfer2`, `Keccak.lean:493`) already pays `q²/2^508` for the shared permutation and requires only the duplex discipline of honest calls (L13 §5). It does change three sentences in the draft (item 9).
- **Reachability of the replay for a malicious prover** [I]: the prover hashes every leaf when it builds the tree, whether opened or not; the verifier hashes only opened leaves (`transcript.rs:225-232`, `open_merkle`). At opened positions the row must still fold to the next level's claim (`whir.rs:369-375`, `:401-406`); `lanes − 17` words are free, so there is room to satisfy one field equation (as L13 §4). I did not check a free word's fold coefficient.

## 4. #1290 and the DA root

**The theorems** (`formal/Security/`):
- **Soundness: `AggregateKnowledgeSoundness`** (`AggregateSoundness.lean:57-71`; experiment `aggregateKnowledgeSoundnessExperiment` `:35-39`). For every adversary of at most `Q` queries to `π` and `π⁻¹` (`QueryCostAtMost Rpm.permutationCallCost Q`), the aggregate verifier accepts claims and a proof, yet the statement is not explained (no `extractor` execution whose `guestWitnessDecoder` output `ExplainsStatement`, `:25-29`), with probability at most `knowledgeSoundnessBound Q` (`Security/LeanVmSoundness.lean:90`: `(Q + 2^14)/2^128 + (Q + 2^14)²/2^255`), the same bound as leanVM's.
- **Completeness: `AggregateCompleteness`** (`AggregateCompleteness.lean:74-77`; experiment `:60-65`; `Request.Valid` `:25-52`): on a valid request, `aggregate` makes a proof the aggregate verifier accepts, except with `completenessBound Q` (`2^-256` for a request fixed in advance).
- Both are fields of `Security.Theorems` (`Theorems.lean`, `aggregateKnowledgeSoundness`, `aggregateCompleteness`), proved as `LeanVM.Aggregate.aggregateKnowledgeSoundness_of` and `LeanVM.Checked.aggregateCompleteness_holds`, pinned in `Proofs/lean_vm/axiom-pins.txt` [V text]. A text search of `Proofs/lean_vm/LeanVM`, `Security`, `Spec`, `Proofs/common` finds no `sorry` [V]. I did not build those modules (only `PQBridge`'s closure, which includes `Sound.Statements`, item 8).

**Hash model** [V]: the **random permutation model** of `Security/Probability.lean` (`Rpm.Comp`, the lazily sampled `π`, classical, rational probabilities). It is not "the two-oracle model after `keccak256_transfer2`": the transfer is inside the proof of the leanVM theorem (`LeanVMRpm.lean:36-40`, `soundnessRpmAS_le_statement` `LeanVMSoundAS.lean:142`), and the end statement's `(Q + 2^14)²/2^255` absorbs the `q²/2^508` cost for `Q ≤ 2^128`. It is not real Keccak: **except** for the children and the statement digests, which are real.

**What they assume of the children** [V]: (i) soundness: the witness's children are proofs "the deferring verifier accepts over Keccak-f" (`AggregateSoundness.lean:53-55`, `ChildrenProven` `GuestSoundness.lean:107`), so "the claims held through them carry no knowledge of their own: the statement is of one aggregation step"; (ii) the digest, IV and collisions are "of the deployed Keccak-256" (`:55-56`), and `ExplainsStatement` has a **collision disjunct** (`:26-29`): a decoding that does not explain the statement is excused if its candidates contain a Keccak-256 collision (`Collides`), which is not bounded here; (iii) completeness: a valid request's children already verify (`Request.Valid.children`, `:30-31`), "all with Keccak-f itself, not the model's `π`", and a proof made over `π` "is not a valid child of a further request" (`:71-73`). This is LIMITATIONS' assumption 2, now also for completeness.

**The zero-digest check** [V]: `AggregateClaims.nodeClaims` (`Spec/Aggregate/Verifier.lean:101-110`) gives the statement's DA digest as `zeroDigest` for no DA root and `daClaimDigest ⟨root, membershipChallenge root⟩` for `some root`, and `crates/verifier/src/da.rs:27-31` computes it as **Keccak-256(root ‖ z ‖ 0^8)**. The guest's `da_pick` (`LV/Guest/Program/AggregationNode.lean:286-288`: `assert log daPick ≤ log nChildrenG`, `assert (daPick + nChildrenG) * (nDirectDaG + 1) == 0`) lets a node **with no blob** publish a child's digest or **its own slot, which is the zero digest** (`DaDigestHeld`, `Security/GuestSoundness.lean:95-100`: `statement.claims.daDigest = zeroDigest ∨ ∃ child ...`). So a proof is accepted for a claims object whose DA root has digest zero only if Keccak-256(root ‖ z(root) ‖ 0^8) = 0²⁵⁶, **a Keccak-256 preimage of zero** [V by the code; yes, as LIMITATIONS says]. In the quantum model that is a Grover search, `2^128` queries, far above the draft's horizon; but it is a **second exception** to "(digest binding)": "up to a Keccak-256 collision or a preimage of zero".

## 5. #1293: LeanDA at 160 bits, SHAKE256-320

**Uses of SHAKE256 at the pin** (`git grep -i shake crates`):
1. **leanPCS** (its own verifier, `securityBits = 160`, `Spec/Schemes/LeanPcsVerifier.lean:45`): Merkle trees (`crates/lean_pcs/src/hash.rs:31-42`, `shake256_320`), the statement hashes (`crates/lean_pcs/src/statement.rs:30-55`: `h40(tag, x) = SHAKE256-320(tag32 ‖ x)`; statement = `h40("leanPCS-statement", c_1 ‖ … ‖ c_k ‖ k)`), and **its opening proof's transcript seed**: `crates/lean_pcs/src/lib.rs:121-126` (`claim_seed`: IV = SHAKE256-320 bytes 0..31 of the encoded claim, public input = bytes 32..39 then 24 zero bytes), fed to **the leanVM verifier's `Transcript::new(proof, iv, public_input, true)`** (`lib.rs:136`) over `verify_whir`. So **leanPCS's Fiat-Shamir transcript is the same duplex code over Keccak-f, with a SHAKE-derived seed input (lanes 0 to 4 nonzero, 5 to 7 zero, capacity zero).**
2. **LeanDA**: the root is a SHAKE256-320 digest (`da.rs:16-17`, `ROOT_BYTES = 40`; built in `crates/lean_da/src/commit.rs`).
3. **The aggregation guest** verifies leanPCS openings and DA cells in-circuit with hinted SHAKE paths (`crates/aggregation/src/lean_pcs_opening_proofs.rs:157,171`, `cells.rs:31`, `placeholders.rs:1080`).

**Does any SHAKE256 output enter…**
- **the leanVM verifier's Fiat-Shamir transcript? No.** `crates/verifier/src` contains no SHAKE computation (only the comment `da.rs:16`); its transcript has exactly the seed `(IV, PI)` (lanes 0 to 7) and what the prover sends. A SHAKE output reaches it only as data inside the public input's **preimage**, through Keccak-256.
- **the node statement and its digest? Yes, as data, twice**, both hashed by Keccak-256 into the statement digest, which is the public input of the VM proof (`statement.rs:147-157`, the header `STATEMENT_HEADER = 10` cells, `hash_to_scalars(&keccak256::hash(&preimage))`): (a) **the leanPCS statements**, 40-byte SHAKE digests, cells `lean_pcs_cells` (`statement.rs:57-62`), in `claim_list_digest` (`:34`, Keccak-256 of the cells); (b) **the DA root**, through `da::digest` (`statement.rs:153`, `da.rs:27-31`): Keccak-256 of the 40-byte root ‖ `z` ‖ 0⁸.
- **anything the leanVM verifier checks? No**, directly. The native verifier checks the VM proof against the public input; the aggregate verifier (`Spec/Aggregate/Verifier.lean`) additionally recomputes `da::digest(root)`, which runs **a second duplex** `Sponge::new(keccak_hash("leanDA/rs-membership/v1"), keccak_hash(root)).sample()` (`da.rs:21-23`): one seed permutation and one zero-rate duplex permutation over Keccak-f, seeded by Keccak-256 outputs, with zero seed capacity (so the seed-capacity count `s_0 = 1` of the draft is unchanged; its IV differs from any statement's IV unless Keccak-256 collides) [V code; I].

**What this means for the draft**: the execution proof's transcript (Theorems A, C) is unaffected. In a tree, the guest's in-circuit transcripts (children's, leanPCS's) are VM executions, proved by the KECCAK table: their permutation calls are the prover's own queries (counted in `Q`), not verifier-side calls. LIMITATIONS still puts leanXMSS, leanSPHINCS and LeanDA's security out of scope.

## 6. #1298 and #1294: the public input, DEREF, and whether the groups still meet `2^-128`

- **The seed** [V]: unchanged. `Sponge::new(iv, public_input)` (`transcript.rs:36-47`): zero state, `state[..4] = IV` words, `state[4..8] = public input` words, one `keccak_f`. Lean `seedInput` (`Spec/Verifier/Transcript.lean:69-71`): lane `i < 4` is `iv[i]`, `4 ≤ i < 8` is `publicInput[i−4]`, else 0. **Yes: IV in lanes 0 to 3, public input in lanes 4 to 7, everything else zero.**
- **What the transcript absorbs for the public input now** [V]: **nothing beyond the seed.** `lib.rs` lost `public_challenge = transcript.sample()` and its three `ColumnClaim`s on `MEMORY_0..2`. The public input is now the bus's fourth framework block, **two rows** (`bus.rs:69`, `framework_log_rows = [0, 1, log_memory, log_bytecode]`): the verifier builds the block's fingerprint itself from `public_input.halves()` (`bus.rs:173-181`, each half a 128-bit scalar with zero top limb, `hash.rs:114-118`) and evaluates it at the bus point; it sends and receives nothing. No group is added; the public input's challenge group is removed.
- **Hypothesis (shape)** [V code, M groups]: **holds.** Each group's block count is a function of the layout and the WHIR configuration, both fixed by data absorbed before it. The bus's new block has a constant slot count (`framework` takes `weights[..6]`, `bus.rs:183-198`) and `input_index = index_mle(&point[..1])` depends on a challenge, not on a prover move. Merkle openings read from the back cursor and absorb nothing. Measured group lists at five shapes show **no `public r_m` group; a "keccak weights" group of m = 2 in its place**; every other group list is identical to `982946bf6b` (`work/logs/v12/agg1300.log`: 145 bus groups of 1, 2 of 2, 11 of 3, 1 of 5; keccak 359 of 1 and 1 of 2; weights 1 of 2; ring switch 1 of 17; table 20 of 1; WHIR as before).
- **Does every group still meet `anyCert_bound` at `2^-128`?** **Yes** [V]. `anyCert_bound` (`Sound/Statements.lean:517`) is unchanged in statement and **compiles**: I built `LV.Protocol.EndToEnd.Sound.Statements` and `#print axioms` gives `propext`, `Classical.choice`, `Quot.sound` only; so does `grindBits_le_of_reachable` (`Moves.lean:616`: `grindBits ≤ 64`, the `min(·, 64)` is inactive). The front groups (`Front/Spec.lean:203`, `frontErrors`, `L ≤ 2^12` candidates): fingerprint `L·2^(μ_bus+2)` with `μ_bus ≤ 41` (`μBus_le_of_admissible`, the push side now has `1 + 2 + 2^logMem + 2^logSize` framework leaves, `pushLeaves_leanIsa`), and the Keccak phase's batching and segment challenges as one group of lead **`keccakLead L = 63 L/|E|`** (`Front/Spec.lean:140-141`, `errE_eq L 63`), replacing `pubLead L = 64 L/|E|`. Each is `≤ εmsg`. The WHIR groups' tables (`Whir/Params/Deployed.lean`) were not recomputed (as in `l17-report.md`).
- **#1294 (DEREF)** [V]: `layout.rs` `DEREF_COLUMNS` has 13 entries (`pc, fp, o1, o2, o3, ptr, v3_0..2, cnt_ptr, cnt_target, cnt_local, cnt_bc`); `flushes_deref` loses the two store-mode columns (`f_pc`, `f_fp`); `bytecode.rs` drops the DEREF operand check. Fewer scalars are read in the table sumcheck; **the group list is the same** [M: `k` unchanged at all five shapes]. The guest's bytecode changes; the padded size is still `2^23` words, so **the IV preimage is the same length and costs the same 493,448 Keccak-f** [M: `IV preimage bytes=67108873 IV Keccak-f calls=493448` in every run].

## 7. Counts

**Method** [M]: `work/leanVM-main-fs-v12`, the counters of `work/fs-counters.patch` as ported for L17 (`Sponge`, `Transcript`, `whir.rs`; printed when `LEANVM_FS_COUNT` is set, in checked walks only), on a detached worktree at the pin. `cargo +1.99.0 build --release -p leanvm-bench` (26 s with the L17 target directory cloned copy-on-write), `LEANVM_FS_COUNT=1 leanvm-bench --log-inv-rate 1 aggregate --xmss N`, one native verification of the proof the bench produced. One run at a time; peak swap 3.8 to 4.5 GB. Logs: `work/logs/v12/agg{16,64,256,1024,1300}.log` (`work/` is not committed). **Not run:** 2048 (7.9 GB footprint at `982946bf6b`; the laptop has 8 GB) and 4096. `k`, `m_max` and `L` are unchanged at all five shapes run; I carry the 2048 row from `982946bf6b` and mark it so.

| signatures | stack_log | `l` (was) | `k` | `m_max` | `L` | groups m>1 | trees | level-0 leaf words (was 64) | Merkle Keccak-f (was) | `q_V` perm (was) |
|---|---|---|---|---|---|---|---|---|---|---|
| 16 | 21 | 772 (773) | 430 | 21 | 20 | 22 | 4 | 47 | 3860 (4063) | 498,080 (498,284) |
| 64 | 22 | 821 (822) | 469 | 22 | 21 | 23 | 4 | 57 | 4370 (4411) | 498,639 (498,681) |
| 256 | 24 | 894 (895) | 523 | 24 | 23 | 26 | 5 | 49 | 5122 (5314) | 499,464 (499,657) |
| 1024 | 26 | 955 (956) | 564 | 26 | 25 | 26 | 5 | 48 | 5797 (6032) | 500,200 (500,436) |
| 1300 | 26 | 970 (971) | 577 | 26 | 25 | 27 | 5 | 56 | 6077 (6048) | 500,495 (500,467) |
| 2048 | (27) | not re-measured (998) | (592) | (29) | (28) | (27) | (5) | — | — | — |

- **Fiat-Shamir messages `k`: unchanged** at every shape (the public challenge was one of three calls in a group that still exists). Static bound `k = 850` stands (margin; about 727 extrapolated at `stack_log` 32 [I]).
- **`l` is 1 less** at every shape (the public challenge's permutation is gone).
- **`m_max` and `L`: unchanged**, measured and static (`params_v05.py`'s model reproduces every measured longest group: asserted). Static over all admitted shapes: `m_max = 33` (level-0 query message, rate 1, `stack_log` 30 to 32), `L = 32`, ring-switch group 17, root OOD group `stack_log` at most 32.
- **Merkle trees: 7** at most (8 with the IV) [V static, `whir.rs:62-80` with `MAX_STACKED_LOG = 32`]; 4 to 5 at the measured shapes. `k_c = 7`.
- **Lean's `q_V`**: **13786** (was 13787), an upper bound over every shape; the measured `q_V` in Lean units (1 IV + 1 seed + duplex + Merkle Keccak-256) is 3967, 4303, 5315, 6051, 6123 (`params_v05.py`). The Merkle counts vary by a few units between runs with the random query positions (distinct opened leaves 222 vs 223); the lower Keccak-f counts are the shorter level-0 leaves (47 words is 3 calls, not 4).
- **Longest zero-rate run `L`**: the values in the table; none has an empty-buffer group start (`groups whose first permutation has an empty buffer = 0` in every log).
- **`l_max`** (`log_lmax` in the dict, the list bound's log for the largest stack and rate): 36 [I], unchanged: `stack_log ≤ 32` plus `log_inv_rate ≤ 4`.
- **What changed ⇒ `params_v05.py`** (same layout as `params_v04.py`, asserted against the five runs): `LEAN_QV_BOUND` 13787 to 13786, the front table's public row to `keccakLead L = 63 L/|E|`, `PROTOCOL_VERSION` 24, the level-0 leaf as a function of `lanes`, new `RUNS`; dicts `LEANVM_PIN_V12` (`q_v = 13786`, else as `LEANVM_PIN_V11`) and `Q2II_PIN_V12` (identical to `Q2II_PIN_V11`). **`repin_v12_check.py`** (new; `repin_v11_check.py` with the third parameter set) runs the unedited `theoremA_bounds_v0.10.py`, `theoremC_II_bounds.py`, `theoremC_I_bounds.py` on the three sets: 59.84 / 60.84 / 60.84 at `C = 80`, 60.71 / 61.71 / 61.71 at `C = 24`, every tree row 60.84 and 61.71; **the change from `982946bf6b` to `e002d60ef9` is below `5e-5` bits in every row** (asserted).

## 8. `PQBridge` at the new main: branch `pq-bridge-v12`

- **Branch** `pq-bridge-v12`, head **`6b3c7b25f7`** on `e002d60ef9`, pushed to the fork `aryaethn/leanVM` (never `leanEthereum`). `git rebase --onto origin/main 982946bf6b` replayed the nine `pq-bridge-v11` commits with no text conflict (the branch only adds `PQBridge.lean` and `PQBridge/Run.lean`); the new commit `6b3c7b25f7` is the port.
- **The port was not a replay.** #1289 changed the `VerifierProgram.commit` constructor from `commit height width row k` to `commit height width k` (`row` was a leaf's row words; the width is now the lane count), and `OpeningIface.shape_commitStack` gained a hypothesis. **What I changed, all of it**: (1) dropped the `row` binder or argument at every use: `PQBridge.lean` 28 lines, `PQBridge/Run.lean` 43 lines (71 changed lines each way, `git diff --stat`), in patterns (`| commit h w k …`, `@commit … k …`), existentials (`∃ k, … = some (.commit ht w k)`), the run's `roots` tuples `(root, height, width)`, `openWithHash root height width ps`, `Step.commit`; (2) `commitStack_bind_commit` (`PQBridge.lean:46-56`): the conclusion `w = 2 ^ level.fold ∧ r = lanes` became `w = lanes`, and its one-line proof term lost a component; (3) `D_at_first_commit` (`PQBridge.lean:276`) passes `(stackLanes_le prog s)` to `shape_commitStack`, as `Sound/Theorem.lean:380` does. **No proof was rewritten, no `sorry`, no new lemma.** I stopped at no point.
- **Build**: `lake build LeanVM.Protocol.PQBridge LeanVM.Protocol.PQBridge.Run` in `formal/Proofs/lean_vm`: **exit 0, "Build completed successfully (9477 jobs)"**, 0 errors. Dependencies: same toolchain (`leanprover/lean4:v4.36.0`) and packages as `pq-bridge-v11`, whose `.lake` directories were cloned copy-on-write; `lakefile.toml`s changed (comments, the `Spec.Aggregate.+` glob) only.
- **Axioms** (`Lean.collectAxioms` over every non-internal constant defined in the two modules, run with `lake env lean`): **438 constants (278 theorems, 122 definitions, 38 other), 0 with an axiom outside `propext`, `Classical.choice`, `Quot.sound`, none with `sorryAx`.** The twelve theorems `l17-report.md` §4-5 listed (`stream_unique`, `group_start_along`, `group_stream_prefix`, `stream_prefix_of_sizes`, `kstate_prover_move`, `kstate_group`, `D_at_first_commit'`, `node_at_C0`, `no_challenge_C0`, `accept_not_doomed_of_not_good`, `fits_leanVmVerifierProgram`, `same_sizes_same_skeleton`) print exactly those three axioms. (These counts are by module membership; `l17-report.md`'s 281 theorem constants were counted by namespace, so the two numbers are not comparable.) A text search finds no `sorry`, `admit` or `axiom` in either file.
- **Also built and checked**: `LV.Protocol.EndToEnd.Sound.Statements`, for `anyCert_bound` and `grindBits_le_of_reachable` (item 6). **Not built**: the `Security/`, `Aggregate/`, `LeanVMRpm` modules (so `keccak256_transfer2`, the aggregate theorems and `soundnessErrorAS` are read, not re-checked here).

## 9. Draft hypotheses, item by item

| Hypothesis | #1289 (leaf) | #1290 (aggregate) | #1293 (SHAKE) | #1298 / #1294 (public input, DEREF) |
|---|---|---|---|---|
| O1 plain messages | holds (scalars, a root is a 32 B digest absorbed as two scalars) | — | holds | holds |
| O2 one transcript oracle | holds; the seed-coincidence is **wider** (3c) but inside the duplex discipline | — | **holds for the leanVM verifier's transcript**; leanPCS runs a second transcript family on the same permutation, inside the guest (5) | holds (fewer calls) |
| O3 statement binding | holds (IV = `keccak(tag ‖ bytecode)`) | **weakened in statement, not in fact**: "up to a Keccak-256 collision **or a preimage of zero**" (4) | holds; SHAKE outputs reach the digest only through Keccak-256 | holds |
| O4 shared Merkle oracle, shapes before roots | **holds**; the draft's proof text (§6.5 "Level-0 leaves") is stale: the zero prefix is gone, `Σ_0` is the set of `8·lanes`-byte strings | — | — | — |
| O5 relaxed RBR knowledge soundness | holds (`KState`, `kstate_*` build at the pin) | the Lean aggregate statement is one step in the RPM, classical | — | holds |
| (shape) | holds: no root's height or width depends on a move after it | — | — | **holds** (6) |
| (prefix) | unaffected: nothing absorbed changes; `group_stream_prefix` builds at the pin | — | — | unaffected (fewer scalars; sizes are still announced first) |
| H_rel (the AROM gap) | unaffected | unaffected: the Lean aggregate theorems are RPM statements, not AROM | — | — |
| (digest binding) | — | as O3: a **second exception** (zero preimage); still hypothesis-level, not proved | as O3 | — |

**Might any fail?** None fails. Three need wording: the level-0 leaf set `Σ_0` in O4's proof, the seed-coincidence statements (L13/L14), and (digest binding)'s exception list. Also new to note: a **`lanes = 8` level-0 leaf has a node's length** (`stack_log = 16` only) and a **`lanes = 48` leaf a deeper leaf's length**; harmless for binding at fixed `(height, width)`, but `MTExtract`'s "format" must mean depth and width, not bytes alone.

## 10. Draft text to update (not edited here)

- Line 57 and line 885: "`lanes = 64`" becomes "`lanes ≥ 17` (seed), `lanes ≥ 51` (seed, duplex 1, duplex 2); `lanes ∈ [33, 64]` for `stack_log ≥ 17`"; line 1574 (L14): answered, moot.
- Line 162 (leaf sizes): level 0 is `8·lanes` B (2 to 4 calls), not 512 B (4).
- Lines 759-761 (O4, "Level-0 leaves"): `Σ_0` = strings of `8·lanes` bytes.
- Line 1261: `formal/Spec/Aggregate.lean` is now `formal/Spec/Aggregate/Verifier.lean` (`AggregateProof.verifyWith`).
- §6.8's table, the "public `r_m` group of 3" and `pubLead = 64L/|E|`: now `keccakLead = 63L/|E|`, group of 2; `LEAN_QV_BOUND = 13786`; `PROTOCOL_VERSION` 24; the `anyCert_bound` line (`Statements.lean:517`).
- Every place citing "README: 128-bit ROM (64-bit QROM)": now "128-bit soundness in the RPM, ≈ 64-bit QRPM", WIP. The draft's 63.65 (ceiling) and 59.84 / 60.84 (proved) are below "≈ 64".
- §8's aggregation-soundness hypothesis can cite `AggregateKnowledgeSoundness` (`AggregateSoundness.lean:57`) for one step in the RPM, and must keep the recursion and digest assumptions.

## 11. Not done, and what to check

- **2048 and 4096 signatures not measured** (memory). The static model covers every shape; the 2048 row is carried from `982946bf6b`.
- **Reachability of `lanes = 8` and of `lanes ≥ 51` by a malicious prover** is [I] (measured honest lanes: 47, 57, 49, 48, 56). I did not enumerate announced sizes; a Rust test over `stacked_placements` would decide it.
- **The guest's own Merkle code** (roots as `(root, height, width)`, `PathOpens`) was read at the statement level only, as in `l17-report.md` §7.
- **`Security/`, `Aggregate/`, `LeanVMRpm` not built here**; their statements were read and their pins are in `axiom-pins.txt`.
- **WHIR numerators** are Lean's `≤ 2^-128`, not recomputed (as in L17).
