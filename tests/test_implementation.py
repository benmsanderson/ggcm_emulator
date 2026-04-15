#!/usr/bin/env python3
"""Quick test of the data getter implementation"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import ggcm_emulator as emu
import data_catalog as catalog

print("✓ Modules imported successfully\n")

# Test data catalog
stats = catalog.get_statistics()
print(f"Catalog statistics:")
print(f"  Total files: {stats['total_files']}")
print(f"  Crop models: {stats['num_models']}")
print(f"  Crops: {stats['num_crops']}")
print(f"  Total size: {stats['total_repo_size_gb']} GB\n")

# Test availability checks
print(f"Available crops (all): {catalog.CROPS}")
print(f"Available models (all): {catalog.CROP_MODELS}\n")

print(f"LPJmL available crops: {catalog.get_available_crops('LPJmL')}")
print(f"Maize available models: {catalog.get_available_models('maize')}\n")

# Test file naming
filename = catalog.get_filename('LPJmL', 'maize', 'A0')
print(f"File for LPJmL maize A0: {filename}")

url = catalog.get_download_url('LPJmL', 'maize', 'A0')
print(f"Download URL: {url}\n")

# Test emu convenience functions
print(f"emu.get_available_crops(): {emu.get_available_crops()}")
print(f"emu.get_available_models('maize'): {emu.get_available_models('maize')}")

info = emu.get_data_catalog_info()
print(f"emu.get_data_catalog_info() - Total files: {info['total_files']}\n")

print("✓ All basic tests passed!")
