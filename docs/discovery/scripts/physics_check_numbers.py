"""Numeric checks for docs/discovery/05_physics_check.md (discovery scratch, not product code).

Run:  python3 -I docs/discovery/scripts/physics_check_numbers.py

Sources (all opened 2026-11-14):
  [TM]   NASA/TM-20210011385, BASS-II Summary Report, Sec. 6.1 (Olson): a = (3/2)(U/r)(r/r0)^0.5,
         r0 = 0.318 cm; boundary fit Eq. (6.1): X_O2 = 6 exp(-0.5 a) + 0.0167 a + 13.4  [vol%, a in 1/s].
  [M17]  Marcum, Ferkul, Olson, ICES-2017-370 (NTRS 20170006615): a_o = (3U/2r) * B * (r/r0)^0.5;
         empirical linear superposition a_total = a_o + a_b with a_b = 80 1/s at 1 g;
         Eq. 5: a_b = K sqrt(g/r), K = 1.44 (g = 981 cm/s2, r0 = 0.318 cm).
  [OT00] Olson & T'ien, Combust. Flame 121 (2000) (NTRS 20000004509): a_b = [((rho_e - rho*)/rho_e)(g/R)]^0.5;
         mixed a = a_F (1 + a_b^2/a_F^2)^0.5 (quadrature, citing Foutch & T'ien 1987);
         R = 2.5 cm -> 16.2 1/s, R = 200 cm -> 1.8 1/s  (used here to back out the density ratio).
  [I25]  Urban et al., ICES-2025-392 (NTRS 20250002114), Table 2: dO2 = (95% one-tailed slope) x 35 cm/s.
  [PSI]  PSI-25 Experimental table BASS-II (CSV in data/raw/psi_experimental_tables).
"""
import csv
import math
import os

G0 = 981.0      # cm/s^2  [M17]
R0 = 0.318      # cm, base rod radius  [TM], [M17]
RADII = {'1/4" (r=0.318 cm)': 0.318, '3/8" (r=0.476 cm)': 0.476, '1/2" (r=0.635 cm)': 0.635}  # [TM 6.1.3]
GLEVELS = {"1 g": 1.0, "Mars 0.38 g": 0.38, "Moon 0.16 g": 0.16}

# --- K candidates -----------------------------------------------------------------------------
K_CAL = 1.44                                  # [M17] calibrated so that 1 g blowoff aligns with BASS-II
RHO_RATIO_OT = 16.2**2 * 2.5 / 980.0          # [OT00] back-out: a_b^2 R / g at R = 2.5 cm, g = 980
K_DENS = math.sqrt(RHO_RATIO_OT)              # a-priori density-ratio form, no calibration to BASS-II
K_CANDIDATES = {"K=1.44 (Marcum 2017, calibrated)": K_CAL,
                f"K={K_DENS:.2f} (Olson-T'ien 2000 density ratio, a priori)": K_DENS}


def a_forced_norm(U, r):
    """[TM]/[M17] normalized forced stretch, 1/s (blockage B ~ 1 in the 7.6 cm BASS-II duct for small rods)."""
    return 1.5 * U / r * math.sqrt(r / R0)


def a_b_phys(g_frac, r, K):
    """[M17] Eq. 5 / [OT00]: physical buoyant stretch at the rod tip, 1/s."""
    return K * math.sqrt(g_frac * G0 / r)


def a_b_norm(g_frac, r, K):
    """Buoyant stretch expressed on the TM's normalized axis: a_b,phys * (r/r0)^0.5 = K sqrt(g/r0) (r-independent)."""
    return a_b_phys(g_frac, r, K) * math.sqrt(r / R0)


def u_equiv(g_frac, r, K):
    """Forced velocity giving the same physical stretch: U = (2/3) a_b r, cm/s."""
    return 2.0 / 3.0 * a_b_phys(g_frac, r, K) * r


def x_bass(a):
    """[TM] Eq. (6.1), vol% O2, a = normalized stretch 1/s. Valid only over the BASS-II range (concurrent PMMA rods, ~1 atm)."""
    return 6.0 * math.exp(-0.5 * a) + 0.0167 * a + 13.4


def combine(a_f, a_b, rule):
    if rule == "linear (Marcum 2017)":
        return a_f + a_b
    if rule == "quadrature (Foutch-T'ien / Olson-T'ien)":
        return math.sqrt(a_f**2 + a_b**2)
    raise ValueError(rule)


def section(t):
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


def main():
    section("A. Consistency checks of published numbers")
    print(f"[M17] K from a_b=80 at r0: 80/sqrt(981/0.318) = {80/math.sqrt(G0/R0):.3f}  (paper: 1.44)")
    print(f"[M17] U equivalent of a_b=80 at r0: (2/3)*80*0.318 = {2/3*80*R0:.1f} cm/s (paper: 17 cm/s)")
    print(f"[OT00] density ratio backed out of R=2.5 cm -> 16.2 1/s: {RHO_RATIO_OT:.3f}; "
          f"check R=200 cm: {math.sqrt(RHO_RATIO_OT*980/200):.2f} 1/s (paper: 1.8)")
    print(f"[OT00] implied T* for rho ratio {RHO_RATIO_OT:.3f}, T_inf=300 K: {300/(1-RHO_RATIO_OT):.0f} K")
    print(f"=> K_dens = {K_DENS:.3f}; note K_cal = 1.44 > 1 cannot be a pure sqrt(density ratio) (<= 1).")
    for name, s95, cf in [("PMMA", 0.00056, 1.9), ("Polycarbonate", 0.00065, 2.3), ("Nomex Velcro", 0.000090, 0.32),
                          ("P213", 0.00040, 1.4), ("Beefy-T flaming", 0.00023, 0.82), ("Beefy-T smolder", 0.00050, 1.8)]:
        print(f"[I25] {name:16s} 95% slope x 35 cm/s = {100*s95*35:5.2f} pts   (Table 2: {cf})")
    print(f"[TM] Eq 6.1 minimum: " + ", ".join(f"a={a}: {x_bass(a):.2f}%" for a in (4, 6, 8, 10, 12, 16)))

    section("B. Buoyant stretch for BASS-II rod sizes (Q2)")
    print(f"{'rod':20s} {'g':12s} {'K':>5s} {'a_b phys':>9s} {'a_b norm':>9s} {'U_equiv':>8s} {'X(Eq6.1)':>9s}")
    for rl, r in RADII.items():
        for gl, gf in GLEVELS.items():
            for kl, K in K_CANDIDATES.items():
                ab = a_b_norm(gf, r, K)
                print(f"{rl:20s} {gl:12s} {K:5.2f} {a_b_phys(gf, r, K):9.1f} {ab:9.1f} {u_equiv(gf, r, K):8.1f} {x_bass(ab):9.2f}")
    print("units: a in 1/s, U_equiv in cm/s, X in vol% O2. X is a MODEL READ-OUT of the µg map at a=a_b (quiescent,"
          " buoyancy-only), assuming buoyant stretch == forced stretch (A3). Not a measurement.")

    section("C. Gravity level at which pure buoyant stretch sits at the BASS-II minimum (a = 8-12 1/s)")
    for kl, K in K_CANDIDATES.items():
        lo, hi = (8 / K) ** 2 * R0, (12 / K) ** 2 * R0
        print(f"{kl:55s}: g = {lo:5.1f}-{hi:5.1f} cm/s^2 = {lo/G0:.3f}-{hi/G0:.3f} g")

    section("D. Zero-stretch extrapolation sensitivity to K (Q4)")
    # Implied 1 g line in a_o (forced, normalized) from M17's alignment: X_1g(a_o) = 13.4 + 0.0167 (a_o + 80)
    for kl, K in K_CANDIDATES.items():
        shift = K * math.sqrt(G0 / R0)
        x0 = 13.4 + 0.0167 * (80.0 - shift)
        print(f"{kl:55s}: shift {shift:5.1f} 1/s -> zero-stretch estimate {x0:.2f}% O2 "
              f"(BASS-II min 13.5% [TM]; lowest final O2 with flame 13.6% [TM])")

    section("E. Sensitivity of ICES-2025-392 factors to the assumed 1 g buoyant velocity (Q3)")
    for name, s95 in [("PMMA", 0.00056), ("Polycarbonate", 0.00065), ("Nomex Velcro", 0.000090), ("P213", 0.00040)]:
        vals = {U: 100 * s95 * U for U in (17, 20, 35)}
        print(f"{name:14s} " + "  ".join(f"U_b={U} cm/s: {v:4.2f} pts" for U, v in vals.items()))
    print("17 cm/s = M17 rod-tip equivalent; 20 cm/s = Hirano 1974 base-of-flame (used in TM 6.1.5); 35 cm/s = Takahashi (I25).")

    section("F. Ventilated partial-g read-out, 1/4\" rod, forced flow concurrent with buoyancy (combination-rule spread)")
    rules = ["linear (Marcum 2017)", "quadrature (Foutch-T'ien / Olson-T'ien)"]
    print(f"{'g':12s} {'U cm/s':>7s} " + " ".join(f"{r[:9]+'/'+k[:6]:>18s}" for r in rules for k in K_CANDIDATES))
    for gl, gf in [("Moon 0.16 g", 0.16), ("Mars 0.38 g", 0.38)]:
        for U in (0, 2, 5, 10, 20):
            row = []
            for rule in rules:
                for kl, K in K_CANDIDATES.items():
                    a = combine(a_forced_norm(U, R0), a_b_norm(gf, R0, K), rule)
                    row.append(f"{x_bass(a):18.2f}")
            print(f"{gl:12s} {U:7d} " + " ".join(row))
    print("Spread across columns = model-choice band. All values are read-outs of the µg Eq. 6.1 fit, not data.")

    section("G. BASS-II O2 drawdown and stoichiometric consistency (Q5) [PSI]")
    here = os.path.dirname(os.path.abspath(__file__))
    f = os.path.join(here, "..", "..", "..", "data", "raw", "psi_experimental_tables", "PSI-25_Experimental table_BASS-II.csv")
    rows = list(csv.reader(open(f, encoding="utf-8-sig")))
    bad, good = [], []
    for r in rows[1:]:
        tid = r[1].strip()
        try:
            x0, x1 = float(r[11]), float(r[12])
        except ValueError:
            bad.append((tid, r[11], r[12], "non-numeric")); continue
        d = x0 - x1
        if d < -0.3 or d > 4.0 or x1 < 10 or x1 > 25:  # M5 (2-sided slab, 3.2 pts) is plausible
            bad.append((tid, r[11], r[12], "implausible")); continue
        try:
            dco2 = float(r[14]) - float(r[13])
        except ValueError:
            dco2 = None
        good.append((tid, r[0], x0, x1, d, dco2))
    print("Invalid O2 cells (exclude, flag):", bad)
    for pi in sorted(set(g[1] for g in good)):
        ds = sorted(g[4] for g in good if g[1] == pi)
        print(f"{pi:16s} n={len(ds):2d}  drawdown median {ds[len(ds)//2]:.2f}  max {ds[-1]:.2f} pts")
    print("Concurrent-rod (Olson) tests, PMMA stoichiometry C5H8O2 + 6 O2 -> 5 CO2 + 4 H2O => dCO2/dO2 ~ 0.83:")
    for g in good:
        if g[1] == "Olson" and g[4] >= 0.4 and g[5] is not None:
            print(f"  {g[0]:5s} O2 {g[2]:.1f}->{g[3]:.1f} (d={g[4]:.1f})  dCO2={g[5]:.2f}  ratio={g[5]/g[4]:.2f}")


if __name__ == "__main__":
    main()
