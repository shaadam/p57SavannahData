# Supplement: From Habitat Preference to Landscape Art (p57)

Version v1.8, 2026-12-22. It matches the preprint text of 2026-12-22, whose data availability statement names this release.

Supplement to Shavit, A. Y., "From Habitat Preference to Landscape Art: The Identification Limits of a Savannah Feature Rule" (preprint). It holds the code behind the numbers and exhaustive checks the paper prints, with captured output. It holds no figures, figure scripts or third-party data. The public-data checks read public third-party data, which stay at their sources; the scripts in `t3_segmentation`, `t4_clpd` and `t5_nga` download them, the files for `t1_chcaa` and `t2_lin2022` are downloaded by hand from the addresses in their provenance files, and the provenance files record what was read. License: MIT (see LICENSE).

## What each file checks

The files for the paper's exact checks are in `analysis/`. Each `.py` or `.wl` file there has its captured output in the `.out.txt` file of the same name. The public-data and simulation files are in `public-data-tests/` and `simulation/` (see below).

| File | What it checks | Paper statement |
|---|---|---|
| `p57_sanity_recompute.py` | Interval classification of the picture rule on set cases and 20,000 random cases. The ground and grass example (60% of a 5% ground patch is 3% of the picture). The collection example (prevalence from 1/6 to 1/2) and the two-collection difference bounds. A label fixed by its features is constant at fixed features. | Propositions 1, 3 and 4; the ground-and-grass example; the collection example |
| `p57_worked_examples_recompute.py` | The 11 by 11 one-pixel bridge (patches of 55 and 111 pixels out of 121). The two readings of the openness ratio. The grass bound `A >= g0*o0` on every integer area up to 9 pixels. The collection bounds. The absorbed label coefficient. A coupled-measurement example, where the joint set settles the grass ratio and a coordinate box does not. | Propositions 1 to 4; the numbers of the 11 by 11 bridge |
| `p57_prop2_family_check_2026-10-26.py` | The one-pixel family on grids of odd width 2k+1, for k = 1, 2, 3, 5 and 10. The script places the barrier in the central column, which is the paper's central-row barrier turned a quarter turn. | Proposition 2 |
| `p57_appendix_checks_2026-10-26.py` | Lines C12a to C12d: the diagonal-barrier family, the largest one-pixel jump on every 3x3, 3x4 and 4x4 mask, and the comparison with the central-row family. Line C19: pixel edits that move the largest patch by at most one pixel. Line C14: which prevalence values and endpoints are attainable. Line C16: the grass floor. Line C17: the coupled-interval projections on 300 random boxes and two worked cases; the second worked case is the paper's coupled-measurement witness (`G` from 0.4 to 0.6, `q = 0.5`, `A = 0.3` leaves only `G = 0.6`), asserted inside the line. Line C18: the openness ratio falls as hidden area grows. | Proposition 2; the one-pixel bounds; the grass floor; the interval projections; the prevalence endpoints; the coupled-measurement witness |
| `p57_prop4_iff_check_2026-10-26.py` | The endpoint condition for the difference between two collections, necessary and sufficient. It takes every nonempty set of joint completions as the feasible set, 264,350 sets in all, for two collections with at most two unresolved units each and four settings of the definite counts. It also prints a case where each collection reaches its extremes and the difference does not. | Proposition 4; the prevalence-difference endpoints |
| `p57_A1_pixel-units_check_2026-11-21.py` | The one-pixel bound 3/4 + 1/(4F), with F counted in pixels, on every mask and single-pixel change on every rectangular grid of at most 16 pixels (one orientation of each shape). | The one-pixel bound in pixel units |
| `p57_A1_exact_change_check.py` | The exact one-pixel change `max(0, 1+M-b)` and the whole-pixel bound `1 - ceil((F-1)/4)/F`, on every mask and every added pixel of every rectangular grid of at most 16 pixels (2,449,889 additions). Standard library only. | The exact one-pixel change and the whole-pixel bound |
| `p57_trees_and_eligibility_check.py` | With three trees, `D` takes only the values 0, 1/3 and 1, and `D >= 0.50` holds exactly when all three crowns stand apart (all 8 touching patterns). Unresolved units that prove ineligible keep the prevalence inside `y/J` to `(y+u)/J` (every integer case with `J` up to 12). Standard library only. | The three-tree values of `D`; Proposition 4 with ineligible units |
| `p57_crown_and_setvalued_check.py` | Crown separation: the values the share of separate crowns `D` can take among two to seven trees (every contact pattern), how one added contact or one added separate tree moves it, and the paper's four-tree example (one touching pair and one separate crown give 1/3; a fourth separate tree gives 1/2). Set-valued masks: the largest open patch, `D` and the grass ratio `G` lie between their values on the confirmed and the possible versions, on every confirmed and possible mask of a 3 by 3 and a 2 by 4 grid, every contact set among four trees and every assignment of allowed states to five pixels; the 11 by 11 bridge mask with its central pixel uncertain gives 55/121 to 111/121. Standard library only, exact fractions. | The crown-separation counts; the set-valued mask bounds; the four-tree example |
| `p57_interval_projections_2026-10-26.wl` | A second route in Wolfram Language (quantifier elimination, no shared code with the Python files) for the interval statements of lines C16 and C17. | The grass floor; the interval projections |
| `p57_symbolic_checks_2026-12-08.wl` | Symbolic re-decisions in Wolfram Language (no shared code with the Python files): the one-pixel averaging bound for at most four merged patches, its reduction to `3/4 + 1/(4F)`, the exact change `max(0, 1+M-b)`, the whole-pixel bound and the limits of the two pixel families; the prevalence bounds `y/J` and `(y+u)/J` with ineligible unresolved units and the two-frame outer bounds; also rows for Propositions 1 and 2, the grass floor and the interval projections. Each claim line reads `True` and each CONTROL line, a wrong variant, reads `False` (30 and 21 lines). | The one-pixel bounds; the prevalence bounds |

The Python file `p57_appendix_checks_2026-10-26.py` also prints lines C13 and C15. The paper makes no claim from those two lines.

Three lines of `p57_appendix_checks_2026-10-26.py` draw random cases at a fixed seed: C14 (4,000 random feasible sets), C16 (2,000 random families) and C17 (300 random boxes). The random parts of `p57_sanity_recompute.py` (20,000 random boxes, 200 random feature vectors) and of `p57_worked_examples_recompute.py` (50 random feature pairs for the absorbed label coefficient) also use fixed seeds. Every other check is exhaustive or exact. Changing a seed changes the cases drawn; each line should still read `claim HOLDS; control FIRED`.

## Run

The Python files need Python 3 with numpy, scipy and sympy. From this folder:

    ./run-all.sh

The script runs the nine Python files and compares each output byte for byte with its `.out.txt`. It prints `match` per file and exits 0 only if all nine match. Set `PYTHON=/path/to/python3` to choose the interpreter. Each file includes negative controls (deliberately wrong claims that the check must reject), and their results are part of the printed output.

The two Wolfram files need Mathematica or Wolfram Engine, and `run-all.sh` does not run them:

    wolframscript -file analysis/p57_interval_projections_2026-10-26.wl
    wolframscript -file analysis/p57_symbolic_checks_2026-12-08.wl

In the first, each of its three lines should read `True` for the claim and `False` for the control. In the second, every claim line should read `True` and every CONTROL line `False`; its captured output is the run of 2026-12-08 (local wolframscript), and a rerun in Wolfram 15.0.1 on 2026-12-15 printed the same 52 lines.

The captured output reproduces with Python 3.8.8 from Anaconda (x86_64), numpy 1.20.1, scipy 1.6.2 and sympy 1.8. A cold run of the nine Python files (from a fresh copy of the repository) took 77 seconds on a laptop on 2026-12-12. The eight files of v1.2 took 76 seconds on 2026-12-04. The six files of v1.1 took 62 seconds on 2026-11-29 and 366 seconds on 2026-12-03, while many other jobs were running.

cold-run: 6 min at most (88 s measured from a fresh copy of v1.4, 2026-12-15; 77 s for v1.3, 2026-12-12; 76 s for the eight v1.2 files, 2026-12-04; 366 s for the six v1.1 files on a heavily loaded laptop, 2026-12-03)

## Public data and simulation

| Folder or file | What it does | Paper statement |
|---|---|---|
| `public-data-tests/t1_chcaa/` | Machine tree masks of 500 paintings (reference 26): the crowns-apart test, its flips under one-step dilation and erosion, the synthetic controls, the four- and eight-neighbor convention (`t1b_convention.py`) and extra counts (`t1c_extra.py`). `t1_provenance.tsv` records the data revision and the shard hash. | Crowns-apart flips on machine tree masks |
| `public-data-tests/t2_lin2022/` | Descriptive read of reference 27, with the rank correlations of three patch measures with the beauty scores and two permutation tests (scores shuffled within seasons; whole sites shuffled). The paper reports these correlations and draws no preference claim from them. `t2_lin2022_nine_measures.py` gives the correlation of each of the nine patch measures and its p value corrected for nine (200,000 shuffles of whole sites); its captured output is `out/t2_nine_measures.txt`. | The reference 27 description, its rank correlations and their correction for nine measures |
| `public-data-tests/t3_segmentation/` | The public segmenter on 20 public-domain Met landscapes (reference 30): `t3_fetch_met.py` downloads the images, `t3_segment_intervals.py` runs the model and the interval classification. `out/t3_met_object_ids.txt` lists the 20 object IDs; `t3_model_provenance.tsv` hashes the weights. | The public segmenter on the 20 Met landscapes |
| `public-data-tests/t4_clpd/` | The fixed-in-advance go/no-go test on the CLPD painting tiles (reference 31), with its protocol and the hashes of the 12 sampled tiles. | The CLPD tile test |
| `public-data-tests/t5_nga/` | The National Gallery of Art accession frame (reference 32), with its protocol, the landscape-definition counts and a check that the `pd.concat` form equals the earlier `DataFrame.append` form. | The NGA accession frame |
| `public-data-tests/third-party-provenance.tsv` | SHA-256 hashes of the third-party files read, the segmenter's files and the Met images. | The public-data checks; the data availability statement |
| `simulation/p57_one-pixel-scale_1212x.py` | The random-mask simulation of the best one-pixel rise (seeds 57064, 57128, 57256; 1,000 masks per width, about four minutes), with the comparison against an earlier simulation round. | The random-mask simulation of the one-pixel rise |
| `simulation/p57_one-pixel-peak-grid.py` | The random-mask peak on a finer grid of ground shares (0.570 to 0.610 in steps of 0.005), on the same 1,000 masks per width as the simulation, with two controls: the 0.60 means must equal the simulation's captured JSON, and a planted wrong seed must differ. It reads the counting function from the simulation script (about half a minute). | The finer grid near the random-mask peak |
| `simulation/p57_one-pixel-bruteforce_w55.py` | A brute-force recount of the simulation's one-pixel rise: it relabels the whole mask after each one-pixel change, on every 3 by 3 and 4 by 4 mask and on random masks, under both adjacencies, with three planted controls. It reads the counting function from the simulation script itself. | The brute-force recount of the one-pixel rise |
| `simulation/p57_chcaa-flips_1212x.py` | Verdict flips on the tree masks by edit size. | The verdict flips by edit size |
| `simulation/p57_tree-cutoff-sweep.py` | Whether the crowns-apart flips depend on the 0.50 cutoff: flips under a one-pixel edge move at cutoffs from 0.10 to 0.90, how often the move changes `D` itself, and the flips by picture size. Three controls: the flip counts at 0.50, an edit that changes nothing, a cutoff above one. Standard library only. | The flips at other cutoffs and by picture size |
| `simulation/p57_tree-score-threshold.py` | What changes when the trees scored below 0.5 by the detector are dropped: the tree count and each test of the tree half. Three controls. Standard library only. | The counts after low-scored trees are dropped; the counts before any edit |

Per-item outputs (one row per painting, tile or accession record) are left out, because they carry third-party records; the scripts write them again when run. The summaries in each `out/` folder are the captured output.

Run order (network needed, Python packages in `public-data-tests/requirements.txt`): run each `t*_fetch` script, then the test scripts, then the summarise scripts, from the repository root. `simulation/p57_one-pixel-scale_1212x.py` takes the repository root and an output path, and reads the per-painting output of `t1_mask_fragility.py`. The brute-force recount needs no download:

    python3 simulation/p57_one-pixel-bruteforce_w55.py simulation/p57_one-pixel-scale_1212x.py

Its output should equal `simulation/p57_one-pixel-bruteforce_w55.out.txt` and end with `VERDICT: ... True`. A cold run from a fresh copy took 113 seconds on 2026-12-15 (Python 3.8.8, numpy 1.20.1, scipy 1.6.2).

The finer grid also needs no download:

    python3 simulation/p57_one-pixel-peak-grid.py simulation/p57_one-pixel-scale_1212x.py simulation/p57_one-pixel-scale_1212x.json <outjson>

Its output should equal `simulation/p57_one-pixel-peak-grid.out.txt` and end with `VERDICT: ... True; ... True`.

The two tree-mask counts read the per-painting output that `t1_mask_fragility.py` writes, and the nine-measure script reads the two files of reference 27:

    python3 simulation/p57_tree-cutoff-sweep.py <t1_per_painting.jsonl> simulation/p57_chcaa-flips_1212x.json
    python3 simulation/p57_tree-score-threshold.py <t1_per_painting.jsonl>
    python3 public-data-tests/t2_lin2022/t2_lin2022_nine_measures.py <folder with SBE.xlsx and data.xlsx>

Each takes a few seconds and ends with `VERDICT: all controls held: True`.

## Provenance

Version v1.0 held six Python files. Version v1.1 added the captured output of the Wolfram file. Version v1.2 makes four changes. (1) Line C17 tested a fallback case only at the two ends of the ground-share interval, so under some other seeds it read `claim FAILS` although the statement holds; it now tests the case exactly, and its captured output at the deposited seed is unchanged. (2) It adds `p57_A1_exact_change_check.py` and `p57_trees_and_eligibility_check.py` for statements added to the paper after v1.1. (3) It renames two Python files and the Wolfram file to plain names (formerly `p57_16-13_recompute`, `p57_G01X_cycles_check_2026-10-26` and `p57_G01X_cycles_C16C17_2026-10-26`). (4) It removes internal review labels from code comments and two captured output lines; no number changed. Version v1.3 adds `p57_crown_and_setvalued_check.py` for the crown-separation and set-valued mask statements and the four-tree example, statements added to the paper after v1.2; no earlier file or captured output changed. Version v1.4 adds the public-data and simulation scripts, summaries and provenance files (`public-data-tests/`, `simulation/`) and the second Wolfram file `p57_symbolic_checks_2026-12-08.wl` with its captured output; internal run labels were removed from file headers and one printed title line of `t4_summarise.py` and its summary, and no number changed. No earlier file or captured output changed. Version v1.5 replaces pointers to numbered places in the paper with the statement checked, so the supplement stays correct if the paper is renumbered; the printed check labels of `p57_crown_and_setvalued_check.py` and their captured lines change with it, and no code path or number changed. Version v1.6 runs the random-mask simulation with 1,000 masks per width instead of 100, 50 and 20, because 20 masks at width 256 gave an unstable mean. The seeds are unchanged, so the earlier masks are the first ones of each stream. Its captured output and JSON change in the random-mask lines, which now also print the standard error at the peak. It also adds `simulation/p57_one-pixel-peak-grid.py` with its captured output and JSON, which reads the same masks on a finer grid near the peak. No other file changed. Version v1.7 adds a whole-site shuffle to `t2_lin2022_descriptive.py`, because the same 29 sites are photographed in every season, and three lines of counts to `t1_summarise.py` (collections, flips by direction, one-pixel rise by picture size); the earlier lines of both captured summaries are unchanged. It renames the JSON key `at045` to `at044`, the ground share the value was read at, and removes internal run labels from script headers and internal paths from two provenance files. In the per-tile output that `t4_clpd_gonogo.py` writes, each of the 12 sampled masks also scored above all eleven mismatched images (`align_beats_all`), not only above their median. The two dated `PROTOCOL.md` files are left as written. No earlier number changed. Version v1.8 adds `simulation/p57_tree-cutoff-sweep.py`, `simulation/p57_tree-score-threshold.py` and `public-data-tests/t2_lin2022/t2_lin2022_nine_measures.py`, each with its captured output. No other file changed. The manuscript and the dated check records are in the author's project repository, which is not part of this supplement.
