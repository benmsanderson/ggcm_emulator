# How the GGCM Emulator Works

This document describes the science and engineering behind the emulator
implemented in `ggcm_emulator.py`. It is intended as a companion to the
original publication:

> Franke, J. A., et al. (2020). The GGCMI Phase 2 emulators: global gridded
> crop model yield responses to changes in CO₂, temperature, water, and
> nitrogen. *Geoscientific Model Development*, 13, 3995–4018.
> https://doi.org/10.5194/gmd-13-3995-2020

---

## Background

Global Gridded Crop Models (GGCMs) simulate crop growth across the entire
land surface at 0.5 arc-degree resolution (~55 km at the equator). Running a
full GGCM simulation is computationally expensive, requiring hours to days per
scenario. The emulator replaces these expensive simulations with a
pre-computed polynomial function fitted to the GGCM output. Once the
polynomial coefficients are in hand, an emulator evaluation takes milliseconds
instead of hours.

The emulators were produced as part of the
[GGCMI Phase 2](https://www.isimip.org/protocol/ggcmi-phase-2/) model
intercomparison exercise, which ran nine GGCMs under thousands of input
combinations to build a systematic training dataset.

---

## Input Variables

The emulator represents yield as a function of four scalar or gridded drivers:

| Symbol | Variable | Units | Valid range |
|--------|----------|-------|-------------|
| C | Atmospheric CO₂ concentration | ppm | 360 – 810 |
| T | Annual average temperature | °C | (historical − 1) to (historical + 6) |
| W | Annual precipitation | mm/yr | 50 % to 130 % of historical |
| N | Nitrogen fertiliser application | kg N/ha/yr | 10 – 200 |

T and W are provided as 2-D arrays on the global 360 × 720 grid
(rows: 89.75 °N to −89.75 °S; columns: −179.75 °W to 179.75 °E).

### Historical baseline

Temperature and precipitation bounds for T and W are defined relative to
the 1980–2010 climatological mean from the
[AgMERRA dataset](https://data.giss.nasa.gov/impacts/agmipcf/agmerra/)
(Ruane et al., 2015). The two AgMERRA files stored in `data-emu/` provide
this baseline at 0.5° resolution:

- `agmerra-tavg-avg-1980-2010-05deg-adjlon.nc4` — mean temperature (°C)
- `agmerra-prate-avg-1980-2010-05deg-adjlon.nc4` — mean precipitation (mm/day)

`setup()` loads these files and stores the global arrays as module-level
variables (`T_agmerra`, `W_agmerra`). All subsequent emulator evaluations
use these arrays to interpret the T and W inputs.

---

## The Polynomial Emulator

For each (model, crop, grid cell) combination the emulator is a third-order
polynomial in the four variables. Following Equation (1) of Franke et al.
(2020):

$$
Y = \sum_{i} K_i \cdot \phi_i(C,\, T-T_\text{hist},\, W/W_\text{hist},\, N)
$$

where $\phi_i$ enumerates all monomials up to total degree 3 across the four
variables, and $K_i$ are the fitted coefficients.

Internally, the inputs are transformed before the polynomial is applied:

- **C**: used directly (range 360–810 ppm).
- **T**: expressed as anomaly from the historical mean, $\Delta T = T - T_\text{hist}$.
- **W**: expressed as a multiplier of the historical mean, $\tilde{W} = W / W_\text{hist}$.
- **N**: used directly (range 10–200 kg/ha/yr).

The full polynomial has 35 terms (k=0..34), corresponding to all monomials
of degree ≤ 3 in four variables. The coefficient tensor `K` has shape (35, 360, 720),
giving a spatially explicit emulator at every grid cell.

---

## Out-of-Bounds Handling

If T or W fall outside the training range, the emulator clamps the input to
the nearest bound rather than extrapolating:

- T is clamped to `[T_hist − 1, T_hist + 6]` °C
- W is clamped to `[0.5 × W_hist, 1.3 × W_hist]` mm/yr
- C is clamped to `[360, 810]` ppm (silently)
- N is clamped to `[10, 200]` kg/ha/yr (silently)

The "out of bounds" arrays `T_oob` and `W_oob` returned by `get_yields()`
report the signed distance between the requested value and the bound that was
applied. Negative values mean the input was below the lower bound; positive
values mean above the upper bound. These can be used to flag grid cells where
the emulator is operating at its limit.

Yield values are also floored at zero after the polynomial evaluation, since
the polynomial form can occasionally return small negative values in marginal
areas.

---

## Emulator Coefficient Files

Each coefficient file covers one (model, crop, variant) combination and is a
NetCDF4 file containing the variable `K_rf` with shape (35, 360, 720). The
file naming convention is:

```
{CropModel}_{crop}_ggcmi_phase2_emulator_{variant}.nc4
```

for example: `LPJmL_maize_ggcmi_phase2_emulator_A0.nc4`

### Variants

- **A0** (no adaptation): growing season length is fixed at the historical
  value, regardless of temperature change.
- **A1** (with adaptation): growing season is allowed to adjust with
  temperature, representing a farmer adaptation response.

---

## Available Models and Crops

Nine GGCMs participated in GGCMI Phase 2:

| Model | Notes |
|-------|-------|
| CARAIB | Carbon Assimilation in the Biosphere |
| EPIC-TAMU | Environmental Policy Integrated Climate |
| GEPIC | |
| JULES | Joint UK Land Environment Simulator |
| LPJ-GUESS | Lund-Potsdam-Jena General Ecosystem Simulator |
| LPJmL | LPJ managed Lands |
| pDSSAT | Decision Support System for Agrotechnology Transfer |
| PEPIC | |
| PROMET | Process-oriented Model for Evapotranspiration |

Five crops are emulated: **maize, rice, soy, spring\_wheat, winter\_wheat**.
Not all model–crop–variant combinations exist; availability is tracked in
`data_catalog.py`.

---

## Software Architecture

```
ggcm_emulator.py          Main public API
│
├── setup()               Load AgMERRA baseline; set data_dir and crop_model
├── ensure_downloaded()   Pre-flight check; single prompt for missing files
└── Emulator              One instance per crop
    ├── __init__()        Load K coefficients from NetCDF4
    └── get_yields()      Evaluate polynomial; return Yield, W_oob, T_oob

data_catalog.py           Static registry of the 82 Zenodo files
zenodo_fetcher.py         Download engine (resumable, tqdm, MD5 check)
setup_data.py             Interactive CLI for browsing and downloading
```

### Download infrastructure

Emulator coefficient files are hosted on Zenodo (record 3592453). The
download system provides:

- **Auto-download**: set `emu.auto_download_enabled = True` or pass
  `--auto-download` to `usage_example.py` to download missing files without
  prompting.
- **Interactive prompt**: by default, a single prompt lists all missing files
  and asks once before downloading.
- **Progress bars**: `tqdm` progress bars show download speed and ETA per
  file.
- **Resumable downloads**: interrupted downloads resume from the byte offset
  where they stopped.
- **Validation**: each file is opened after download to confirm it is
  readable.

---

## Usage Example

```python
import ggcm_emulator as emu
import numpy as np

# Point to the data directory and choose a crop model
emu.setup(data_dir='./data-emu', crop_model='LPJmL')

# Optionally auto-download any missing coefficient files
emu.auto_download_enabled = True
emu.ensure_downloaded(['maize', 'rice'])

# Instantiate the emulator for a specific crop
e = emu.Emulator('maize')          # loads K from LPJmL_maize_ggcmi_phase2_emulator_A0.nc4

# Define climate inputs on the global 0.5° grid
C = 450                            # future CO₂, ppm
T = np.ones((360, 720)) * 20      # uniform temperature, °C
W = np.ones((360, 720)) * 600     # uniform precipitation, mm/yr
N = 150                            # N fertiliser, kg/ha/yr

# Evaluate the emulator
Yield, W_oob, T_oob = e.get_yields(C, T, W, N)

# Yield: estimated yield (t dry matter / ha / yr), shape (360, 720)
# W_oob: precipitation out-of-bounds offset (mm/yr), shape (360, 720)
# T_oob: temperature out-of-bounds offset (°C),    shape (360, 720)

emu.save05deg2nc(Yield, 'Yield_maize_LPJmL', 't dm/ha/yr', 'output.nc4')
```

---

## References

- Franke, J. A., et al. (2020). The GGCMI Phase 2 emulators.
  *GMD*, 13, 3995–4018. https://doi.org/10.5194/gmd-13-3995-2020
- Ruane, A. C., et al. (2015). AgMIP climate forcing datasets for
  agricultural modeling. *Agricultural and Forest Meteorology*, 211–212,
  48–56. https://doi.org/10.1016/j.agrformet.2014.09.016
- Zenodo data repository (coefficient files):
  https://zenodo.org/records/3592453
- AgMERRA climate data:
  https://data.giss.nasa.gov/impacts/agmipcf/agmerra/
