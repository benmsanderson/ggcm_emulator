"""Data catalog with Zenodo repository metadata

This module provides a structured registry of all available crop model
emulator files from Zenodo record 3592453 (Franke et al., 2020).

Reference: https://doi.org/10.5281/zenodo.3592453
"""

# Zenodo repository metadata
ZENODO_RECORD_ID = "3592453"
ZENODO_BASE_URL = f"https://zenodo.org/records/{ZENODO_RECORD_ID}/files"
ZENODO_API_URL = "https://zenodo.org/api/records/3592453"

# Available crop types
CROPS = [
    'maize',
    'rice',
    'soy',
    'spring_wheat',
    'winter_wheat'
]

# Available crop models
CROP_MODELS = [
    'CARAIB',
    'EPIC-TAMU',
    'GEPIC',
    'JULES',
    'LPJ-GUESS',
    'LPJmL',
    'pDSSAT',
    'PEPIC',
    'PROMET'
]

# File availability matrix: which models have which crops and variants
# True means the file exists in the Zenodo repository
FILE_AVAILABILITY = {
    'CARAIB': {
        'maize': ['A0', 'A1'],
        'rice': ['A0', 'A1'],
        'soy': ['A0', 'A1'],
        'spring_wheat': ['A0', 'A1'],
        'winter_wheat': ['A0', 'A1']
    },
    'EPIC-TAMU': {
        'maize': ['A0', 'A1'],
        'rice': ['A0', 'A1'],
        'soy': ['A0', 'A1'],
        'spring_wheat': ['A0', 'A1'],
        'winter_wheat': ['A0', 'A1']
    },
    'GEPIC': {
        'maize': ['A0', 'A1'],
        'rice': ['A0', 'A1'],
        'soy': ['A0', 'A1'],
        'spring_wheat': ['A0', 'A1'],
        'winter_wheat': ['A0', 'A1']
    },
    'JULES': {
        'maize': ['A0'],
        'rice': ['A0'],
        'soy': ['A0'],
        'spring_wheat': ['A0']
    },
    'LPJ-GUESS': {
        'maize': ['A0', 'A1'],
        'rice': ['A0', 'A1'],
        'spring_wheat': ['A0', 'A1'],
        'winter_wheat': ['A0', 'A1']
    },
    'LPJmL': {
        'maize': ['A0', 'A1'],
        'rice': ['A0', 'A1'],
        'soy': ['A0', 'A1'],
        'spring_wheat': ['A0', 'A1'],
        'winter_wheat': ['A0', 'A1']
    },
    'pDSSAT': {
        'maize': ['A0', 'A1'],
        'rice': ['A0', 'A1'],
        'soy': ['A0', 'A1'],
        'spring_wheat': ['A0', 'A1'],
        'winter_wheat': ['A0', 'A1']
    },
    'PEPIC': {
        'maize': ['A0', 'A1'],
        'rice': ['A0', 'A1'],
        'soy': ['A0', 'A1'],
        'spring_wheat': ['A0', 'A1'],
        'winter_wheat': ['A0', 'A1']
    },
    'PROMET': {
        'maize': ['A0', 'A1'],
        'rice': ['A0', 'A1'],
        'soy': ['A0', 'A1'],
        'spring_wheat': ['A0', 'A1'],
        'winter_wheat': ['A0', 'A1']
    }
}


def is_available(crop_model, crop, variant='A0'):
    """Check if a specific file is available in the Zenodo repository
    
    Args:
        crop_model (str): Name of the crop model (e.g., 'LPJmL')
        crop (str): Name of the crop (e.g., 'maize')
        variant (str): Variant code - 'A0' or 'A1' (default: 'A0')
    
    Returns:
        bool: True if the file exists in Zenodo, False otherwise
    """
    if crop_model not in FILE_AVAILABILITY:
        return False
    if crop not in FILE_AVAILABILITY[crop_model]:
        return False
    return variant in FILE_AVAILABILITY[crop_model][crop]


def get_filename(crop_model, crop, variant='A0'):
    """Get the standardized filename for a crop model/crop/variant combo
    
    Args:
        crop_model (str): Crop model name
        crop (str): Crop name
        variant (str): 'A0' or 'A1' (default: 'A0')
    
    Returns:
        str: Filename (e.g., 'LPJmL_maize_ggcmi_phase2_emulator_A0.nc4')
    """
    return f"{crop_model}_{crop}_ggcmi_phase2_emulator_{variant}.nc4"


def get_download_url(crop_model, crop, variant='A0'):
    """Get the full Zenodo download URL for a file
    
    Args:
        crop_model (str): Crop model name
        crop (str): Crop name
        variant (str): 'A0' or 'A1' (default: 'A0')
    
    Returns:
        str: Full URL to download the file from Zenodo
    
    Raises:
        ValueError: If the file is not available
    """
    if not is_available(crop_model, crop, variant):
        raise ValueError(
            f"File not available: {crop_model} {crop} {variant}"
        )
    
    filename = get_filename(crop_model, crop, variant)
    return f"{ZENODO_BASE_URL}/{filename}"


def get_available_crops(crop_model=None):
    """Get list of available crops
    
    Args:
        crop_model (str, optional): If provided, return crops available
                                    for this specific model. If None,
                                    return all crop types.
    
    Returns:
        list: Crop names
    """
    if crop_model is None:
        return CROPS
    
    if crop_model not in FILE_AVAILABILITY:
        return []
    
    return list(FILE_AVAILABILITY[crop_model].keys())


def get_available_models(crop=None):
    """Get list of available crop models
    
    Args:
        crop (str, optional): If provided, return models that support
                             this crop. If None, return all models.
    
    Returns:
        list: Model names
    """
    if crop is None:
        return CROP_MODELS
    
    models = []
    for model in CROP_MODELS:
        if crop in FILE_AVAILABILITY.get(model, {}):
            models.append(model)
    
    return models


def get_available_variants(crop_model, crop):
    """Get available variants for a crop model/crop combo
    
    Args:
        crop_model (str): Crop model name
        crop (str): Crop name
    
    Returns:
        list: Available variants ['A0'] or ['A0', 'A1']
    """
    if crop_model not in FILE_AVAILABILITY:
        return []
    
    return FILE_AVAILABILITY[crop_model].get(crop, [])


def list_all_files():
    """Generate list of all available files in the catalog
    
    Returns:
        list: List of (crop_model, crop, variant, filename, url) tuples
    """
    files = []
    for model in CROP_MODELS:
        for crop in FILE_AVAILABILITY[model]:
            for variant in FILE_AVAILABILITY[model][crop]:
                filename = get_filename(model, crop, variant)
                url = get_download_url(model, crop, variant)
                files.append((model, crop, variant, filename, url))
    
    return files


def get_statistics():
    """Get summary statistics about available data
    
    Returns:
        dict: Statistics including total files, models, crops, variants
    """
    total_files = 0
    for model in CROP_MODELS:
        for crop in FILE_AVAILABILITY[model]:
            total_files += len(FILE_AVAILABILITY[model][crop])
    
    return {
        'total_files': total_files,
        'num_models': len(CROP_MODELS),
        'num_crops': len(CROPS),
        'total_repo_size_gb': 7.4,
        'models': CROP_MODELS,
        'crops': CROPS
    }
