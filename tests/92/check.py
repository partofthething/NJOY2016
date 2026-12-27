#!/usr/bin/env python
"""Test 92: THERMR's incident-energy subdivision (NJOY_THERMR_NESUB) against a known answer.

H bound in H2O at 600 K with no absorption must settle to a Maxwellian at 600 K. GROUPR condenses the THERMR
kernel with the Maxwellian itself as weight (iwt=1) on 100 log groups 1e-5 to 4 eV, so the group matrix must satisfy
detailed balance, and the null vector of its closed balance must equal the group-integrated Maxwellian
(maxwell_check.py). Run 1: NJOY_THERMR_NESUB=8 must PASS within 1e-3 in every group holding 1e-3 of the peak.
Run 2: the default grid must FAIL the same test (about 1% off at a few meV), which shows the test can see the fault.
"""

import os
import shutil
import subprocess
import sys

njoy = os.path.abspath(os.path.join("..", "..", "njoy"))
check = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maxwell_check.py")


def run(tag, nesub):
    d = f"run-{tag}"
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for t in ("tape20", "tape24"):
        shutil.copy(t, d)
    env = dict(os.environ)
    env.pop("NJOY_THERMR_NESUB", None)
    if nesub:
        env["NJOY_THERMR_NESUB"] = str(nesub)
    with open("input") as i, open(os.path.join(d, "output"), "w") as o:
        rc = subprocess.call([njoy], stdin=i, stdout=o, stderr=subprocess.STDOUT, cwd=d, env=env)
    if rc != 0:
        sys.exit(f"njoy failed ({tag}, rc {rc})")
    r = subprocess.run([sys.executable, check, os.path.join(d, "tape28"), "600", "--mat", "125"],
                       check=False, capture_output=True, text=True)  # fmt: skip
    print(f"--- {tag}: " + (r.stdout.splitlines()[0] if r.stdout else r.stderr))
    return r.returncode == 0


ok = run("nesub8", 8) and not run("default", 0)
print("Test 92", "passed" if ok else "FAILED")
sys.exit(0 if ok else 1)
