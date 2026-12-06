#!/usr/bin/env python3
"""Honest harness: run main.py over the practice cases and score with the real checker.

The score is NOT re-implemented here. Every case is graded by make.fun's own
checker:

    node examples/reference/checker/pack/main.ts <in> <reference> <out>

and its "score X.XXXX, bar Y" line is parsed. Exits 1 if any case fails.

    python3 evaluate.py            # all practice cases
    python3 evaluate.py p07 p08    # a subset
"""

import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
INPUTS = os.path.join(ROOT, "examples", "input")
REFS = os.path.join(ROOT, "examples", "reference")
CHECKER = os.path.join(ROOT, "examples", "reference", "checker", "pack", "main.ts")
LINE = re.compile(r"score\s+([0-9.]+),\s*bar\s+([0-9.]+)")


def cases():
    names = sorted(f[:-3] for f in os.listdir(INPUTS) if f.endswith(".in"))
    return names


def run_one(case, workdir):
    """Run main.py on one case through the MAKEFUN_* dirs, then check it."""
    inp = os.path.join(workdir, "input")
    out = os.path.join(workdir, "output")
    os.makedirs(inp, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    src = os.path.join(INPUTS, case + ".in")
    with open(src, "rb") as fh:
        data = fh.read()
    with open(os.path.join(inp, case + ".in"), "wb") as fh:
        fh.write(data)

    env = dict(os.environ, MAKEFUN_INPUT_DIR=inp, MAKEFUN_OUTPUT_DIR=out)
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "main.py"), case],
        env=env, capture_output=True, text=True, timeout=30,
    )
    if proc.returncode != 0:
        return None, f"main.py exited {proc.returncode}: {proc.stderr.strip()[:300]}"

    ans = os.path.join(out, case + ".out")
    if not os.path.exists(ans):
        return None, "main.py wrote no output file"

    chk = subprocess.run(
        ["node", CHECKER, src, os.path.join(REFS, case + ".out"), ans],
        capture_output=True, text=True, timeout=30,
    )
    m = LINE.search(chk.stdout)
    if not m:
        return None, f"checker said: {(chk.stdout + chk.stderr).strip()[:300]}"
    return (float(m.group(1)), float(m.group(2)), chk.returncode == 0), None


def main(argv):
    want = argv[1:] or cases()
    rows = []
    failed = 0
    print(f"{'case':6}{'score':>8}{'bar':>6}  result")
    with tempfile.TemporaryDirectory() as tmp:
        for case in want:
            parsed, err = run_one(case, tmp)
            if err:
                print(f"{case:6}{'-':>8}{'-':>6}  ERROR: {err}")
                failed += 1
                rows.append((case, 0.0, 0.0, False))
                continue
            score, bar, ok = parsed
            rows.append((case, score, bar, ok))
            if not ok:
                failed += 1
            print(f"{case:6}{score:8.4f}{bar:6.2f}  {'PASS' if ok else 'fail'}")

    n = len(rows)
    passed = sum(1 for r in rows if r[3])
    mean = sum(r[1] for r in rows) / n if n else 0.0
    print(f"\n{passed}/{n} passed, mean score {mean:.4f}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
