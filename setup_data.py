#!/usr/bin/env python3

"""Interactive CLI tool for setting up GGCM Emulator data

This script guides users through discovering and downloading emulator
coefficient files from Zenodo.
"""

import sys
from pathlib import Path

import data_catalog as catalog
from zenodo_fetcher import ZenodoFetcher, get_available_crops, get_available_models


def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{'=' * 60}")
    print(f"  {text}")
    print(f"{'=' * 60}\n")


def print_separator():
    """Print a separator line"""
    print("-" * 60)


def prompt_choice(prompt: str, options: list, allow_multiple: bool = False) -> any:
    """Prompt user to choose from options
    
    Args:
        prompt (str): Question to ask
        options (list): List of options
        allow_multiple (bool): Allow selecting multiple options
    
    Returns:
        Single choice or list of choices
    """
    print(f"\n{prompt}")
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    
    if allow_multiple:
        print(f"  (Enter comma-separated numbers, or 'all')")
        response = input("\nChoice(s): ").strip()
        
        if response.lower() == 'all':
            return options
        
        try:
            indices = [int(x.strip()) - 1 for x in response.split(',')]
            return [options[i] for i in indices if 0 <= i < len(options)]
        except (ValueError, IndexError):
            print("Invalid input. Please try again.")
            return prompt_choice(prompt, options, allow_multiple=True)
    else:
        while True:
            try:
                choice = int(input("\nChoice: ").strip())
                if 1 <= choice <= len(options):
                    return options[choice - 1]
                print("Invalid choice. Please try again.")
            except ValueError:
                print("Invalid input. Please enter a number.")


def show_statistics():
    """Show repository statistics"""
    stats = catalog.get_statistics()
    
    print_header("Repository Statistics")
    print(f"  Zenodo Record: {catalog.ZENODO_RECORD_ID}")
    print(f"  Total Files: {stats['total_files']}")
    print(f"  Crop Models: {stats['num_models']}")
    print(f"  Crop Types: {stats['num_crops']}")
    print(f"  Total Size: {stats['total_repo_size_gb']} GB")
    print()


def show_available_crops():
    """Show available crops"""
    print_header("Available Crops")
    for crop in catalog.CROPS:
        models = catalog.get_available_models(crop)
        print(f"  • {crop:20} ({len(models)} models)")
    print()


def show_available_models():
    """Show available models"""
    print_header("Available Crop Models")
    for model in catalog.CROP_MODELS:
        crops = catalog.get_available_crops(model)
        print(f"  • {model:15} ({len(crops)} crops)")
    print()


def show_model_details(model: str):
    """Show detailed info about a model"""
    print_header(f"Model: {model}")
    crops = catalog.get_available_crops(model)
    
    print(f"  Available Crops:\n")
    for crop in crops:
        variants = catalog.get_available_variants(model, crop)
        variants_str = " + ".join(variants)
        print(f"    • {crop:20} {variants_str}")
    print()


def download_interactive(data_dir: str = './data-emu'):
    """Interactive download wizard"""
    print_header("Download Emulator Data")
    
    fetcher = ZenodoFetcher(data_dir, verbose=True)
    
    # Check what's already downloaded
    downloaded = fetcher.get_downloaded_files()
    if downloaded:
        print(f"Already downloaded: {len(downloaded)} files")
        print(f"Location: {data_dir}\n")
    
    # Step 1: Choose download scope
    scope_options = [
        'Download specific crop from a model',
        'Download all crops from a model (specific variant)',
        'Download a crop from all available models',
        'View what\'s missing'
    ]
    
    scope = prompt_choice("What would you like to do?", scope_options)
    
    # Step 2: Execute choice
    if scope == 'Download specific crop from a model':
        model = prompt_choice("Select crop model:", catalog.CROP_MODELS)
        crops = catalog.get_available_crops(model)
        crop = prompt_choice("Select crop:", crops)
        variants = catalog.get_available_variants(model, crop)
        variant = prompt_choice("Select variant:", variants)
        
        print_separator()
        success = fetcher.download(model, crop, variant)
        
        if success:
            print(f"\n✓ Download complete!")
        else:
            print(f"\n✗ Download failed")
        
    elif scope == 'Download all crops from a model (specific variant)':
        model = prompt_choice("Select crop model:", catalog.CROP_MODELS)
        crops = catalog.get_available_crops(model)
        
        # Check variant availability
        has_a1 = any(
            'A1' in catalog.get_available_variants(model, c) for c in crops
        )
        variants = ['A0', 'A1'] if has_a1 else ['A0']
        variant = prompt_choice("Select variant:", variants)
        
        crops_to_download = prompt_choice(
            "Select crops to download (default: all):",
            crops,
            allow_multiple=True
        )
        
        print_separator()
        results = fetcher.download_batch([
            (model, crop, variant) for crop in crops_to_download
        ])
        
        print(f"\n✓ Downloaded: {len(results['success'])}")
        if results['failed']:
            print(f"✗ Failed: {len(results['failed'])}")
    
    elif scope == 'Download a crop from all available models':
        crop = prompt_choice("Select crop:", catalog.CROPS)
        models = catalog.get_available_models(crop)
        
        variants = []
        for model in models:
            for v in catalog.get_available_variants(model, crop):
                if v not in variants:
                    variants.append(v)
        variant = prompt_choice("Select variant:", sorted(variants))
        
        models_to_download = prompt_choice(
            "Select models to download (default: all):",
            models,
            allow_multiple=True
        )
        
        print_separator()
        results = fetcher.download_batch([
            (model, crop, variant) for model in models_to_download
        ])
        
        print(f"\n✓ Downloaded: {len(results['success'])}")
        if results['failed']:
            print(f"✗ Failed: {len(results['failed'])}")
    
    elif scope == 'View what\'s missing':
        missing = fetcher.get_missing_files()
        print_separator()
        print(f"\nTotal missing: {len(missing)} files")
        if len(missing) <= 20:
            for filename in missing:
                print(f"  • {filename}")
        else:
            for filename in missing[:10]:
                print(f"  • {filename}")
            print(f"  ... and {len(missing) - 10} more")


def main_menu():
    """Main menu"""
    print_header("GGCM Emulator Data Manager")
    print(f"Zenodo Repository: {catalog.ZENODO_RECORD_ID}\n")
    
    menu_options = [
        'Repository Statistics',
        'View Available Crops',
        'View Available Models',
        'View Model Details',
        'Download Data',
        'Exit'
    ]
    
    while True:
        choice = prompt_choice("Main Menu", menu_options)
        
        if choice == 'Repository Statistics':
            show_statistics()
        
        elif choice == 'View Available Crops':
            show_available_crops()
        
        elif choice == 'View Available Models':
            show_available_models()
        
        elif choice == 'View Model Details':
            model = prompt_choice("Select model:", catalog.CROP_MODELS)
            show_model_details(model)
        
        elif choice == 'Download Data':
            download_interactive()
        
        elif choice == 'Exit':
            print("\nGoodbye!\n")
            sys.exit(0)


if __name__ == '__main__':
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user\n")
        sys.exit(1)
