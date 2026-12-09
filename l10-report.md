# L10: Merkle tree shapes in a leanVM proof (leanVM `ca09ce81`, read-only)

Written for: the PQ-soundness analysis. It needs to know whether each tree's depth and leaf size are fixed before its root is absorbed.

No leanVM code was changed or executed. The files read are the `ca09ce81` tree, via the `scratch/pq-bridge` worktree, whose only difference is `formal/lean_vm/LeanVM/Protocol/PQBridge.lean`. Paths below are relative to the repository root.

- **verified** = read directly in the cited code.
- **inferred** = derived by reasoning or by a transcription of the code, not read off as a statement.
- Rust is `crates/verifier/src/`: `whir.rs`, `transcript.rs`, `lib.rs`, `layout.rs`, `bytecode.rs`, `merkle.rs`.
- Lean is the transcription in `formal/Statement/`: `Verifier/{Whir,Lib,Transcript,Layout}.lean`, `LeanVmVerifier.lean`.

## 0. Which trees exist

**An execution proof (`walk`, `lib.rs:261-394`) has one tree per WHIR level.** There are `k = folds.len() = queries.len()` trees (verified: `whir.rs:82`, and the `Read.openings` push at `transcript.rs:259`, once per `merkle` call).

| Tree | Where its root enters the transcript | Where it is opened |
|---|---|---|
| Level-0 tree, the committed stack | `lib.rs:285-286` (two scalars, `Digest::from_halves`) | `whir.rs:322` (non-final level 0) |
| Level-`i` tree, `i ≥ 1` | `whir.rs:313-314` (`next_root`), in iteration `i-1` | `whir.rs:322` (non-final) or `whir.rs:286` (final level), in iteration `i` |

Final level: iteration `k-1` opens the last committed root and commits none.

**There is no separate "Keccak batch tree" in an execution proof.**
- The Keccak reduction's committed states live in the `q_keccak` region of the one stack (`lib.rs:348-361`, `layout.rs:569-578`). They are opened through the same level-0 tree (verified).
- A distinct Keccak-batch commitment exists only in `verify_keccak_batch` (`lib.rs:210-259`), a separate proof type.
  - Its callers are `crates/{experimental,stable}_prover/keccak_gkr/{tests,benches}` only (verified by grep).
  - Its tree structure is identical: one root (`lib.rs:239-240`) opened by `verify_stacked_opening` (`lib.rs:257`) through `verify_whir`.
  - I report it as "level-0 tree, Keccak-batch variant" in §1.

Not in a proof, so out of scope:
- The DA blob tree (`da.rs`, `lean_da`) is a statement-level object.
- The XMSS and SPHINCS trees are inside guest programs.

## 1. Answers per tree

### (a) Where the verifier fixes depth and leaf size

**Rust, every level.** `verify_whir`, loop body, for level `L` after its fold rounds (`whir.rs:251-272`):

```rust
264  let mu = log_n - alphas.len();
267  let block_length = 1 << (mu + level_rate);            // leaves = 2^depth
271  let leaf_words = if level == 0 { 1 << fold_count } else { 2 << fold_count };
272  let row_words  = if level == 0 { lanes } else { leaf_words };
```

These go to `Transcript::merkle(current_root, block_length, queries, row_words, leaf_words)` at `whir.rs:286` (final level) and `whir.rs:322` (non-final level). Inside `merkle`, `height = log2_strict(block_length)` (`transcript.rs:210`).

**Lean.** The shape is fixed when the root is read. `commit height width row` stores `(root, height, width, row)` in `s.roots` at `Transcript.lean:357-366`, and `query i` opens against that stored shape at `Transcript.lean:368-370`. The shape values are supplied by the program at the commit node:
- stack tree: `Whir.lean:246-253` (`commitStack`: `readCommitment (levelHeight logN level) (2 ^ level.fold) lanes`)
- level `i+1` tree: `Whir.lean:218` (`readCommitment (levelHeight mu next) (2 * 2 ^ next.fold) (2 * 2 ^ next.fold)`)
- `levelHeight`: `Whir.lean:174-177`
- Lib wiring: `Lib.lean:93-95` (`readAnnouncedSizes`, then `commitStack layout.stackLog logInverseRate layout.stackLanes`)

**Keccak-batch variant.** The depth is `stack_log - 6 + log_inv_rate` through the same `whir.rs:264-272`. `stack_log = log_steps + shape.slot_bits()` is set at `lib.rs:222`, window-checked at `lib.rs:225-228`, and lanes are set at `lib.rs:255-256`.

Values, with `n = stack_log`, `r = log_inv_rate`, `ℓ_L` = fold count of level `L`, and `μ_L = n − Σ_{j≤L} ℓ_j`:

| Tree | Depth = log2 leaves | Leaf size (K-words) | Words the proof carries per opened leaf |
|---|---|---|---|
| Level 0 | `n − 6 + r` (`μ_0 + r`) | `2^6 = 64` (`INITIAL_FOLDING_FACTOR`, `whir.rs:15`) | `lanes = stack_lanes` (≤ 64), the leaf's other `64 − lanes` words are zeros the verifier inserts (`transcript.rs:216-218`) |
| Level `L ≥ 1` | `μ_L + ν_L`, `ν_L = ν_{L-1} + ℓ_{L-1} − red_L` (`whir.rs:77`), `red_1 = 3`, `red_{L>1} = 1` (`whir.rs:19-21`, `72-76`) | `2 · 2^{ℓ_L}`, which is 32 in all 60 shapes, `ℓ_L = 4` for every `L ≥ 1` (`whir.rs:17`, `78`) | all 32 |

Status:
- Formulas: verified.
- "Lanes ≤ 64": inferred. `placed ≤ 2^total_log ≤ 2^stack_log` (`layout.rs:585-591`, `597-599`), so `ceil(placed / 2^(n−6)) ≤ 64`. The usize subtraction `leaf_words − row_words` at `transcript.rs:216` therefore cannot underflow.
- Fold count 4 and 32-word leaves for every `L ≥ 1`: verified by running a transcription of `derive_config` over all 60 shapes (§4). The reason is that the loop only runs while `remaining > 5`, so `min(4, remaining) = 4`.
- The Lean depth `levelHeight` agrees with the Rust depth for all 60 shapes (checked in the same script; the Lean query table also equals the Rust one).

### (b) Dependency of those values

Both depth and leaf size are **functions of the 8 announced scalars, the bytecode length (via the IV) and constants only**. In particular they are never functions of any challenge, the root, or any later scalar.

**Chain for every tree** (verified unless marked):
1. `Sponge::new(fiat_shamir_iv, public_input)` (`transcript.rs:35-48`, `lib.rs:263`): the IV is `keccak(TAG ‖ stacked_bytecode)` (`bytecode.rs:40-47`). The bytecode length `bytecode.len()` therefore comes with the statement and is bound by the IV.
2. The announced scalars, read and absorbed first (`lib.rs:266`; Lean `Lib.lean:28`): `log_memory`, six `table_rows`, `log_inv_rate`, so `2 + N_TABLES = 8` (`N_TABLES = 6`, `layout.rs:406`). Checks:
   - high limbs are zero: `lib.rs:267-270`
   - `r ∈ [1,4]`: `lib.rs:274-277`
   - memory and rows windows: `layout.rs:619-624`
3. `build_layout(bytecode, log_memory, table_rows)` (`lib.rs:278`, `layout.rs:613-660`):
   - `table_log_heights = max(log2_ceil(rows), floor)` (`layout.rs:527-533`)
   - `kappas` from `column_kappas` (`layout.rs:554-567`): `log_memory` (×3), `log_bytecode = log2(bytecode.len()) − BUS_BITS` (`layout.rs:618`, `625`), and the Keccak shape `{log_steps = table_log_heights[OP_KECCAK], depth = 12}` (`layout.rs:519-524`; `KECCAK_DEPTH = 12`, `layout.rs:82`)
   - `stack(&kappas)` (`layout.rs:582-593`): `stack_log = max(16, total_log)` (`layout.rs:586`) and `stack_lanes` (`layout.rs:591`)
   - window `stack_log ∈ [16, 30]`: `lib.rs:279-282`
4. Level-0 root absorbed at `lib.rs:285-286`, after steps 1-3, so depth `n − 6 + r` and lanes are known before it.
5. `derive_config(log_n = stack_log, r)` (`whir.rs:66-88`, called at `whir.rs:243`) gives `folds`, `log_inv_rates`, and `queries` (static table, `whir.rs:43-48`, `58-63`). It uses constants `whir.rs:11-23` only.
6. For `L ≥ 1`, `μ_L = log_n − alphas.len()` (`whir.rs:264`). `alphas.len()` is a count of fold rounds, `Σ_{j≤L} ℓ_j`, independent of the challenges' values. So the depth of tree `L` is determined by `(n, r)` alone, **before** the root of tree `L` is absorbed at `whir.rs:313-314` in iteration `L − 1`.

**Per tree:**

| Tree | Depth and leaf size are a function of | Verdict |
|---|---|---|
| Level 0 | announced 8 scalars, bytecode length (IV), constants | **verified**: all absorbed before `lib.rs:285` |
| Level `L ≥ 1` | `(stack_log, r)`, i.e. the same data as level 0, plus constants | **verified**: nothing else enters `derive_config` |
| Keccak-batch tree | **function arguments** `(log_steps, depth, log_inv_rate)` (`lib.rs:210-216`), also written into the public input (`lib.rs:229-238`), so absorbed by the first permutation. No announced scalars, no bytecode | **verified** |

Position counts per tree (the number of leaf rows opened, `config.queries[L]`) are a table lookup on `(n, r)` (`whir.rs:285`, `319`) and so have the same dependency. The distinct positions actually opened depend on sampled challenges (`whir.rs:95-107`), which is not a shape input.

Lean mirror (**verified**): the `commit` node's `height`, `width`, `row` are arguments of the node, so they can depend only on what the continuation has read before it. `readAnnouncedSizes` (`Lib.lean:27-36`) feeds `commitStack`, and `whirLevels` computes `mu` from `s.alphas.length` (`Whir.lean:194`) and `levelHeight mu next` at the commit (`Whir.lean:218`).

### (c) Anything taken from the opening proof itself?

**No depth, leaf count, row length or path length is read from the proof.** The proof has no length fields at all, only raw bytes. The proof-transport header says so: `transcript.rs:5-8` ("16 bytes a scalar, 8 a word … a row, its words little-endian, or a 32-byte sibling").

In `Transcript::merkle` (`transcript.rs:202-261`):
```rust
210  let height = log2_strict(block_length)?;                 // caller's block_length, whir.rs:267
211  let mut positions = queries.to_vec();                      // sampled queries, whir.rs:285 / 319
212  positions.sort_unstable();
213  positions.dedup();
216  let mut leaf = vec![K::ZERO; leaf_words - row_words];      // caller's sizes, whir.rs:271-272
217  let (row, _) = self.back(8 * row_words)?.as_chunks();      // exactly row_words words
224  for _ in 0..height { ... }                                 // path length = height
228  let sibling = match rest.next_if(|&(next, _)| next == index ^ 1) {
229      Some((_, sibling)) => sibling,
230      None => Digest(self.back(32)?.try_into().unwrap()),    // sibling digest count follows from the positions
```

- **Depth:** the loop at `transcript.rs:224` runs `height` times, with `height` from the caller.
- **Rows per opening:** one row per distinct position (`transcript.rs:215-219`), from sampled queries.
- **Siblings:** one digest is read only where no neighbouring queried node supplies it (`transcript.rs:228-231`), so their number is a function of the positions and the depth.
- **What the prover supplies:** only the row words and the sibling digests, authenticated by `nodes.iter().all(|&(_, node)| node == root)` (`transcript.rs:241-244`). The check is skipped when `checked == false`, which is the unchecked replay (`transcript.rs:118`, `131-134`). A replay still walks the same lengths.
- **`MerklePath`** (`merkle.rs:15-22`) is an output built by the verifier from the read bytes (`transcript.rs:248-259`). Its `siblings` length is `height`. It is not an input that is parsed.

Implicit length cross-check (**verified**): `Transcript::finish` requires the two cursors to meet (`transcript.rs:289-292`, `ProofNotConsumed`), and a short proof gives `ProofExhausted` (`transcript.rs:151`, `162`). The total proof length is thus a deterministic function of the announced shape and the sampled queries, and any change in a depth or row length would misalign the whole front/back read.

Leaf index: `sample_queries` masks into `[0, block_length)` (`whir.rs:103`). `merkle` relies on that (`transcript.rs:199-201`: "a larger one would open the leaf at its residue").

Lean (**verified**): `openWith` (`Transcript.lean:310-328`) takes `height width row` from the stored commitment shape. It reads leaf rows with `takeRowBack row` (`Transcript.lean:239-242`) and siblings with `takeDigestBack` (`245-248`). It never parses a size. The pairing rule `pairUp` (`256-267`) says "sibling is next iff `i` even and `j = i+1`", versus Rust's `next == index ^ 1`. These agree on ascending, deduplicated positions (**inferred**; I did not prove it).

### (d) Maximum number of trees in one proof, over the 60 shapes

The 60 shapes are `log_n ∈ [16, 30]` (`MIN/MAX_STACKED_LOG`, `layout.rs:93-94`; window check `lib.rs:279-282`) times `r ∈ [1, 4]` (`whir.rs:11-13`). That is 15 × 4 = 60, exactly the size of `WHIR_QUERIES` (`whir.rs:43-48`) and of `queryTable` (`LeanVmVerifier.lean:107-123`).

**`k_c = 6`**, attained by the 12 shapes `log_n ∈ {28, 29, 30}`, `r ∈ {1, 2, 3, 4}`.

| log_n | trees `k` | shapes |
|---|---|---|
| 16-19 | 3 | 16 |
| 20-23 | 4 | 16 |
| 24-27 | 5 | 16 |
| 28-30 | 6 | 12 |

Closed form: `k = 1 + ⌈(log_n − 11) / 4⌉`, independent of `r`. For all 60 shapes `derive_config` returns `Ok`, i.e. `queries.len() == folds.len()` holds.

For `k = 6` the trees opened, by depth:
- `(30, r = 1)`: depths 25, 24, 23, 22, 21, 20; queries 218, 55, 32, 23, 18, 15
- `(30, r = 4)`: depths 28, 27, 26, 25, 24, 23; queries 55, 32, 23, 18, 16, 14

Status: the table above is **verified by computation** on a Python transcription of `derive_config` (`whir.rs:66-88`) with `WHIR_QUERIES` parsed from `whir.rs:43-48`. It is **not** an execution of the Rust. The transcription's query lists equal the Lean `queryTable` for all 60 shapes, and its level depths equal the Lean `levelHeight` ones. The closed form is inferred from the table, not proved.

Reachability: `derive_config` accepts all 60 pairs. Whether every `stack_log` in 16-30 is reachable by some choice of announced sizes I did not check (inferred: yes, since `stack_log = max(16, ⌈log2 Σ 2^κ⌉)` and the announced sizes set `κ` freely within windows).

The Keccak-batch proof type has the same `k` for its `stack_log = log_steps + slot_bits`. With `depth = 12` (`ROUNDS = 24`, `hash.rs:8`), `slot_bits = log2_ceil(25 · 2) = 6`.

## 2. What this means for a "depth is fixed before the root" argument

- **Shape of every tree is a function of data already in the transcript when its root is absorbed.** That is the 8 announced scalars, the IV and constants. This is the property you asked about, and it holds for all trees (verified, with the chain in §1(b)).
- **One detail that is easy to miss:** the depth of a later tree is fixed by the *shape*, not by the earlier fold challenges. Only the count `alphas.len()` enters (`whir.rs:264`), never their values.
- **Nothing in the opening proof can override a shape.** The proof format has no length fields (§1(c)).
- **The Lean model fixes the shape at the commit node** (`Transcript.lean:357-366`), which is the form an argument about "history before the commit determines the shape" would use.

## 3. Not checked

- The recursion guest / zkDSL verifier (`guests/`, `crates/aggregation`) is a separate implementation and was not read. `aggregation/src/child.rs:16` calls `verifier::derive_config`, which suggests it takes the same shape source, but that is inferred from the call alone.
- The prover-side trees (`crates/*_prover/pcs`) were not read.
- I did not run any Rust or Lean. The `k` table is from a transcription (§1(d)).

## 4. Appendix: all 60 shapes

`r` = `log_inv_rate`. Depths are the tree opened at each level (level 0 first). Leaf words are 64 at level 0 and 32 at every later level in all 60 shapes.
Generated by the transcription described in §1(d) (scratch script `/private/tmp/claude-501/s/813433359999/scratchpad/l10_shapes.py`, not part of any repository).

| log_n | r | k | depths (level 0 first) | queries |
|---|---|---|---|---|
| 16 | 1 | 3 | 11, 10, 9 | 230, 60, 42 |
| 16 | 2 | 3 | 12, 11, 10 | 112, 47, 35 |
| 16 | 3 | 3 | 13, 12, 11 | 74, 39, 30 |
| 16 | 4 | 3 | 14, 13, 12 | 56, 33, 27 |
| 17 | 1 | 3 | 12, 11, 10 | 225, 58, 38 |
| 17 | 2 | 3 | 13, 12, 11 | 111, 46, 32 |
| 17 | 3 | 3 | 14, 13, 12 | 74, 38, 28 |
| 17 | 4 | 3 | 15, 14, 13 | 55, 32, 25 |
| 18 | 1 | 3 | 13, 12, 11 | 222, 57, 35 |
| 18 | 2 | 3 | 14, 13, 12 | 110, 45, 31 |
| 18 | 3 | 3 | 15, 14, 13 | 73, 37, 27 |
| 18 | 4 | 3 | 16, 15, 14 | 55, 32, 24 |
| 19 | 1 | 3 | 14, 13, 12 | 220, 56, 34 |
| 19 | 2 | 3 | 15, 14, 13 | 110, 45, 29 |
| 19 | 3 | 3 | 16, 15, 14 | 73, 37, 26 |
| 19 | 4 | 3 | 17, 16, 15 | 55, 32, 23 |
| 20 | 1 | 4 | 15, 14, 13, 12 | 219, 55, 33, 27 |
| 20 | 2 | 4 | 16, 15, 14, 13 | 109, 44, 29, 24 |
| 20 | 3 | 4 | 17, 16, 15, 14 | 73, 37, 25, 22 |
| 20 | 4 | 4 | 18, 17, 16, 15 | 55, 32, 23, 20 |
| 21 | 1 | 4 | 16, 15, 14, 13 | 218, 55, 32, 25 |
| 21 | 2 | 4 | 17, 16, 15, 14 | 109, 44, 28, 23 |
| 21 | 3 | 4 | 18, 17, 16, 15 | 73, 37, 25, 20 |
| 21 | 4 | 4 | 19, 18, 17, 16 | 55, 32, 23, 19 |
| 22 | 1 | 4 | 17, 16, 15, 14 | 218, 55, 32, 24 |
| 22 | 2 | 4 | 18, 17, 16, 15 | 109, 44, 28, 22 |
| 22 | 3 | 4 | 19, 18, 17, 16 | 73, 37, 25, 20 |
| 22 | 4 | 4 | 20, 19, 18, 17 | 55, 32, 23, 18 |
| 23 | 1 | 4 | 18, 17, 16, 15 | 218, 55, 32, 23 |
| 23 | 2 | 4 | 19, 18, 17, 16 | 109, 44, 28, 21 |
| 23 | 3 | 4 | 20, 19, 18, 17 | 73, 37, 25, 19 |
| 23 | 4 | 4 | 21, 20, 19, 18 | 55, 32, 23, 18 |
| 24 | 1 | 5 | 19, 18, 17, 16, 15 | 218, 55, 32, 23, 20 |
| 24 | 2 | 5 | 20, 19, 18, 17, 16 | 109, 44, 28, 21, 18 |
| 24 | 3 | 5 | 21, 20, 19, 18, 17 | 73, 37, 25, 19, 17 |
| 24 | 4 | 5 | 22, 21, 20, 19, 18 | 55, 32, 23, 18, 16 |
| 25 | 1 | 5 | 20, 19, 18, 17, 16 | 218, 55, 32, 23, 19 |
| 25 | 2 | 5 | 21, 20, 19, 18, 17 | 109, 44, 28, 21, 17 |
| 25 | 3 | 5 | 22, 21, 20, 19, 18 | 73, 37, 25, 19, 16 |
| 25 | 4 | 5 | 23, 22, 21, 20, 19 | 55, 32, 23, 18, 15 |
| 26 | 1 | 5 | 21, 20, 19, 18, 17 | 218, 55, 32, 23, 18 |
| 26 | 2 | 5 | 22, 21, 20, 19, 18 | 109, 44, 28, 21, 17 |
| 26 | 3 | 5 | 23, 22, 21, 20, 19 | 73, 37, 25, 19, 16 |
| 26 | 4 | 5 | 24, 23, 22, 21, 20 | 55, 32, 23, 18, 15 |
| 27 | 1 | 5 | 22, 21, 20, 19, 18 | 218, 55, 32, 23, 18 |
| 27 | 2 | 5 | 23, 22, 21, 20, 19 | 109, 44, 28, 21, 17 |
| 27 | 3 | 5 | 24, 23, 22, 21, 20 | 73, 37, 25, 19, 16 |
| 27 | 4 | 5 | 25, 24, 23, 22, 21 | 55, 32, 23, 18, 15 |
| 28 | 1 | 6 | 23, 22, 21, 20, 19, 18 | 218, 55, 32, 23, 18, 16 |
| 28 | 2 | 6 | 24, 23, 22, 21, 20, 19 | 109, 44, 28, 21, 17, 15 |
| 28 | 3 | 6 | 25, 24, 23, 22, 21, 20 | 73, 37, 25, 19, 16, 15 |
| 28 | 4 | 6 | 26, 25, 24, 23, 22, 21 | 55, 32, 23, 18, 15, 14 |
| 29 | 1 | 6 | 24, 23, 22, 21, 20, 19 | 218, 55, 32, 23, 18, 15 |
| 29 | 2 | 6 | 25, 24, 23, 22, 21, 20 | 109, 44, 28, 21, 17, 15 |
| 29 | 3 | 6 | 26, 25, 24, 23, 22, 21 | 73, 37, 25, 19, 16, 14 |
| 29 | 4 | 6 | 27, 26, 25, 24, 23, 22 | 55, 32, 23, 18, 16, 14 |
| 30 | 1 | 6 | 25, 24, 23, 22, 21, 20 | 218, 55, 32, 23, 18, 15 |
| 30 | 2 | 6 | 26, 25, 24, 23, 22, 21 | 109, 44, 28, 21, 17, 15 |
| 30 | 3 | 6 | 27, 26, 25, 24, 23, 22 | 73, 37, 25, 19, 16, 15 |
| 30 | 4 | 6 | 28, 27, 26, 25, 24, 23 | 55, 32, 23, 18, 16, 14 |
