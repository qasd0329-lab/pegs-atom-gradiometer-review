# Calculations for "Atom-Interferometric Gravity Gradiometry for Rapid Earthquake Detection"

This repository holds the code and the input values behind every calculated number in the paper

> Tursunbaev, M. *Atom-Interferometric Gravity Gradiometry for Rapid Earthquake Detection: A Quantitative Review of the Evidence for Prompt Elastogravity Signal Detection.*

Running one script recalculates Tables 3, 4, 5, A1, A2, A3 and B1, Section 4.4 and the scale estimate in Section 5.1, and compares each result with the number printed in the paper.

## How to run

Python 3.8 or later is needed.

```
python calculations.py        # prints every table and a final line "77 of 77 calculated values agree ..."
pip install -r requirements.txt
python figure3.py             # draws Figure 3 into results/Figure_3_gap.png
```

`calculations.py` uses only the Python standard library. `figure3.py` needs matplotlib.

## Files

| File | What it is |
|---|---|
| `calculations.py` | All calculations, with the equations of the paper as documented functions |
| `figure3.py` | Draws Figure 3 from the results of `calculations.py` |
| `data/inputs.csv` | Every input value, with its unit, its source, where it is in the source, and whether it was published, digitized from a figure, calculated or inferred |
| `data/allan_stray2022.csv` | Allan-deviation points read from Fig. 2 of Stray et al. (2022), used in Table B1 |
| `results/` | Written by the scripts: the gaps and ranges, the list of checks, and Figure 3 |

## The equations

| Equation in the paper | Function | Meaning |
|---|---|---|
| 1 | `strain_to_gradient`, `gradient_to_strain` | Γ(f) = (2πf)² h(f). Gravity strain is the double time integral of the gravity gradient. |
| 2 | `gap` | G = log₁₀(Γ_inst / Γ_req), the gap in orders of magnitude. |
| 3 | `from_single_measurement` | Γ ≈ σ_shot √(2 t_c), from the noise of one measurement and the cycle time. |
| 4 | `from_allan_deviation` | Γ ≈ σ(τ) √(2τ), from an Allan deviation at averaging time τ. |
| 5 | `differential_acceleration` | a = Γ L, the gradient noise multiplied by the baseline. |

Units: gravity gradients are in eötvös (1 E = 10⁻⁹ s⁻²), gravity strain noise in Hz⁻¹ᐟ², and frequencies in Hz.

## Conventions and assumptions

- **One-sided spectral densities.** The reference level comes from a detector-noise model that uses a one-sided spectrum (Shimoda et al., 2020, Eq. 8). Equations 3 and 4 therefore contain the factor √2 that turns an averaging-based figure into a one-sided density (De Marchi et al., 2023).
- **White noise.** Equations 3 and 4 assume white noise and that the same level applies at 0.1 Hz. No source demonstrated this, so the gaps for the atom gradiometers are indicative.
- **Three interpreted inputs.** The 40 E noise floor of Janvier et al. (2022) is read as the noise of one 1.08 s cycle. The value of McGuirk et al. (2002) is rescaled from the quoted 10 m separation to the actual 1.4 m baseline. The 0.3 m baseline of Sorrentino et al. (2014) is inferred from the heights of the two atom clouds.
- **Ranges (Table A3).** Measured spectrum: scatter of the digitized trace. Values published per root hertz without a stated definition: a possible factor of √2 at the high end. Janvier et al.: spread of the two conversions. Field value of Stray et al.: from the quantum projection noise to the white-noise-equivalent value.

## What this repository does not reproduce

- **Reading values from published figures.** The digitized values are given in `data/` with the figure they came from, but the reading itself is not repeated here.
- **Figures 1, 2 and 4.** Figure 1 is a schematic, Figure 2 is reproduced from Canuel et al. (2018), and Figure 4 redraws published curves; only the values at 0.1 Hz and 0.05 Hz used in Table 4 are included.

## Use of AI

An AI assistant (Claude, Anthropic) was used to write this code. The author ran it and checked its results against the sources and against the paper.

## Sources of the input values

Canuel et al. (2018), *Scientific Reports* 8, 14064. Canuel et al. (2020), *Classical and Quantum Gravity* 37, 225017. De Marchi et al. (2023), arXiv:2311.00598. Harms et al. (2015), *Geophysical Journal International* 201, 1416–1425. Ishidoshiro et al. (2011), *Physical Review Letters* 106, 161101. Janvier et al. (2022), *Physical Review A* 105, 022801. Juhel et al. (2018), *Journal of Geophysical Research: Solid Earth* 123, 10889–10902. McGuirk et al. (2002), *Physical Review A* 65, 033608. Moody et al. (2002), *Review of Scientific Instruments* 73, 3957–3974. Shimoda et al. (2020), *Geophysical Journal International* 224, 533–542. Sorrentino et al. (2014), *Physical Review A* 89, 023607. Stray et al. (2022), *Nature* 602, 590–594. Full references are in the paper.
