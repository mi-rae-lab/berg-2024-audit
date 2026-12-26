#!/usr/bin/env bash
# Run from the repository root. All temporary files are outside the proof project.
set -euo pipefail
cd formal
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
test "$(lean --version | cut -d' ' -f3 | tr -d ',')" = '4.36.0'
if grep -Enw 'sorry|admit|axiom|unsafe|native_decide|sorryAx|implemented_by|run_tac' Audit.lean Check.lean; then
  exit 1
fi
awk '/^theorem /{print $2}' Audit.lean > "$scratch/names"
test "$(sort -u "$scratch/names" | wc -l)" -eq 38
test "$(wc -l < "$scratch/names")" -eq 38
{ echo 'import Audit'; sed 's/^/#print axioms Audit./' "$scratch/names"; } | cmp - Check.lean
lake build > "$scratch/build" 2>&1 || { cat "$scratch/build" >&2; exit 1; }
lake env lean Check.lean > "$scratch/report"
awk '{print "\047Audit." $1 "\047 depends on axioms: [propext, Classical.choice, Quot.sound]"}' \
  "$scratch/names" | cmp - "$scratch/report"
cat "$scratch/report"
cat > "$scratch/Control.lean" <<'LEAN'
import Audit
example : 0.05 < Audit.tail11 Audit.bkb := by linarith [Audit.bkbTail.1]
LEAN
lake env lean "$scratch/Control.lean"
sed 's/0.05 < Audit.tail11 Audit.bkb/Audit.tail11 Audit.bkb < 0.05/' \
  "$scratch/Control.lean" > "$scratch/False.lean"
if lake env lean "$scratch/False.lean" > "$scratch/failure" 2>&1; then
  echo 'False tail comparison unexpectedly accepted.' >&2
  exit 1
fi
grep -q 'linarith failed' "$scratch/failure" || { cat "$scratch/failure" >&2; exit 1; }
echo '38 Lean declarations checked. Positive control passed. Reversed BKB-SIN tail inequality rejected.'
