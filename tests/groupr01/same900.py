"""same900.py [TWO ONE]: the 900 K material of TWO (GROUPR at 293.6 and 900 K) must equal ONE (GROUPR at 900 K alone).

Default: the reference tapes, which Testgroupr01 compares with the tapes of the run.
"""

import sys


def materials(path):
    """Data lines (columns 1-75) of each temperature's material, split at the MEND records."""
    mats, cur = [], []
    with open(path) as f:
        next(f)  # tape id
        for line in f:
            if line[66:70].strip() in ("0", "-1"):  # MEND / TEND
                if cur:
                    mats.append(cur)
                cur = []
                continue
            if line[70:72].strip() == "1" and line[72:75].strip() == "451":
                continue  # header: title and run date differ
            cur.append(line[:75])
    return mats


two, one = (materials(p) for p in (sys.argv[1:3] or ["referenceTape24", "referenceTape25"]))
ok = len(two) == 2 and len(one) == 1 and two[1] == one[0]
print("900 K data identical" if ok else f"900 K data differ ({len(two)} and {len(one)} materials)")
sys.exit(0 if ok else 1)
