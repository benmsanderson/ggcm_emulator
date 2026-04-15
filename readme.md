# Global Gridded Crop Model (GGCM) Emulator

A Python module implementing crop-specific emulators of gridded crop growth
models. The emulator estimates climatic average crop yields globally on a
0.5 arc-degree grid using polynomial coefficients described in
[Franke et al., 2020](https://doi.org/10.5194/gmd-13-3995-2020).

Baseline climate data comes from the
[AgMERRA Climate Forcing Dataset](https://data.giss.nasa.gov/impacts/agmipcf/agmerra/)
(NASA, [Ruane et al., 2015](https://doi.org/10.1016/j.agrformet.2014.09.016)).

See [EMULATOR.md](EMULATOR.md) for a full description of how the emulator works.

---

## Quick Start

### 1. Install dependencies

```bash
./setup.sh          # creates a virtual environment and installs packages
source ggcm_env/bin/activate
```

Or manually:

```bash
pip install -r requirements.txt
```

### 2. Download emulator data

Emulator coefficient files (~110 MB each) are hosted on
[Zenodo (record 3592453)](https://zenodo.org/records/3592453).

**Auto-download when running the usage example:**

```bash
python usage_example.py --auto-download
```

**Interactive menu (browse and select):**

```bash
python setup_data.py
```

**Python API:**

```python
import ggcm_emulator as emu

emu.auto_download_enabled = True      # download automatically, no prompt
emu.setup(data_dir='./data-emu', crop_model='LPJmL')
emu.ensure_downloaded(['maize', 'rice', 'soy'])   # fetch before use

# Or download a single file explicitly
emu.download_data(crop_model='LPJmL', crop_name='maize')
```

### 3. Run the emulator

```python
import ggcm_emulator as emu
import numpy as np

emu.setup(data_dir='./data-emu', crop_model='LPJmL')

e = emu.Emulator('maize')

C = 360                          # CO₂ concentration, ppm
T = np.ones((360, 720)) * 20    # Temperature, °C  (360×720 global grid)
W = np.ones((360, 720)) * 500   # Precipitation, mm/yr
N = 100                          # N fertiliser, kg/ha/yr

Yield, W_oob, T_oob = e.get_yields(C, T, W, N)

emu.save05deg2nc(Yield, 'Yield_maize', 't dm/ha/yr', 'maize_yield.nc4')
```

---

## Available Data

| | Crops |
|---|---|
| **Models (9)** | CARAIB, EPIC-TAMU, GEPIC, JULES, LPJ-GUESS, LPJmL, pDSSAT, PEPIC, PROMET |
| **Crops (5)** | maize, rice, soy, spring_wheat, winter_wheat |
| **Variants** | A0 (no growing-season adaptation), A1 (with adaptation) |
| **Total** | 82 files (~7.4 GB) |

```python
import ggcm_emulator as emu
print(emu.get_available_crops())          # all crops
print(emu.get_available_models('maize'))  # models with maize data
print(emu.get_data_catalog_info())        # summary statistics
```

---

## Project Structure

```
ggcm_emulator.py    — main emulator module
usage_example.py    — runnable usage example
setup_data.py       — interactive data download tool
data_catalog.py     — Zenodo metadata registry (82 files)
zenodo_fetcher.py   — download engine (tqdm progress, resume, validation)
requirements.txt    — Python dependencies
EMULATOR.md         — how the emulator works
notebooks/          — Jupyter visualisation notebooks
tests/              — test scripts
data-emu/           — emulator coefficient files (downloaded separately)
```

---

## Acknowledgements

Supported by the Horizon Europe Research and Innovation programme project
DIAMOND (grant no. 101081179).

## License

GNU General Public License v3 — see [LICENSE](LICENSE).

