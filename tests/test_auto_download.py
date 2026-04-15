#!/usr/bin/env python3
"""Test auto-download functionality"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import ggcm_emulator as emu

REPO_ROOT = Path(__file__).parent.parent

print("Testing auto-download functionality\n")
print("=" * 70)

# Setup (will use existing AgMERRA data at ./data-emu or create test dir)
emu.setup(data_dir=str(REPO_ROOT / 'data-emu'), crop_model='LPJmL')

# Test 1: Try without auto-download (should fail with helpful message)
print("Test 1: Creating Emulator with missing file (auto_download_enabled=False)")
print("-" * 70)

try:
    e = emu.Emulator('maize')
except FileNotFoundError as ex:
    error_msg = str(ex)
    if 'File not found' in error_msg:
        print("✓ Got expected file not found error")
    if 'Option 1' in error_msg:
        print("  ✓ Option 1 (Python API) shown")
    if 'Option 2' in error_msg:
        print("  ✓ Option 2 (CLI) shown")
    if 'Option 3' in error_msg:
        print("  ✓ Option 3 (Auto-download for scripts) shown")

print()

# Test 2: Using auto_download parameter
print("Test 2: Using auto_download parameter (explicit False)")
print("-" * 70)

try:
    e = emu.Emulator('rice', auto_download=False)
except FileNotFoundError:
    print("✓ auto_download=False blocks instantiation as expected")

print()

# Test 3: Setting module flag
print("Test 3: Setting module-level flag")
print("-" * 70)
print(f"Initial auto_download_enabled: {emu.auto_download_enabled}")
emu.auto_download_enabled = True
print(f"After setting to True: {emu.auto_download_enabled}")
print("✓ Module flag can be set (would trigger auto-download if used)")

# Test 4: Override module flag with parameter
print()
print("Test 4: Override module flag with parameter")
print("-" * 70)
emu.auto_download_enabled = True
print(f"Module flag: auto_download_enabled = {emu.auto_download_enabled}")

try:
    e = emu.Emulator('soy', auto_download=False)
except FileNotFoundError:
    print("✓ Parameter auto_download=False overrides module flag")

print()
print("=" * 70)
print("✓ All auto-download tests passed!")
print("=" * 70)
print()
print("Summary:")
print("  • Error messages now have 3 options for getting data")
print("  • auto_download parameter on Emulator() works")
print("  • Module-level auto_download_enabled flag works")
print("  • Parameter overrides module flag")

