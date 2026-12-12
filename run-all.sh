#!/bin/sh
# Runs every check and compares its output with the captured output. Exit 1 on any difference.
cd "$(dirname "$0")/analysis" || exit 1
PY=${PYTHON:-python3}
TMP=$(mktemp "${TMPDIR:-/tmp}/p57run.XXXXXX") || exit 1
rc=0
for f in p57_sanity_recompute p57_worked_examples_recompute p57_prop2_family_check_2026-10-26 p57_appendix_checks_2026-10-26 p57_prop4_iff_check_2026-10-26 p57_A1_pixel-units_check_2026-11-21 p57_A1_exact_change_check p57_trees_and_eligibility_check p57_crown_and_setvalued_check; do
  $PY $f.py > "$TMP" 2>&1 || { echo "FAIL (exit) $f"; rc=1; }
  if cmp -s "$TMP" $f.out.txt; then echo "match $f"; else echo "DIFF $f"; rc=1; fi
done
rm -f "$TMP"
exit $rc
