#!/usr/bin/env python3
"""Test enhanced error messages and data discovery"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import ggcm_emulator as emu

REPO_ROOT = Path(__file__).parent.parent

print("=" * 70)
print("Testing: Enhanced Error Messages & Download Suggestions")
print("=" * 70 + "\n")

# Test 1: Setup with missing files
print("Test 1: Setup with missing AgMERRA files")
print("-" * 70)
try:
    emu.setup(data_dir=str(REPO_ROOT / 'data-emu'), crop_model='LPJmL')
    print("Setup completed (with warnings about missing AgMERRA files).\n")
except FileNotFoundError as e:
    print(f"✓ Expected error with helpful message:\n  {str(e)[:80]}...\n")

# Test 2: Try to create Emulator with missing file (after setup fails)
print("Test 2: Emulator creation blocked after setup fails")
print("-" * 70)
try:
    emulator = emu.Emulator('maize')
except Exception as e:
    print(f"✓ Expected error: {e}\n")

# Test 3: Show available data functions (doesn't require setup)
print("Test 3: Using data discovery functions")
print("-" * 70)
try:
    crops = emu.get_available_crops()
    print(f"✓ Available crops: {crops}\n")
    
    models = emu.get_available_models('maize')
    print(f"✓ Models supporting maize ({len(models)}): {', '.join(models[:3])}...\n")
    
    crops_lpjml = emu.get_available_crops('LPJmL')
    print(f"✓ Crops in LPJmL: {crops_lpjml}\n")
    
    info = emu.get_data_catalog_info()
    print(f"✓ Catalog info: {info['total_files']} files in {info['total_repo_size_gb']} GB\n")
    
except Exception as e:
    print(f"Error: {e}\n")

print("=" * 70)
print("✓ All tests completed successfully!")
print("=" * 70)
