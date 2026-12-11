"""
Calculations for the review
"Atom-Interferometric Gravity Gradiometry for Rapid Earthquake Detection:
 A Quantitative Review of the Evidence for Prompt Elastogravity Signal Detection"

Run:
    python calculations.py

What it does
    1. Reads every input value from data/inputs.csv (each row names its source).
    2. Applies Equations 1 to 5 of the paper.
    3. Prints every calculated value of Tables 3, 4, 5, A1, A2, A3 and B1,
       Section 4.4 and the scale estimate in Section 5.1.
    4. Compares each value with the number printed in the paper and reports
       how many agree.
    5. Writes the results to results/*.csv (used by figure3.py).

Only the Python standard library is needed for this file.

Symbols (same as in the paper)
    h      gravity-strain noise, an amplitude spectral density, in Hz^-1/2
    Gamma  gravity-gradient noise, an amplitude spectral density, in s^-2 Hz^-1/2
           or in eotvos per root hertz (E/sqrt(Hz)); 1 E = 1e-9 s^-2
    f      frequency, in Hz
    G      gap between an instrument and the reference level, in orders of
           magnitude (G = 1 is a factor of ten)
    sigma  noise of one measurement, or Allan deviation, in E
    tau    averaging time, in s;  t_c  cycle time, in s
    L      baseline (distance between the two atom clouds), in m
    a      differential-acceleration noise, in m s^-2 Hz^-1/2

All spectral densities are one-sided, which is the convention of the
detector-noise model behind the reference level (Shimoda et al., 2020, Eq. 8).
"""
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EOTVOS = 1e-9          # 1 E in s^-2
G_ACC = 9.81           # standard gravity, m s^-2
FREQS = (0.1, 0.05)    # the two frequencies at which the gap is evaluated, Hz


# --------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------
def load_inputs():
    """Return {key: value} from data/inputs.csv. Every row carries its source."""
    with open(os.path.join(HERE, "data", "inputs.csv"), newline="", encoding="utf-8") as fh:
        return {row["key"]: float(row["value"]) for row in csv.DictReader(fh)}


def load_allan():
    """Allan-deviation points read from Fig. 2 of Stray et al. (2022)."""
    with open(os.path.join(HERE, "data", "allan_stray2022.csv"), newline="", encoding="utf-8") as fh:
        return [(float(r["tau_s"]), float(r["allan_deviation_E"])) for r in csv.DictReader(fh)]


# --------------------------------------------------------------------------
# Equations of the paper
# --------------------------------------------------------------------------
def strain_to_gradient(h, f):
    """Equation 1. Gravity strain is the double time integral of the gravity
    gradient, so in the frequency domain Gamma(f) = (2 pi f)^2 h(f).
    Input h in Hz^-1/2, output in E/sqrt(Hz)."""
    return (2 * math.pi * f) ** 2 * h / EOTVOS


def gradient_to_strain(gamma_E, f):
    """Equation 1 rearranged. Input in E/sqrt(Hz), output in Hz^-1/2."""
    return gamma_E * EOTVOS / (2 * math.pi * f) ** 2


def gap(gamma_inst_E, gamma_req_E):
    """Equation 2. G = log10(Gamma_inst / Gamma_req), in orders of magnitude.
    Positive G means the instrument is noisier than the reference level."""
    return math.log10(gamma_inst_E / gamma_req_E)


def from_single_measurement(sigma_shot_E, t_c):
    """Equation 3. White-noise-equivalent gradient noise from the noise of one
    measurement: Gamma = sigma_shot * sqrt(2 t_c).
    Uncorrelated measurements taken every t_c seconds spread their variance
    over the band 0 to 1/(2 t_c), which gives a one-sided density of
    2 sigma^2 t_c."""
    return sigma_shot_E * math.sqrt(2 * t_c)


def from_allan_deviation(sigma_tau_E, tau):
    """Equation 4. White-noise-equivalent gradient noise from an Allan
    deviation: Gamma = sigma(tau) * sqrt(2 tau).
    For white noise with one-sided density S, sigma^2(tau) = S / (2 tau)
    (De Marchi et al., 2023)."""
    return sigma_tau_E * math.sqrt(2 * tau)


def differential_acceleration(gamma_E, baseline_m):
    """Equation 5. a = Gamma * L, in m s^-2 Hz^-1/2."""
    return gamma_E * EOTVOS * baseline_m


# --------------------------------------------------------------------------
# Comparison with the numbers printed in the paper
# --------------------------------------------------------------------------
CHECKS = []


def check(label, calculated, printed, decimals=None, sig=None):
    """Compare a calculated value with the value printed in the paper.
    'decimals' = number of decimal places printed (for gaps);
    'sig' = number of significant figures printed (for other values)."""
    if decimals is not None:
        ok = round(calculated, decimals) == round(printed, decimals)
    else:
        ok = float(f"{calculated:.{sig - 1}e}") == float(f"{printed:.{sig - 1}e}")
    CHECKS.append((label, calculated, printed, ok))
    return ok


def main():
    x = load_inputs()
    out_dir = os.path.join(HERE, "results")
    os.makedirs(out_dir, exist_ok=True)

    # ---- Table A1: the reference level as a gradient noise ----------------
    req = {f: strain_to_gradient(x["h_ref"], f) for f in FREQS}
    print("Table A1. Reference level 1e-15 Hz^-1/2 as a gradient noise (Equation 1)")
    for f in FREQS:
        print(f"   f = {f:<5} Hz   2 pi f = {2*math.pi*f:.3f} s^-1   (2 pi f)^2 = {(2*math.pi*f)**2:.4f} s^-2   Gamma_req = {req[f]:.3e} E/sqrt(Hz)")
    check("A1 Gamma_req at 0.1 Hz", req[0.1], 3.95e-7, sig=3)
    check("A1 Gamma_req at 0.05 Hz", req[0.05], 9.87e-8, sig=3)

    # ---- Appendix A, Step 2: each instrument in E/sqrt(Hz) -----------------
    # 'kind' says how the value was obtained and decides how the range is set:
    #   measured   read from a measured noise spectrum, no conversion
    #   published  published per root hertz, definition not stated by the source
    #   converted  converted in this review with Equation 3 or 4
    mcguirk = x["mcguirk_sens"] * x["mcguirk_quoted_baseline"] / x["mcguirk_baseline"]   # same acceleration noise over the real 1.4 m baseline
    janvier_floor = from_single_measurement(x["janvier_floor"], x["janvier_cycle"])
    janvier_100s = from_allan_deviation(x["janvier_dev_100s"], 100.0)
    stray_field = x["stray_field"] * math.sqrt(2)     # published as Allan deviation x sqrt(tau); x sqrt(2) gives the one-sided density
    rows = [
        # label,                                            Gamma at 0.1 Hz,  Gamma at 0.05 Hz, kind
        ("Moody et al. (2002), superconducting",             x["moody_01"],    x["moody_005"],   "measured"),
        ("McGuirk et al. (2002), 1.4 m baseline",            mcguirk,          mcguirk,          "published"),
        ("Janvier et al. (2022), noise floor",               janvier_floor,    janvier_floor,    "converted"),
        ("Janvier et al. (2022), 100 s",                     janvier_100s,     janvier_100s,     "converted"),
        ("Stray et al. (2022), quantum projection noise",    x["stray_qpn"],   x["stray_qpn"],   "published"),
        ("Stray et al. (2022), field",                       stray_field,      stray_field,      "converted"),
    ]
    printed_T3 = {  # label: (Gamma, strain at 0.1 Hz, gap 0.1 Hz, gap 0.05 Hz) as printed in Table 3
        rows[0][0]: (0.04, 1.0e-10, 5.0, 5.8), rows[1][0]: (29, 7.2e-8, 7.9, 8.5),
        rows[2][0]: (59, 1.5e-7, 8.2, 8.8),    rows[3][0]: (71, 1.8e-7, 8.3, 8.9),
        rows[4][0]: (44, 1.1e-7, 8.0, 8.6),    rows[5][0]: (659, 1.7e-6, 9.2, 9.8),
    }

    # ---- Tables 3 and A2: equivalent strain and gap ------------------------
    print("\nTables 3 and A2. Gradient noise, equivalent strain and gap (Equations 1 and 2)")
    print(f"   {'instrument value':48s} {'Gamma':>9s} {'h(0.1 Hz)':>10s} {'ratio 0.1':>10s} {'G 0.1':>6s} {'ratio 0.05':>11s} {'G 0.05':>7s}")
    table3 = []
    for label, g01, g005, kind in rows:
        h01 = gradient_to_strain(g01, 0.1)
        G01, G005 = gap(g01, req[0.1]), gap(g005, req[0.05])
        table3.append(dict(label=label, kind=kind, gamma_01=g01, gamma_005=g005, strain_01=h01, gap_01=G01, gap_005=G005))
        print(f"   {label:48s} {g01:9.4g} {h01:10.2e} {g01/req[0.1]:10.3g} {G01:6.2f} {g005/req[0.05]:11.3g} {G005:7.2f}")
        p = printed_T3[label]
        check(f"T3 {label}: Gamma", g01, p[0], sig=2 if p[0] < 100 else 3)
        check(f"T3 {label}: strain", h01, p[1], sig=2)
        check(f"T3 {label}: gap 0.1 Hz", G01, p[2], decimals=1)
        check(f"T3 {label}: gap 0.05 Hz", G005, p[3], decimals=1)
    check("Step 5 cross-check: log10(h / 1e-15) for the field value", math.log10(table3[5]["strain_01"] / x["h_ref"]), 9.2, decimals=1)
    diff = janvier_100s / janvier_floor - 1
    print(f"   The two conversions for Janvier et al. differ by {diff:.0%} (paper: within 20%)")

    # ---- Table A3: range of each gap ----------------------------------------
    # measured   scatter of the digitized noise trace
    # published  high end = + log10(sqrt 2), in case the figure follows the averaging convention
    # Janvier    spread of its two conversions
    # Stray field  from its quantum projection noise (a floor) to its white-noise-equivalent value
    s2 = math.log10(math.sqrt(2))
    printed_A3 = {rows[0][0]: ((4.9, 5.1), (5.7, 5.9)), rows[1][0]: ((7.9, 8.0), (8.5, 8.6)),
                  rows[2][0]: ((8.2, 8.3), (8.8, 8.9)), rows[3][0]: ((8.2, 8.3), (8.8, 8.9)),
                  rows[4][0]: ((8.0, 8.2), (8.6, 8.8)), rows[5][0]: ((8.0, 9.2), (8.6, 9.8))}
    print("\nTable A3. Range of each gap, in orders of magnitude")
    for r in table3:
        rng = {}
        for f, key in ((0.1, "gap_01"), (0.05, "gap_005")):
            c = r[key]
            if r["kind"] == "measured":
                tag = "01" if f == 0.1 else "005"
                lo, hi = gap(x[f"moody_{tag}_low"], req[f]), gap(x[f"moody_{tag}_high"], req[f])
            elif r["label"].startswith("Janvier"):
                lo, hi = table3[2][key], table3[3][key]
            elif r["label"].endswith("field"):
                lo, hi = table3[4][key], c
            else:
                lo, hi = c, c + s2
            rng[f] = (lo, hi)
        r["low_01"], r["high_01"] = rng[0.1]
        r["low_005"], r["high_005"] = rng[0.05]
        print(f"   {r['label']:48s} 0.1 Hz: {rng[0.1][0]:.2f} to {rng[0.1][1]:.2f}    0.05 Hz: {rng[0.05][0]:.2f} to {rng[0.05][1]:.2f}")
        p = printed_A3[r["label"]]
        for (lo, hi), (plo, phi), f in ((rng[0.1], p[0], "0.1"), (rng[0.05], p[1], "0.05")):
            check(f"A3 {r['label']}: low end {f} Hz", lo, plo, decimals=1)
            check(f"A3 {r['label']}: high end {f} Hz", hi, phi, decimals=1)
    atom = table3[1:]
    print(f"   Atom gradiometers overall: {min(r['low_01'] for r in atom):.1f} to {max(r['high_01'] for r in atom):.1f} at 0.1 Hz, "
          f"{min(r['low_005'] for r in atom):.1f} to {max(r['high_005'] for r in atom):.1f} at 0.05 Hz (paper: 7.9 to 9.2 and 8.5 to 9.8)")
    check("Overall low end at 0.1 Hz", min(r["low_01"] for r in atom), 7.9, decimals=1)
    check("Overall high end at 0.1 Hz", max(r["high_01"] for r in atom), 9.2, decimals=1)
    check("Overall low end at 0.05 Hz", min(r["low_005"] for r in atom), 8.5, decimals=1)
    check("Overall high end at 0.05 Hz", max(r["high_005"] for r in atom), 9.8, decimals=1)

    # ---- Section 3.5 / 4.3: gap against the modeled detector noise ---------
    print("\nSection 4.3. If the modeled detector noise is used instead of its floor value")
    for f, printed in ((0.1, 0.3), (0.05, 0.7)):
        model = x["shimoda_floor"] * (1 + (x["shimoda_corner"] / f) ** 2)
        print(f"   f = {f} Hz: modeled noise {model:.1e} Hz^-1/2, every gap smaller by {math.log10(model / x['h_ref']):.2f} orders")
        check(f"Gap reduction at {f} Hz", math.log10(model / x["h_ref"]), printed, decimals=1)

    # ---- Section 4.4 and Appendix A, Step 6: baseline normalization ---------
    a_stray = differential_acceleration(stray_field, x["stray_baseline"])
    a_janvier = differential_acceleration(janvier_100s, x["janvier_baseline"])
    a_mcguirk = differential_acceleration(x["mcguirk_sens"], x["mcguirk_quoted_baseline"])
    print("\nSection 4.4. Differential-acceleration noise a = Gamma x L (Equation 5), in m s^-2/sqrt(Hz)")
    print(f"   Stray et al. (2022): {a_stray:.2e}    Janvier et al. (2022): {a_janvier:.2e}    McGuirk et al. (2002): {a_mcguirk:.2e}")
    print(f"   Field instrument is {a_stray / a_janvier:.0f} to {a_stray / a_mcguirk:.0f} times noisier than the other two (paper: about fifteen times)")
    check("4.4 Stray differential acceleration", a_stray, 6.6e-7, sig=2)
    check("4.4 Janvier differential acceleration", a_janvier, 4.4e-8, sig=2)
    check("4.4 McGuirk differential acceleration", a_mcguirk, 4.0e-8, sig=2)

    # ---- Table 4: long-baseline projections (numerical comparison only) -----
    print("\nTable 4. Projected strain sensitivity compared numerically with 1e-15 Hz^-1/2 (Equation 2)")
    for label, key, printed in (("MIGA, n = 1, 0.1 Hz", "miga_n1_01", 4.6), ("MIGA, n = 10, 0.1 Hz", "miga_n10_01", 3.6),
                                ("ELGAR, 0.1 Hz", "elgar_01", -3.5), ("ELGAR, 0.05 Hz", "elgar_005", -2.6)):
        d = math.log10(x[key] / x["h_ref"])
        print(f"   {label:22s} {x[key]:.2e} Hz^-1/2   {abs(d):.1f} orders {'above' if d > 0 else 'below'}")
        check(f"T4 {label}", d, printed, decimals=1)

    # ---- Table 5: further instruments ---------------------------------------
    a_sorr = x["sorrentino_acc_1s"] * G_ACC * math.sqrt(2)          # Equation 4 with tau = 1 s
    g_sorr = a_sorr / x["sorrentino_baseline"] / EOTVOS
    G_sorr = gap(g_sorr, req[0.1])
    d_tor = math.log10(x["ishidoshiro_strain"] / x["h_ref"])
    print("\nTable 5. Further instruments")
    print(f"   Sorrentino et al. (2014): a = {a_sorr:.2e} m s^-2/sqrt(Hz), Gamma = {g_sorr:.0f} E/sqrt(Hz) for 0.3 m, gap {G_sorr:.2f} orders at 0.1 Hz")
    print(f"   Ishidoshiro et al. (2011): {d_tor:.1f} orders above 1e-15 Hz^-1/2, at about 0.2 Hz")
    check("T5 Sorrentino differential acceleration", a_sorr, 4.2e-8, sig=2)
    check("T5 Sorrentino gradient noise (about 140)", g_sorr, 140, sig=2)
    check("T5 Sorrentino gap", G_sorr, 8.5, decimals=1)
    check("T5 torsion-bar prototype (about 6)", d_tor, 6, decimals=0)

    # ---- Table B1: Allan deviation against white-noise averaging ------------
    print("\nTable B1. Reported Allan deviation of Stray et al. (2022) against 466 / sqrt(tau)")
    printed_B1 = {38: 75.6, 100: 46.6, 300: 26.9, 600: 19.0, 1000: 14.7, 1400: 12.5}
    for tau, reported in load_allan():
        pred = x["stray_field"] / math.sqrt(tau)
        print(f"   tau = {tau:6.0f} s   reported {reported:5.1f} E   white-noise prediction {pred:5.1f} E   ratio {reported/pred:.2f}")
        check(f"B1 prediction at {tau:.0f} s", pred, printed_B1[int(tau)], decimals=1)

    # ---- Section 5.1: size of the signal -------------------------------------
    # A strain that grows as t^7 has a second time derivative of 7 x 6 x h / t^2.
    grad_signal = 42 * x["harms_strain"] / x["harms_time"] ** 2 / EOTVOS
    print(f"\nSection 5.1. Signal scale: strain 1e-12 at 10 s growing as t^7 -> gradient {grad_signal:.1e} E")
    print(f"   Atom-gradiometer noise in Table 3: {min(r['gamma_01'] for r in atom):.0f} to {max(r['gamma_01'] for r in atom):.0f} E/sqrt(Hz)")
    check("5.1 signal gradient (about 4e-4 E)", grad_signal, 4e-4, sig=1)
    check("5.1 lowest atom-gradiometer noise", min(r["gamma_01"] for r in atom), 29, sig=2)
    check("5.1 highest atom-gradiometer noise", max(r["gamma_01"] for r in atom), 659, sig=3)

    # ---- write results --------------------------------------------------------
    with open(os.path.join(out_dir, "table3_gaps.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(table3[0].keys()))
        wr.writeheader()
        wr.writerows(table3)
    with open(os.path.join(out_dir, "checks.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["quantity", "calculated", "printed_in_paper", "agrees"])
        wr.writerows(CHECKS)

    bad = [c for c in CHECKS if not c[3]]
    print(f"\n{len(CHECKS) - len(bad)} of {len(CHECKS)} calculated values agree with the numbers printed in the paper.")
    for label, calc, printed, _ in bad:
        print(f"   DIFFERENT: {label}: calculated {calc:.4g}, printed {printed:.4g}")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
