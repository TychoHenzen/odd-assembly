# Issue 99 — independent quest layout geometry evidence

Baseline `bd1b22b83c04418aa7737bb768a4d8dbfc84d5a3`; generated/code candidate `ed48621c02de168ea2e6fc6e86ad65a2bb234cb6`.

These are independent coordinate-based renders of the actual generated SNBT, not Minecraft screenshots. Every panel uses 28 pixels per quest unit; quest outlines reflect actual sizes. The candidate improves exact horizontal, vertical or 45-degree edges from **39/181 to 169/181 (93.4%)**. No target link is hidden, all ten graphs are mathematically planar, and independent geometry checks found no crossing, overlap, shared ray, under-icon link, or missing prerequisite. All target quest lines other than x/y are byte-identical to the baseline; all 13 non-target chapters are byte-identical. Real integrated in-game visual acceptance remains #95, including its AE2/EV implementation. This report does not claim an owner playtest or approval.

## Edge angles and geometry

| Chapter | Axis / 45° / other before → after | Within 10° before → after | Median deviation (°) before → after | Bounds before → after (units) | Minimum icon clearance before → after |
|---|---:|---:|---:|---:|---:|
| 1. The Island | 2 / 0 / 10 → 8 / 4 / 0 | 3/12 → 12/12 | 20.556 → 0 | 15×4 → 11×3.5 | 0.5 → 0.25 |
| 2. Sifting for Metal | 1 / 0 / 11 → 8 / 3 / 1 | 4/12 → 11/12 | 18.455 → 0 | 11×8.5 → 8.75×6 | 0.5 → 0.25 |
| 4. Low Voltage | 7 / 0 / 19 → 15 / 10 / 1 | 17/26 → 25/26 | 8.13 → 0 | 25.25×9.75 → 17×7.75 | 0 → 0.25 |
| 7. High Voltage | 3 / 0 / 18 → 13 / 5 / 3 | 10/21 → 18/21 | 11.31 → 0 | 12×10.75 → 10×10.75 | 0 → 0.25 |
| Crafting in the World | 5 / 0 / 26 → 17 / 13 / 1 | 9/31 → 30/31 | 14.036 → 0 | 14.5×15.5 → 12.25×16.5 | 0.25 → 0.25 |
| Miniaturization | 3 / 1 / 14 → 8 / 8 / 2 | 7/18 → 16/18 | 14.036 → 0 | 12×8.375 → 9.938×8.312 | 0.25 → 0.25 |
| Crystals, Light and Chips | 7 / 0 / 9 → 11 / 4 / 1 | 8/16 → 15/16 | 9.72 → 0 | 4.5×15.5 → 4.75×14.75 | 0.25 → 0.25 |
| Pocket Dimensions | 0 / 0 / 12 → 7 / 5 / 0 | 2/12 → 12/12 | 20.556 → 0 | 11.25×5.5 → 10.75×5.25 | 0 → 0.25 |
| Botania | 2 / 0 / 13 → 12 / 1 / 2 | 5/15 → 13/15 | 12.995 → 0 | 21×4.75 → 15×4.5 | 0.25 → 0.25 |
| Blood Magic | 8 / 0 / 10 → 11 / 6 / 1 | 14/18 → 17/18 | 4.399 → 0 | 11.25×4 → 9.25×3.875 | 0.25 → 0.25 |

## Edge lengths and components

| Chapter | Longest before → after | Median before → after | Total before → after | Component sizes (preserved; exact members in JSON) | Full graph planar / hidden links |
|---|---:|---:|---:|---:|---:|
| 1. The Island | 4.07 → 2.5 | 2.136 → 1.768 | 29.591 → 20.821 | 12 | yes / 0 |
| 2. Sifting for Metal | 6.185 → 6.5 | 2.755 → 1.509 | 39.399 → 28.067 | 8, 4, 2, 1 | yes / 0 |
| 4. Low Voltage | 14.08 → 5.64 | 3.01 → 2.121 | 98.571 → 60.828 | 24 | yes / 0 |
| 7. High Voltage | 10.404 → 7.198 | 2.693 → 2.828 | 75.737 → 73.233 | 16, 1 | yes / 0 |
| Crafting in the World | 8.732 → 7 | 2 → 2 | 94.671 → 79.025 | 29, 1, 1 | yes / 0 |
| Miniaturization | 8.004 → 3.933 | 3.092 → 2.143 | 61.906 → 41.585 | 13, 2 | yes / 0 |
| Crystals, Light and Chips | 5.062 → 4.25 | 1.629 → 1.625 | 34.338 → 32.253 | 12, 3, 2 | yes / 0 |
| Pocket Dimensions | 4.25 → 4.5 | 2.136 → 2.25 | 30.092 → 28.935 | 10 | yes / 0 |
| Botania | 4.717 → 3.473 | 2.136 → 1.75 | 39.96 → 28.964 | 14 | yes / 0 |
| Blood Magic | 3.021 → 3.005 | 1.953 → 1.625 | 36.114 → 29.892 | 15 | yes / 0 |

HV median length increases slightly (2.693→2.828) while total and maximum length decrease. Pocket and Sifting have slightly longer maximum edges, but shorter total lengths and visibly better structure. Sifting retains one long horizontal span. The pre-existing disconnected component memberships are preserved, not hidden. Blood longest edge remains below 3.02.

## Named before/after geometry, independently inspected

- [1. The Island](layout-island-comparison.png): A deliberate horizontal backbone and compact diagonal side branches.
- [2. Sifting for Metal](layout-sifting-comparison.png): Mostly horizontal/vertical branches; the lower long link remains, with one arbitrary diagonal.
- [4. Low Voltage](layout-lv-comparison.png): The two distant machine groups move closer; the central power hub remains clear.
- [7. High Voltage](layout-hv-comparison.png): The stretched triangle becomes a compact rectangular loop with readable diagonal branches; Gold Cable stays a separate local quest.
- [Crafting in the World](layout-odd2-comparison.png): The formerly splayed groups align in two vertical branches with aligned diagonal connections; the two long parallel spans remain visible.
- [Miniaturization](layout-miniature-comparison.png): The perimeter becomes a compact octagonal cluster with aligned internal branches, and the separate kanthal pair remains distinct.
- [Crystals, Light and Chips](layout-electronics-comparison.png): The existing vertical progression is orderly, with short grouped side branches.
- [Pocket Dimensions](layout-pocket-comparison.png): A fully aligned compact horizontal backbone with diagonal side branches.
- [Botania](layout-botania-comparison.png): A straight horizontal backbone with tidy vertical branches and two arbitrary links.
- [Blood Magic](layout-blood-comparison.png): A compact row-and-column backbone, one arbitrary link; the already-short longest edge decreases.

## Verification

Independent generated-geometry audit examined 23 chapters / 423 quests, 345 visible and 13 pre-existing hidden local connections, zero visible defects or missing prerequisites. The target chapters use all 181 local links. Existing Steam/MV/EV hidden-line counts and all non-target geometry stay unchanged. `networkx.check_planarity` verified the full target graphs, with no hides. Components verified by membership; min clearance 0.25 throughout. [Machine-readable measurements and exact component memberships](measurements.json).

Independent candidate audit SHA-256 `d6d5247e7e52bb2cb10c1a4e614ab4ba367304104257045f2ed103ac8d8f1f93`; baseline audit SHA-256 `b1709d5eb206cee731854d685f1586a45adbb0cf086acd8103b76d33af0e7a37`.

Combined review-fix source `4ff92f9e5e02c1cb6a4951cbd4974750119fc1c6` preserves the exact geometry above. `python scripts/test_checks.py --offline` ran 313 tests, 303 successful and 10 intended skips, zero failures/errors with the authentic exports present. Ruff and the pinned quality gate passed. Export-backed `gen_quests.py .` wrote 25 files for 423 quests in 23 chapters; generated files remained byte-identical and Packwiz refresh was idempotent.

The ten recipe/export inputs were copied hash-exact from successful [hosted CI run 53227102010](https://github.com/TychoHenzen/odd-assembly/actions/runs/53227102010), artifact 18437020590, actual synthetic merge `dbe4bb1a61e51624bd44e5847f397bb0a23814e9` (tree equals reviewed `8398f0f`). Recipe/runtime inputs are unchanged; provenance manifest SHA-256 `3dadb9ea9db0930445757bf58eead9f64af4eff0fe05aa404662d44383577a67`. This is a genuine export-backed regeneration, not a fresh hosted boot. Fresh required CI and guarded merge remain mandatory.
