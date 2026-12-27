#!/usr/bin/env python
"""maxwell_check.py GENDF T [--mat 125] [--mt 222] [--tol 1e-3] [--floor 1e-3]: known-answer test of a thermal
scattering matrix on a GROUPR output tape (ASCII GENDF). Pure Python (no numpy), for the NJOY test suite.

GROUPR must have weighted the groups with the Maxwellian at T itself (iwt=1, E exp(-E/kT)). Hydrogen in water with
no absorption must then settle to that Maxwellian: the null vector phi of the closed P0 balance
    sum_g' S(g'->g) phi_g' = (sum_g' S(g->g')) phi_g
over the thermal block (the lowest group up to the highest group with MF6/MT data that receives upscatter) must equal
the group-integrated Maxwellian M_g. PASS if |phi_g/M_g - 1| <= tol in every group with M_g >= floor x max M_g.

GENDF MF6 per source group: a LIST with C1 = T, L1 = NG2 (the flux, then destinations IG2LO, IG2LO+1, ...),
L2 = IG2LO, N1 = NL x NZ x NG2 values in order (position, sigma0, Legendre order), N2 = IG. The transfer entries
are group averages already. Exit status 0 on PASS, 1 on FAIL."""

import argparse
import math

KB = 8.617333262e-5


def fnum(s):
    s = s.strip()
    if not s:
        return 0.0
    for i in range(1, len(s)):
        if s[i] in "+-" and s[i - 1] not in "eE":
            return float(s[:i] + "e" + s[i:])
    return float(s)


def fields(ln):
    return [ln[11 * k : 11 * k + 11] for k in range(6)]


def read(path, mat, mt, T):
    with open(path) as fh:
        lines = [ln for ln in fh if ln[66:70] == f"{mat:4d}"]
    head = [ln for ln in lines if ln[70:75] == " 1451"]
    nz, ntw = int(head[0][33:44]), int(head[0][55:66])  # HEAD: ZA AWR 0 NZ -1 NTW
    ngn = int(head[1][22:33])  # LIST: TEMPIN 0 NGN NGG NW 0
    vals = [fnum(x) for ln in head[2:] for x in fields(ln)]
    edges = vals[ntw + nz : ntw + nz + ngn + 1]  # ascending
    sec = [ln for ln in lines if ln[70:72] == " 6" and int(ln[72:75]) == mt]
    S = [[0.0] * ngn for _ in range(ngn)]  # S[from][to], group 1 = lowest energy
    i = 1
    while i < len(sec):
        f = fields(sec[i])
        t, ng2, ig2lo, nw, ig = fnum(f[0]), int(f[2]), int(f[3]), int(f[4]), int(f[5])
        i += 1
        v = []
        while len(v) < nw:
            v += [fnum(x) for x in fields(sec[i])]
            i += 1
        if abs(t - T) > 1e-3 or ig == 0:
            continue
        nl = nw // (nz * ng2)
        for p in range(1, ng2):
            S[ig - 1][ig2lo - 2 + p] = v[(p * nz) * nl]  # position p, first sigma0, P0
    return edges, S


def solve(A, b):
    """Gaussian elimination with partial pivoting."""
    n = len(b)
    A = [row[:] + [b[k]] for k, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (A[r][n] - sum(A[r][k] * x[k] for k in range(r + 1, n))) / A[r][r]
    return x


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("gendf")
    ap.add_argument("T", type=float)
    ap.add_argument("--mat", type=int, default=125)
    ap.add_argument("--mt", type=int, default=222)
    ap.add_argument("--tol", type=float, default=1e-3)
    ap.add_argument("--floor", type=float, default=1e-3)
    a = ap.parse_args()
    E, S = read(a.gendf, a.mat, a.mt, a.T)
    G = len(S)
    rows = [sum(r) for r in S]
    gup = max(gp for g in range(G) for gp in range(g + 1, G) if S[g][gp] > 0)
    gup = min(gup, max(g for g in range(G) if rows[g] > 0))
    kt = KB * a.T

    def F(e):
        return -kt * math.exp(-e / kt) * (e + kt)

    M = [F(E[g + 1]) - F(E[g]) for g in range(gup + 1)]
    n = max(g for g in range(gup + 1) if M[g] >= 1e-60 * max(M)) + 1  # drop groups where M underflows
    M = [m / sum(M[:n]) for m in M[:n]]
    B = [r[:n] for r in S[:n]]
    out = [sum(r) for r in B]
    # unknowns y = phi/M; balance rows sum_g' B[g'][g] M[g'] y[g'] - out[g] M[g] y[g] = 0; last row: sum M y = 1
    A = [[B[gp][g] * M[gp] - (out[g] * M[g] if gp == g else 0.0) for gp in range(n)] for g in range(n)]
    A[-1] = M[:]
    y = solve(A, [0.0] * (n - 1) + [1.0])
    real = [g for g in range(n) if M[g] >= a.floor * max(M)]
    norm = sum(M[g] * y[g] for g in real) / sum(M[g] for g in real)
    dev = {g: y[g] / norm - 1 for g in real}
    worst = max(abs(d) for d in dev.values())
    ok = worst <= a.tol
    print(f"T {a.T} K: block groups 1-{n} (to {E[n]:.4g} eV); test groups {real[0] + 1}-{real[-1] + 1} "
          f"({E[real[0]]:.3g}-{E[real[-1] + 1]:.3g} eV); worst |phi/M - 1| {worst:.5f} -> "
          f"{'PASS' if ok else 'FAIL'} (tol {a.tol:g})")  # fmt: skip
    for g in real:
        print(f"  {math.sqrt(E[g] * E[g + 1]):10.5f} {100 * math.log1p(dev[g]):+8.3f}")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
