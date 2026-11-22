# Supplement: From Habitat Preference to Landscape Art (p57)

Supplement to Shavit, A. Y., "From Habitat Preference to Landscape Art: The Identification Limits of a Savannah Feature Rule" (preprint). It holds the code behind the numbers and exhaustive checks the paper prints, with each script's captured output. Nothing else: no figures, no figure scripts, no third-party data. The study uses no empirical dataset. Licence: MIT (see LICENSE).

## Contents
- `analysis/p57_sanity_recompute.py`: the classifier assertions, the Proposition 3 example (G = 3/5, A = 3/100) and the Proposition 4 example ([1/6, 1/2]).
- `analysis/p57_16-13_recompute.py`: the 11x11 one-pixel bridge (55 and 111 of 121), monotonicity of the visible ratio, exhaustive Proposition 3 sufficiency, and the Proposition 4 difference bounds.
- `analysis/p57_prop2_family_check_2026-10-26.py`: the general one-pixel family for Proposition 2 (grids of odd width 2k+1).
- `analysis/p57_G01X_cycles_check_2026-10-26.py`: the Appendix A exhaustive-mask checks (all masks on 3x3, 3x4, 4x4 grids), the sharp 3/4 diagonal jump, the coupled-interval projections.
- `analysis/p57_prop4_iff_check_2026-10-26.py`: the Proposition 4 two-frame endpoint condition, necessary and sufficient, exhaustive over 264,350 feasible sets.
- `analysis/p57_A1_pixel-units_check_2026-11-21.py`: the Appendix A.1 one-pixel bound 3/4 + 1/(4F) with F counted in pixels, exhaustive over every mask and single-pixel flip on every grid of at most 16 pixels. Its negative control (F in calibrated units, pixel area 100) must fail on the 1x1 grid, and does.
- `analysis/*.out.txt`: captured output of each script.
- `analysis/p57_G01X_cycles_C16C17_2026-10-26.wl`: Wolfram Language source for the coupled-interval projection claims. Needs Mathematica; not run by `run-all.sh`, and has no captured output.

## Run
Needs Python 3 with numpy, scipy and sympy. From this folder:

    ./run-all.sh

It runs the six Python scripts and compares each output byte for byte with its `.out.txt`; it prints `match` per script and exits 0 only if all six match. Set `PYTHON=/path/to/python3` to choose the interpreter. Cold run from a fresh copy: 55 seconds on a laptop (Python 3 from Anaconda, 2026-11-21). Each script carries negative controls that must fire; the controls are part of the printed output.

cold-run: 1 min (55 s measured from a fresh copy, 2026-11-21)

## Provenance
Every file is copied unchanged from the project repository `shaadam/p57Savannah`: the scripts and outputs from its `checks/` folder (branch `claude/p57-release-repair-2026-11-21`), the licence from its earlier deposit folder `p57_deposit/`. The manuscript text this supplement backs is `p57_preprint-draft.md` on that branch. The check records that interpret each output (with dates, controls and verdicts) are in that repository's `methods-evidence.md`.
