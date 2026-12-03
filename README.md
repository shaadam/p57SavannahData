# Supplement: From Habitat Preference to Landscape Art (p57)

Version v1.1, 2026-12-03. It matches the manuscript text `p57_preprint-draft.md` at commit `515df35` of the author's project repository.

Supplement to Shavit, A. Y., "From Habitat Preference to Landscape Art: The Identification Limits of a Savannah Feature Rule" (preprint). It holds the code behind the numbers and exhaustive checks the paper prints, with captured output. It holds no figures, figure scripts or third-party data. The study uses no empirical dataset. Licence: MIT (see LICENSE).

## What each file checks

All files are in `analysis/`. Each `.py` or `.wl` file has its captured output in the `.out.txt` file of the same name.

| File | What it checks | Manuscript place |
|---|---|---|
| `p57_sanity_recompute.py` | Interval classification of the picture rule on set cases and 20,000 random cases. The ground and grass example (60% of a 5% ground patch is 3% of the picture). The collection example (prevalence from 1/6 to 1/2) and the two-collection difference bounds. A label fixed by its features is constant at fixed features. | Section 3; Propositions 1, 3 and 4; the example in Figure 3 |
| `p57_16-13_recompute.py` | The 11 by 11 one-pixel bridge (patches of 55 and 111 pixels out of 121). The two readings of the openness ratio. The grass bound `A >= g0*o0` on every integer area up to 9 pixels. The collection bounds. The absorbed label coefficient. The coupled-measurement example, where the joint set settles the grass ratio and a coordinate box does not. | Section 3; Propositions 1 to 4; Figure 2 numbers |
| `p57_prop2_family_check_2026-10-26.py` | The one-pixel family on grids of odd width 2k+1, for k = 1, 2, 3, 5 and 10. The script places the barrier in the central column, which is the paper's central-row barrier turned a quarter turn. | Proposition 2 |
| `p57_G01X_cycles_check_2026-10-26.py` | Lines C12a to C12d: the diagonal-barrier family, the largest one-pixel jump on every 3x3, 3x4 and 4x4 mask, and the comparison with the central-row family. Line C19: pixel edits that move the largest patch by at most one pixel. Line C14: which prevalence values and endpoints are attainable. Line C16: the grass floor. Line C17: the coupled-interval projections on 300 random boxes and two worked cases. Line C18: the openness ratio falls as hidden area grows. | Appendix A.1 to A.4; Proposition 2 |
| `p57_prop4_iff_check_2026-10-26.py` | The endpoint condition for the difference between two collections, necessary and sufficient, on 264,350 feasible sets, with a case where each collection reaches its extremes and the difference does not. | Proposition 4; Appendix A.3 |
| `p57_A1_pixel-units_check_2026-11-21.py` | The one-pixel bound 3/4 + 1/(4F), with F counted in pixels, on every mask and single-pixel change on every rectangular grid of at most 16 pixels (one orientation of each shape). | Appendix A.1 |
| `p57_G01X_cycles_C16C17_2026-10-26.wl` | A second route in Wolfram Language (quantifier elimination, no shared code with the Python files) for the interval statements. | Appendix A.2 and A.4 |

The Python file `p57_G01X_cycles_check_2026-10-26.py` also prints lines C13 and C15. The paper makes no claim from those two lines.

## Run

The six Python files need Python 3 with numpy, scipy and sympy. From this folder:

    ./run-all.sh

The script runs the six Python files and compares each output byte for byte with its `.out.txt`. It prints `match` per file and exits 0 only if all six match. Set `PYTHON=/path/to/python3` to choose the interpreter. Each file includes negative controls (deliberately wrong claims that the check must reject), and their results are part of the printed output.

The Wolfram file needs Mathematica or Wolfram Engine, and `run-all.sh` does not run it:

    wolframscript -file analysis/p57_G01X_cycles_C16C17_2026-10-26.wl

Each of its three lines should read `True` for the claim and `False` for the control.

The captured output reproduces with Python 3.8.8 from Anaconda (x86_64), numpy 1.20.1, scipy 1.6.2 and sympy 1.8. A cold run (from a fresh copy of the repository) took 62 seconds on a laptop on 2026-11-29. It took 366 seconds on the same laptop on 2026-12-03, while many other jobs were running. The Python files are the same on both dates.

cold-run: 6 min at most (366 s measured from a fresh clone on a heavily loaded laptop, 2026-12-03; 62 s on 2026-11-29)

## Provenance

The code files and the captured Python outputs are unchanged since release v1.0. Version v1.1 adds the captured output of the Wolfram file (run 2026-12-03) and rewrites this README. Some code comments use the author's internal labels for review rounds. The manuscript and the dated check records are in the author's project repository, which is not part of this supplement.
