# Test 89: THERMR incident-energy subdivision against a known answer

Hydrogen bound in water (ENDF/B-VIII.0 beta6 `tsl-HinH2O`), at 600 K and with no absorption, must settle to a
Maxwellian at 600 K. GROUPR condenses THERMR's incoherent-inelastic kernel (MT222, emax 4 eV) on 100 log groups from
1e-5 to 4 eV, with the 600 K Maxwellian itself as weight (iwt=1). The P0 group matrix must therefore satisfy detailed
balance, and the null vector of its closed balance must equal the group-integrated Maxwellian. `maxwell_check.py`
(pure Python) solves for it from the GENDF tape and passes if every group holding at least 1e-3 of the peak is
within 1e-3.

`check.py` runs NJOY twice:

| run | THERMR incident grid | worst deviation (2026-12-27) | must |
|---|---|---|---|
| `run-nesub8` | `NJOY_THERMR_NESUB=8`: 849 incident energies | 0.093% | pass |
| `run-default` | calcem's fixed grid (118 points to 10 eV) | 1.50% | fail |

Cause of the default failure: GROUPR (`getaed`) interpolates the kernel between THERMR's incident energies at
fixed energy transfer. On the fixed grid, spaced 8 to 15% at 3 meV to 0.6 eV, that interpolation breaks detailed
balance. The error falls with the spacing at about order 1.6. The pointwise THERMR kernel passes the same
detailed-balance check at its 1e-3 tolerance. ACER output has the same grid, and the sampling rule of a Monte Carlo
code that reads it then breaks detailed balance too.

The default output is unchanged by the patch: with the variable unset, the outputs of a full PyNjoy DRAGLIB build
are identical apart from the title lines.
