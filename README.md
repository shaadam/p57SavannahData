# Supplement: From Habitat Preference to Landscape Art (p57)

Version v1.3, 2026-12-12. It matches the preprint text dated 2026-12-11.

Supplement to Shavit, A. Y., "From Habitat Preference to Landscape Art: The Identification Limits of a Savannah Feature Rule" (preprint). It holds the code behind the numbers and exhaustive checks the paper prints, with captured output. It holds no figures, figure scripts or third-party data. The study uses no empirical dataset. Licence: MIT (see LICENSE).

## What each file checks

All files are in `analysis/`. Each `.py` or `.wl` file has its captured output in the `.out.txt` file of the same name.

| File | What it checks | Manuscript place |
|---|---|---|
| `p57_sanity_recompute.py` | Interval classification of the picture rule on set cases and 20,000 random cases. The ground and grass example (60% of a 5% ground patch is 3% of the picture). The collection example (prevalence from 1/6 to 1/2) and the two-collection difference bounds. A label fixed by its features is constant at fixed features. | Section 3; Propositions 1, 3 and 4; the example in Figure 3 |
| `p57_worked_examples_recompute.py` | The 11 by 11 one-pixel bridge (patches of 55 and 111 pixels out of 121). The two readings of the openness ratio. The grass bound `A >= g0*o0` on every integer area up to 9 pixels. The collection bounds. The absorbed label coefficient. A coupled-measurement example, where the joint set settles the grass ratio and a coordinate box does not. | Section 3; Propositions 1 to 4; Figure 2 numbers |
| `p57_prop2_family_check_2026-10-26.py` | The one-pixel family on grids of odd width 2k+1, for k = 1, 2, 3, 5 and 10. The script places the barrier in the central column, which is the paper's central-row barrier turned a quarter turn. | Proposition 2 |
| `p57_appendix_checks_2026-10-26.py` | Lines C12a to C12d: the diagonal-barrier family, the largest one-pixel jump on every 3x3, 3x4 and 4x4 mask, and the comparison with the central-row family. Line C19: pixel edits that move the largest patch by at most one pixel. Line C14: which prevalence values and endpoints are attainable. Line C16: the grass floor. Line C17: the coupled-interval projections on 300 random boxes and two worked cases; the second worked case is the Section 3 witness (`G` from 0.4 to 0.6, `q = 0.5`, `A = 0.3` leaves only `G = 0.6`), asserted inside the line. Line C18: the openness ratio falls as hidden area grows. | Appendix A.1 to A.4; Proposition 2; Section 3 |
| `p57_prop4_iff_check_2026-10-26.py` | The endpoint condition for the difference between two collections, necessary and sufficient. It takes every nonempty set of joint completions as the feasible set, 264,350 sets in all, for two collections with at most two unresolved units each and four settings of the definite counts. It also prints a case where each collection reaches its extremes and the difference does not. | Proposition 4; Appendix A.3 |
| `p57_A1_pixel-units_check_2026-11-21.py` | The one-pixel bound 3/4 + 1/(4F), with F counted in pixels, on every mask and single-pixel change on every rectangular grid of at most 16 pixels (one orientation of each shape). | Appendix A.1 |
| `p57_A1_exact_change_check.py` | The exact one-pixel change `max(0, 1+M-b)` and the whole-pixel bound `1 - ceil((F-1)/4)/F`, on every mask and every added pixel of every rectangular grid of at most 16 pixels (2,449,889 additions). Standard library only. | Appendix A.1 |
| `p57_trees_and_eligibility_check.py` | With three trees, `D` takes only the values 0, 1/3 and 1, and `D >= 0.50` holds exactly when all three crowns stand apart (all 8 touching patterns). Unresolved units that prove ineligible keep the prevalence inside `y/J` to `(y+u)/J` (every integer case with `J` up to 12). Standard library only. | Section 3; Proposition 4 |
| `p57_crown_and_setvalued_check.py` | Crown separation: the values the share of separate crowns `D` can take among two to seven trees (every contact pattern), how one added contact or one added separate tree moves it, and the four-tree example of Section 3 (one touching pair and one separate crown give 1/3; a fourth separate tree gives 1/2). Set-valued masks: the largest open patch, `D` and the grass ratio `G` lie between their values on the confirmed and the possible versions, on every confirmed and possible mask of a 3 by 3 and a 2 by 4 grid, every contact set among four trees and every assignment of allowed states to five pixels; the Figure 2 mask with its central pixel uncertain gives 55/121 to 111/121. Standard library only, exact fractions. | Section 3; Section 5; Appendix A.5 and A.6 |
| `p57_interval_projections_2026-10-26.wl` | A second route in Wolfram Language (quantifier elimination, no shared code with the Python files) for the interval statements of lines C16 and C17. | Appendix A.2 and A.4 |

The Python file `p57_appendix_checks_2026-10-26.py` also prints lines C13 and C15. The paper makes no claim from those two lines.

Three lines of `p57_appendix_checks_2026-10-26.py` draw random cases at a fixed seed: C14 (4,000 random feasible sets), C16 (2,000 random families) and C17 (300 random boxes). The random parts of `p57_sanity_recompute.py` (20,000 random boxes, 200 random feature vectors) and of `p57_worked_examples_recompute.py` (50 random feature pairs for the absorbed label coefficient) also use fixed seeds. Every other check is exhaustive or exact. Changing a seed changes the cases drawn; each line should still read `claim HOLDS; control FIRED`.

## Run

The Python files need Python 3 with numpy, scipy and sympy. From this folder:

    ./run-all.sh

The script runs the nine Python files and compares each output byte for byte with its `.out.txt`. It prints `match` per file and exits 0 only if all nine match. Set `PYTHON=/path/to/python3` to choose the interpreter. Each file includes negative controls (deliberately wrong claims that the check must reject), and their results are part of the printed output.

The Wolfram file needs Mathematica or Wolfram Engine, and `run-all.sh` does not run it:

    wolframscript -file analysis/p57_interval_projections_2026-10-26.wl

Each of its three lines should read `True` for the claim and `False` for the control.

The captured output reproduces with Python 3.8.8 from Anaconda (x86_64), numpy 1.20.1, scipy 1.6.2 and sympy 1.8. A cold run of the nine Python files (from a fresh copy of the repository) took 77 seconds on a laptop on 2026-12-12. The eight files of v1.2 took 76 seconds on 2026-12-04. The six files of v1.1 took 62 seconds on 2026-11-29 and 366 seconds on 2026-12-03, while many other jobs were running.

cold-run: 6 min at most (77 s measured from a fresh copy, 2026-12-12; 76 s for the eight v1.2 files, 2026-12-04; 366 s for the six v1.1 files on a heavily loaded laptop, 2026-12-03)

## Provenance

Version v1.0 held six Python files. Version v1.1 added the captured output of the Wolfram file. Version v1.2 makes four changes. (1) Line C17 tested a fallback case only at the two ends of the ground-share interval, so under some other seeds it read `claim FAILS` although the statement holds; it now tests the case exactly, and its captured output at the deposited seed is unchanged. (2) It adds `p57_A1_exact_change_check.py` and `p57_trees_and_eligibility_check.py` for statements added to the paper after v1.1. (3) It renames two Python files and the Wolfram file to plain names (formerly `p57_16-13_recompute`, `p57_G01X_cycles_check_2026-10-26` and `p57_G01X_cycles_C16C17_2026-10-26`). (4) It removes internal review labels from code comments and two captured output lines; no number changed. Version v1.3 adds `p57_crown_and_setvalued_check.py` for Appendix A.5 and A.6 and the four-tree example of Section 3, statements added to the paper after v1.2; no earlier file or captured output changed. The manuscript and the dated check records are in the author's project repository, which is not part of this supplement.
