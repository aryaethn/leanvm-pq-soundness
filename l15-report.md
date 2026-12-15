# L15: re-pinning the analysis to leanVM main (`bc52cb9742`)

The analysis (draft v0.9; `report.md`, `pq-bridge-report*.md`, `l10-report.md`, `l13-report.md`) was pinned to `ca09ce81`. This report re-reads leanVM at `bc52cb9742` (2026-12-15, 80 commits later), after PR #1160 (`c2ca69cbae`, "192-bit field, plain WHIR, 128-bit security").

- **[V]** read in code at `bc52cb9742`, with file:line (paths relative to the leanVM root).
- **[M]** measured, with the method stated.
- **[I]** inferred.

**Headline.** The protocol changed in the places that matter for the arithmetic and not in the places that matter for the structure.
- The field is now 192 bits, the security target 128 bits, and every grind is gone except one 17-bit grind before each WHIR query message.
- The sponge, the seed, the duplex discipline, the group structure and the shape hypothesis are unchanged.
- The Lean proof still goes through `keccak256_transfer2` at cost `q²/2^508`.
- With every parameter re-pinned (script Section 1f) the bound is at most 1 up to `t = 2^59.84` at `C = 80` and `2^60.71` at `C = 24`, the same as Section 1e (per-group target only).

**What was done.**
- A new worktree `work/leanVM-main` at `bc52cb9742`, read only. `work/leanVM` and `work/leanVM-pq-bridge` were not changed (the new worktrees add entries to the shared `.git`, and one `git fetch origin` ran in `work/leanVM`).
- Measurements: a scratch worktree `work/leanVM-main-fs` with instrumentation (§4).
- `PQBridge` rebased and fixed: branch `pq-bridge-main` in `work/leanVM-pq-bridge-main`, pushed to `aryaethn/leanVM` (§5).
- `params_v03.py`, and Section 1f of `theoremA_bounds_v0.9.py`.

## 1. Transcript

**Seed** [V]. `crates/verifier/src/transcript.rs:35-48`: zero state, `state[..4] = IV words`, `state[4..8] = public-input words`, one `keccak_f`; the output is the sponge state. `Digest::words` is little-endian per 8 bytes (`hash.rs:104-106`). Lanes 8 to 24 are zero in the permutation's *input*. Lean: `formal/Statement/Verifier/Transcript.lean:69-71` (`seedInput`). The prover's seed is as before. **Unchanged from `ca09ce81`** (`l13-report.md` §1).

**Duplex input** [V]. `transcript.rs:50-57`: lanes `0..16` are zeroed, then waiting scalar `i < 4` is written over lanes `4i..4i+4` as `[c0, c1, c2, tag]`; lanes 16 to 24 are kept. The only change is the third limb: the slot was `[c0, c1, 0, tag]`. Lean: `Transcript.lean:56-61` (`pendingLanes`, `duplexInput`). A fifth scalar, or a challenge, permutes what waits (`transcript.rs:59-66`).

**Roots** [V]. A root is read as 32 bytes and absorbed as two scalars `(w0, w1, 0)` and `(w2, w3, 0)` (`hash.rs:108-112`, `transcript.rs:171-179`); the proof stores it as a 32-byte digest, not as two scalars. A scalar in the proof is 24 bytes (`transcript.rs:5`, `164-168`).

**Challenge** [V]. `transcript.rs:79-84`: a challenge is `E::new(s0 ^ s3, s1 ^ s3, s2)` of the permutation's output state `s`, that is lanes 0 to 3 (192 bits: `Σ_{i<4} lane_i y^i`). Lean: `Transcript.lean:63-67` (`challengeOf`). Before: lanes 0 and 1.

**Proof of work** [V]. `transcript.rs:86-93` and `191-204`: the nonce is absorbed with tag 4, one permutation follows, its **lane 3** is the proof of work (was lane 2) and must have the low `bits` bits zero. The same permutation's output gives the next challenge (lanes 0 to 3), "uniform given that lane" (`transcript.rs:87`). Lean: `Transcript.lean:94-99`.

**Bits** [V]. The only grind in the verifier is `QUERY_GRINDING_BITS = 17`, before each WHIR query message (`whir.rs:25,263,294`; `Statement/LeanVmVerifier.lean:56`). `grind_check` is called nowhere else (`git grep grind_check` finds only these two sites). Before: 3, 7, 13, 15, 17, 21 (and per-round grinds in the sumchecks).

**Tags and capacity** [V]. Tag 1 for a sent scalar, 4 for a nonce (`transcript.rs:16-17`); rate lanes 0 to 15, capacity lanes 16 to 24 (`transcript.rs:21-23`).

**Does every group start have a nonzero rate (old L7)?** Yes.
- [M] In all 7 instrumented runs (stack_log 21 to 27) no group's first permutation has an empty buffer (counter "groups whose first permutation has an empty buffer = 0"). The counter is `n_pending == 0` at the first permutation of a maximal run of sample permutations.
- [I] By construction: a Lean group starts after a prover move (a read, a grind or a commitment), each absorbing at least one scalar whose tag lane is 1 or 4.
- [V] Lean tracks it as `s.sponge.pending ≠ []` at group starts (`Compile/Rom/Final.lean:1070`), and `Boundary` (`Compile/Prog.lean:237-243`).
- [V] Our `group_start_block` (L7) still compiles against main's `duplexInput` (§5).

**Does the duplex discipline (`AdmissibleVm`) still hold?** Yes.
- [V] `Rpm/Duplex.lean:47-48` is unchanged, and `duplexVm_verifier` (`Duplex.lean:350`) and `duplexVm_romHonestComp` (`Duplex.lean:434`) are still stated.
- [V] The seed input has zero capacity (`Transcript.lean:69-71`) and `duplexInput` keeps lanes 16 and up of the sponge (`Transcript.lean:61`).
- [V] `Rpm/Duplex.lean`, `LeanVMRpm.lean` and `Sound/Statements.lean` (with `anyCert_bound`) compile on main with no `sorry` (`lake build` in `work/leanVM-pq-bridge-main/formal/lean_vm`).

## 2. Groups

A Lean group is a maximal run of challenge draws and openings between prover moves, from a `Boundary` history (`Compile/Prog.lean:237-243`, certificate field `group`, `Prog.lean:291-293`). Its escape probability is `esc` (`Prog.lean:255-263`).

**The bound** [V]. `Sound/Statements.lean:530-533`:

```
theorem anyCert_bound (h : List Ev) :
    (2 : ℝ≥0∞)⁻¹ ^ min (grindBits h) 64 * (anyCert O).ε h ≤ εmsg
```

with `εmsg = 2^-securityBits` (`Compile/SpecRules/Grind.lean:37`) and `securityBits = 128` (`Statement/LeanVmVerifier.lean:145`). The per-statement version is `stmtCert_bound` (`Sound/Theorem.lean:98-101`), from `leanVmCert_bound` (`Sound/Assemble.lean:826-837`). So **each group is at most `2^-128` after its grind**.

**The cap** [V]. `min (grindBits h) 64` is never active: `grindBits_le_of_reachable` (used at `Assemble.lean:829`) gives `grindBits ≤ grindCap = queryGrindingBits = 17` (`Sound/Moves.lean:284`). **No group relies on the 64-bit cap.** The groups that rely on a grind at all are the five WHIR query messages (17 bits each).

**Groups, from the 4096-signature aggregate** (stack_log 27, rate exponent 1, `k = 608`) [M] for counts and calls, [V] for the Lean error names. `L` is the level-0 candidate list, at most `2^12` (`Front/Spec.lean:26`); `N` is the numerator over `|E| = 2^192`, per candidate; every `N·L ≤ 2^64`.

| Group | count | calls `m` | grind | escape bound `ε` (before grind) | source |
|---|---|---|---|---|---|
| Root's OOD point | 1 | `stack_log` (27) | 0 | `C(L,2)·μ/|E|` | `Front/OodBind.lean:225`, `Front/Spec.lean:99-107` |
| Bus fingerprint (16 weights, β) | 1 | 17 | 0 | `L·2^μ_bus/|E|`, `μ_bus ≤ 41` | `Front/TablePhase.lean:353`, `Front/Spec.lean:41,213` |
| Bus GKR round challenges, bytecode sumcheck rounds, first combiner | 161 | 1 | 0 | `L·d/|E|`, small `d` | `Front/BusSpec.lean:248`; `bus.rs:33,37,163` |
| Bus GKR `y` plus next combiner | 12 | 3 | 0 | `interpLead L 2 (λError) = 4L/|E|` | `Front/BusGkr.lean:143,268` |
| Bus last `y` | 1 | 2 | 0 | as above | `bus.rs:48` |
| Table `ξ` and table sumcheck rounds | 21 | 1 | 0 | `xiError`, `roundError` | `Front/TablePhase.lean:55`, `BusSpec.lean:248` |
| Public `r_m` + Keccak word weights (7) + segment | 1 | **9** | 0 | `pubLead L = 9L/|E|` | `Front/Spec.lean:44`; `lib.rs:260,330`; `keccak.rs:492` |
| Keccak reduction (layer points, rounds, β) | 372 + 1 | 1 (one with 2) | 0 | `L·errE d`, `d ∈ {2, 3, 92}` | `Keccak/LayerSum.lean:321`, `Front/Spec.lean:218-224` |
| Ring switch + `λ₀` | 1 | 17 | 0 | `(maxStackedClaims + 1) L₀/|E|`, `2^64/|E|` at most | `Whir/Params/Deployed.lean:48-51`; `ring_switch.rs:73` |
| WHIR fold challenges | 22 (6 + 4·4) | 1 | 0 | `(2 jl + 2^(ℓ-1) excHi)/|E| ≤ 2^-128` | `Whir/Params/Deployed.lean:39-41` |
| WHIR OOD points, levels ≥ 1 | 4 | 21, 17, 13, 9 | 0 | `C(L',2) κ/|E| ≤ 2^-128` | `Deployed.lean:44-46` |
| WHIR query message with next `λ` | 5 | 30, 8, 5, 4, 2 | **17** | `((A-1)/n)^t + (t+1)L'/|E| ≤ 2^-111` | `Deployed.lean:42-46`; `whir.rs:263,294` |
| WHIR tail sumcheck rounds | 5 | 1 | 0 | `2/|E|` | `whir.rs:275` |

The counts sum to 608 (the measured `k`). The `m` values are measured; mapping a measured group to a Lean error name is [I] where the table gives a name without a measured line, but the numerators are those of the Lean definitions.

**Longest group** [V static, M measured].
- Over every admitted shape (rate 1 to 4, stack_log 16 to 30), computed from the query table `whir.rs:36-41` and `sample_queries` (`whir.rs:93-108`, 192/depth samples per challenge): **`m_max = 34`**, at rate 1 and stack_log 30, in level 0's query message (226 queries, depth 25, 7 positions per challenge, 33 samples, one more for `λ`). It was 45 at `ca09ce81`.
- Measured maximum: 30 (stack_log 27); the static model reproduces every measured run's WHIR groups (§4).
- Level 0's root OOD point takes `stack_log ≤ 30` calls.

**Escape bounds are exact?** The front-phase numerators are exact Lean definitions. The WHIR numerators (`jl`, `excHi`, `A`, `t`) come from the Lean certificate table (`scripts/whir-params/gen.py`, checked by kernel evaluation, `shapeOK_all`) and are **not** recomputed in `params_v03.py`; there `ε*` is taken as the upper bound `2^-128`.

## 3. Hypothesis (shape)

**Claim.** Each group's number of absorbed blocks is a function of the group's index and of data absorbed before it. [V] / [I]

Evidence, L10 style:
- Every verifier read has a count that is a constant or a function of `layout` or `config`. A grep of every `next_scalars`, `next_digest`, `merkle`, `samples`, `sample_queries` and `sumcheck` call site (`bus.rs:37-48,132-163,283,296`; `keccak.rs:344-383,492-511`; `lib.rs:167,234-260,273,292`; `ring_switch.rs:73`; `whir.rs:241-298`) finds no count taken from the proof or from a challenge.
- `layout = build_layout(bytecode, log_memory, table_rows)` is computed right after the eight announced scalars are absorbed and before the first root (`lib.rs:273-285`); `config = derive_config(stack_log, log_inv_rate)` follows from it (`whir.rs:56-75`).
- Tree shapes: depth `= mu + level rate` (`whir.rs:247`), leaf words `1 << fold` (64, level 0) and `3 << fold` (48, deeper levels) (`whir.rs:250`), `row_words = lanes` or the leaf (`whir.rs:251`), queries from the static table (`whir.rs:36-41`). All are functions of `(stack_log, log_inv_rate, layout)`, fixed before the tree's root is absorbed (the root is absorbed at `lib.rs:292` or `whir.rs:290`, after `layout` and `config`).
- The proof has no length fields: `Transcript::merkle` takes `height`, `row_words` and `leaf_words` from the caller (`transcript.rs:209-216`), `finish` requires both cursors to meet (`transcript.rs:292-295`).
- Measured [M]: two proofs of the same shape have the same group structure (stack_log 26: 1300 and 2048 signatures, both `m_max = 26`, 5 trees, same query counts and tree depths).

So the number of blocks a group absorbs (its pending scalars, mod 4, plus whole blocks) is a function of the index and the earlier-absorbed shape, as `GroupShapeDetermined` needs (`lean-q2-classical-report.md`, Finding 1). The PQBridge-level statement is about the Lean program's `commit height width row` and `read` shape arguments (`Transcript.lean:121-123`): those depend only on what the continuation read before it. Not machine-checked.

## 4. Counts for the largest proof shape

**Method.** `work/leanVM-main-fs` is a scratch worktree of `bc52cb9742` with counters in `Sponge` and `Transcript` (`crates/verifier/src/transcript.rs`, `lib.rs`, `whir.rs`; a port of `work/fs-counters.patch`, which no longer applied). They count permutations by cause, groups (maximal runs of sample permutations), grind bits, permutations with an empty buffer, longest run of zero-rate permutations, and Merkle hashes by size. They print only in checked walks when `LEANVM_FS_COUNT` is set. Build: `cargo +1.99.0 build --release -p leanvm-bench` (Rust 1.99.0; the default 1.88 cannot build the workspace). Run: `LEANVM_FS_COUNT=1 leanvm-bench --prover experimental --log-inv-rate 1 aggregate --xmss N`, one native verification of the proof the bench produced. Logs: `work/logs/` is not used; the numbers are in `params_v03.py` (`RUNS`).

| signatures | stack_log | `l` (seed + duplex) | `k` | `m_max` | `L` | groups `m>1` | trees | Merkle Keccak-256 | `q_V` (Lean units) | `q_V` (perm) | proof |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 16 | 21 | 781 | 422 | 21 | 20 | 22 | 4 | 3204 | 3986 | 498,322 | 250 KiB |
| 64 | 22 | 829 | 460 | 22 | 21 | 23 | 4 | 3542 | 4372 | 498,713 | 257 KiB |
| 256 | 24 | 887 | 501 | 24 | 23 | 25 | 5 | 4414 | 5302 | 499,677 | 276 KiB |
| 1024 | 25 | 953 | 553 | 26 | 25 | 26 | 5 | 4769 | 5723 | 500,098 | 342 KiB |
| 1300 | 26 | 976 | 568 | 26 | 25 | 26 | 5 | 5137 | 6114 | 500,491 | 327 KiB |
| 2048 | 26 | 991 | 581 | 26 | 25 | 27 | 5 | 5157 | 6149 | 500,526 | 355 KiB |
| **4096** | **27** | **1033** | **608** | **30** | **29** | 27 | 5 | 5473 | 6507 | 500,887 | 368 KiB (143 s to prove) |

The grinds in every run are `{17: 4}` or `{17: 5}`, one per tree. Larger shapes are not provable on this machine (stack_log 30 needs well over 2^30 words).

**The largest shape (stack_log 30), static and extrapolated.**

| Quantity | Value | Basis |
|---|---|---|
| `k` (groups) | about 700, bound 800 | [I] +31 per stack_log step from the table; measured 608 at 27 |
| `q_V`, Keccak-256 + Keccak-f units | at most **12,767** | [V] `Verifier/Cost.lean:986`, `Errors.lean:37` (the IV is one query); measured 6507 at 27 |
| Merkle Keccak-256 calls | leaf hashes 369, node hashes at most 8,894 | [V static] query table, no path sharing |
| Merkle Keccak-f calls | 1,333 (leaves) + at most 8,894 (nodes) | [V static] |
| Transcript permutation calls `l` | about 1,200 | [I] +42 per step; measured 1,033 at 27 |
| `q_V` in permutation units | about 505,000 | [I] 493,448 (IV) + 1 + `l` + Merkle; Lean's `verifierPermCalls = 12767·2^30` (`Errors.lean:41-45`) |
| Longest zero-rate run `L` | **33** | [V static] `m_max − 1`, every group's first call has a nonempty rate |
| `k_c` (Merkle roots in a tuple) | **6** trees, **7** counting the IV | [V static] `1 + ⌈(stack_log − 11)/4⌉`; measured 4 to 5 |
| Tree depths (rate 1) | 25, 24, 23, 22, 21, 20 | [V] `whir.rs:247` |
| Tree depths (rate 4) | 28, 27, 26, 25, 24, 23 | [V] |
| Leaf sizes | 512 B (64 words, level 0, 4 Keccak-f), 384 B (48 words, levels ≥ 1, 3 Keccak-f) | [V] `whir.rs:250`; `hash.rs` padding |
| Node | 64 B, 1 Keccak-f | [V] `merkle.rs:6-11` |
| IV hash | 67,108,873 B, 493,448 Keccak-f | [M] unchanged (the guest has 2^23 bytecode words) |

Old (`ca09ce81`) leaves were 512 B and 256 B (4 and 2 calls); the old `m_max` was 45.

## 5. Knowledge state, and the rebase of `PQBridge`

**Does main have a `KState` or a knowledge-soundness statement?**
- No `KState`: our `KState` (`PQBridge.lean:1257`) is the only one (grep of `formal/`).
- Knowledge soundness is stated as `leanVm_knowledge` (`Sound/Statements.lean:667`; the doc comment at `Statements.lean:38-42` gives `N · 2^-128 + N(N+1)/2^255` with `N = QA + 12767`) and, in the random-permutation model, `knowledgeSoundnessAS_holds` (`KnowledgeSoundness.lean:159`) with `soundnessErrorAS`. Both use an agreement-set extractor `extractStack`, not a round-by-round state function.
- `LIMITATIONS.md:12`: "Classical adversaries only, no quantum security."

**Rebase.** Branch `pq-bridge-main` (`work/leanVM-pq-bridge-main`, pushed to `aryaethn/leanVM`): `git rebase --onto origin/main ca09ce81` over the five `pq-bridge` commits: no textual conflicts, since the commits only add `PQBridge.lean` and `PQBridge/Run.lean`. On top, one commit `a88007ae49` fixes the mechanical breakage:
- `publicInputDigest` is now global (`Statement/LeanIsa.lean:479`), not in `EndToEnd.Complete`; `commits_append_hist` became `commits_append` (`Compile/Prog.lean:200`).
- `E` has three limbs (`Statement/Field.lean:105-117`): `decodeLanes` and `ofLimbs_limb` take `[c0, c1, c2, tag]`.
- A commitment's root is read as a 32-byte digest (`takeDigest`) and absorbed as its two halves (`Transcript.lean:367-374`): the clause `run_commit_sponge`, `runWithHash_commit_of`, the `Step.commit` constructor and the three theorems that use it (`Run.lean`) now parse a digest. `StepAux.halves` is `digestHalves root`.

Result: **`PQBridge.lean` and `PQBridge/Run.lean` build against main** (`lake build LeanVM.Protocol.PQBridge.Run`, about 8 minutes for the dependencies, 6 s for the two files). 339 theorems, none uses `sorry`, axioms only `propext`, `Classical.choice`, `Quot.sound` (checked with `collectAxioms`). Nothing remains broken. The rebased `PQBridge` makes no use of the numbers 125 or 128: `kstate_group` takes whatever `εmsg` is.

What was not redone: the paper-level re-statement of the bridge obligations O1 to O5 against main's groups (they are about groups of the same structure; the new group list is §2). No semantic claim in `pq-bridge-report*.md` is known to fail; those that quote 2^-125, 128-bit scalars or two-scalar roots are out of date.

## 6. The Lean RPM transfer

**Is `keccak256_transfer2` still the route?** Yes [V]. `LeanVMRpm.lean:30-40` describes it: "`Common.keccak256_transfer2` moves the event to the two-oracle random-oracle model, at a cost of `q² / 2^508`"; `formal/common/Common/Keccak.lean:513` (statement), `Common/Indiff2/Bound.lean:35-44,72-75` (the simulator and `Admissible`).

**Cost term now** [V]: `soundnessErrorAS Q + (Q + 12767 · 2^30)² / 2^508` (`LeanVMRpm.lean:40`), against `13708 · 2^30` before. `rpmError q = q²/2^508` (`Errors.lean:49`). With `Q = 2^60` the transfer term is about `2^-368`.

**Quantum.** Unchanged: the transfer is classical. The classical `soundnessErrorAS` is the sum of `N·2^-128 + N(N+1)/2^255` with `N = Q + 12767` (`Statements.lean:42`).

## 7. Security claims

- `README.md:42-48`:
  ```
  ## security
  leanVM is designed for security:
   * 128-bit ROM (64-bit QROM) soundness
   * no proximity gap conjecture
   * end-to-end formal verification
   * a traditional hash function (Keccak-256)
  ```
  At `ca09ce81` the same line read `README.md:46`: "125-bit ROM (62-bit QROM) soundness". PR #1160 changed it to 128 and 64 (`git show ca09ce81:README.md`, `c2ca69cbae:README.md`). The "QROM" number is half the ROM number in both versions.
- **Spec statement of QROM security: none.** `doc/leanvm/**/*.tex` contains no statement about the quantum random-oracle model (`quantum` appears only in the introduction, `01-introduction.tex:4`, about elliptic curves). The only other statement is `formal/LIMITATIONS.md:12`: "Classical adversaries only, no quantum security."
- Compare with our bound: "64-bit QROM" is the square-root of the classical 128 bits (Grover). Our conditional bound is at most 1 up to `t = 2^59.84` queries (`C = 80`) or `2^60.71` (`C = 24`, provisional), against a Grover ceiling of `2^63.65` for a `2^-128` event. So the README's 64 is about 3 to 4 bits above what the draft would prove, if Q1/Q2 or Q2-comp hold (at `ca09ce81`: the README's 62 against our 58.34 and 59.21). Not a contradiction: "64-bit QROM" may be a design target for a statement nobody has proved, and our bound is conditional.

## 8. Parameter table: `params_v02.py` (`ca09ce81`) against main

| Parameter | `ca09ce81` | main (`bc52cb9742`) | Where |
|---|---|---|---|
| `Q = \|E\|` | `2^128`, `GF(2^64)[y]/(y²+xy+1)` | `2^192` (cubic extension, three limbs) | `field.rs`, `transcript.rs:98` |
| `SECURITY_BITS` | 125 (`transcript.rs:92`) | **128** (`transcript.rs:99`) | |
| `grinding_bits(N)` rule | `max(0, ⌈log2 N⌉ − 3)` for every message | none: `N < 2^64` messages never grind; only the 17-bit query grind | `transcript.rs:96-98`, `whir.rs:25` |
| `eps*` | `2^-125` exactly (bus fingerprint, `μ ≥ 3`) | `≤ 2^-128` (Lean `anyCert_bound`); exact value not recomputed | `Statements.lean:530` |
| Front: bus fingerprint `N`, grind | `2^μ`, `μ − 3` bits | `L·2^μ_bus`, 0 bits (`μ_bus ≤ 41`) | `TablePhase.lean:353` |
| Front: bus GKR combiner / round / y-merged / bytecode round | 2, 5, 4 or 3, 2; 0 bits | same `N`, 0 bits | `bus.rs:33,37,48,163` |
| Front: table `ξ`, table sumcheck round | 4, 4; 0 bits | 4, 4; 0 bits | `lib.rs:304`, `bus.rs:283` |
| Front: public `r_m` merged group | `N = 7`: `r_m` (1) + `r_seg, r_lane` (6) | **`N = 9`**: `r_m` (1) + 7 word weights + 1 segment (m = 9) | `lib.rs:260,330`, `Front/Spec.lean:44` |
| Front: Keccak layer `s` | `N = 46`, grind 3 | `N = 46`, grind 0 | `keccak.rs:373` |
| Front: Keccak pack/segment, bit-position round, β, opening round | 3, 3, 2, 2; 0 | same, 0 | `keccak.rs:380-510` |
| PCS: `λ₀` + ring map | `513·127`, grind 13 | `(512 + 1) L₀`, 0 bits | `lib.rs:129`, `Deployed.lean:48-51` |
| PCS: root OOD | `C(127,2)·25`, grind 15 | `C(L,2)·μ`, 0 bits | `lib.rs:163-165` ("takes no grind") |
| PCS: fold rounds | `ℓ_B + 2ℓ + frac`, grind 7 | `≤ 2^-128`, 0 bits | `Deployed.lean:39-41` |
| PCS: query message + `λ` | `2^19.51 + 219·166`, grind 17 | `≤ 2^-111`, **grind 17** | `whir.rs:25,263,294` |
| PCS: level OOD | `C(L',2)κ`, grind 15 | `≤ 2^-128`, 0 bits | `Deployed.lean:44-46` |
| PCS: tail round | 2, 0 | 2, 0 | `whir.rs:275` |
| `μ_bus` (measured) | 20, 24, 23, 23 | static `≤ 41` (not printed per run) | `Front/Spec.lean:41` |
| Leaf words | 64 (level 0), 32 (deeper) | 64, **48** | `whir.rs:250` |
| Keccak-f per leaf | 4, 2 | 4, **3** | |
| Scalar in proof | 16 B | **24 B** | `transcript.rs:5` |
| Root in proof / transcript | two 16-byte scalars | one 32-byte digest, absorbed as two scalars | `transcript.rs:171-179` |
| Challenge lanes / PoW lane | 0 and 1 / lane 2 | 0 to 3 / **lane 3** | `transcript.rs:79-93` |
| Samples per query challenge | `⌊128/depth⌋` | `⌊192/depth⌋` | `whir.rs:93-108` |
| `WHIR_QUERIES` | rows `230,60,42 …` | rows `223,56,30 …` | `whir.rs:36-41` |
| `ladder` (`ℓ_0 = 6`, `ℓ_i = 4`, levels while more than 5 variables remain, rate `+3` per level) | | unchanged | `whir.rs:15-21,61-74` |
| Static `m_max`, `L` | 45, 44 | **34, 33** | §2 |
| Merkle trees `k_c` | 6 (max) | 6 (7 with the IV) | `whir.rs` |
| `LEAN_QV_BOUND` | 13708 (`Cost.lean:1011`) | **12767** (`Cost.lean:986`) | |
| `IV_KECCAK_F` | 493,448 | 493,448 | `bytecode.rs:40-47` |
| `RUNS` (largest, 1300 signatures) | stack_log 25, `l` 1004, `k` 546, `m_max` 38, groups `m>1` 47, `q_V` 5673 / 499,902 | stack_log 26, `l` 976, `k` 568, `m_max` 26, groups `m>1` 26, `q_V` 6114 / 500,491 | §4 |
| `k` used in the script | 546 | **800** (measured 608 at 27, ~700 extrapolated) | `theoremA_bounds_v0.9.py` |
| `r_min` (script) | 128 | **192** | |
| `closed form (SEC − log2 320)/2` | 58.339036 | **59.839036** | `params_v03.py` C' |
| Lean `anyCert_bound` cap | `εmsg = 2^-125`, `min(b, 64)` | `εmsg = 2^-128`, `min(b, 64)`, never active (b ≤ 17) | `Grind.lean:37` |

## 9. Script results (Section 1f)

`python3 theoremA_bounds_v0.9.py`, exit 0:

```
1f. leanVM main bc52cb9742 (PR #1160), all parameters re-pinned
     C =   80, k_c = 6: bound <= 1/2 at t <= 2^ 59.34, <= 1 at t <= 2^ 59.84; Grover 1/2 at 2^ 63.65
     C =   80, k_c = 7: same
     C =   24, k_c = 6: bound <= 1/2 at t <= 2^ 60.21, <= 1 at t <= 2^ 60.71
     recursion d = 1, 2, 3 (C = 80): bound <= 1 at t <= 2^57.80, 2^55.79, 2^53.79
```

Section 1e (per-group target only, other parameters held) gives the same leading numbers. `k`, `q_V`, `k_c` and `r_min` enter only terms below `2^-56` at `t = 2^60`, as the draft expected. The new Fiat-Shamir guess term `4(t+k+1)k/2^192` is `2^-122` at `t = 2^58`.

## 10. Not done, and what to check

- The WHIR numerators of `params_v03.py` are Lean's bound `≤ 2^-128`, not recomputed.
- `k` and `l` at stack_log 30 are extrapolated from stack_log 21 to 27; the proofs cannot be produced here.
- The mapping of each measured group to a Lean error name is partly [I] (§2).
- I did not read the aggregation guest's own verifier (L12): `crates/aggregation` still calls `verifier::derive_config`, so the same shapes apply [I].
- `l10-report.md` and `l13-report.md` are not re-derived; §1 and §3 show their structural claims hold. L13's layout facts change in one place: a level ≥ 1 leaf is now 384 B (3 calls, the first block still prover-chosen), a level-0 leaf is still 512 B with a verifier-inserted zero prefix (`transcript.rs:222-224`), so the same coincidence analysis applies [I].
