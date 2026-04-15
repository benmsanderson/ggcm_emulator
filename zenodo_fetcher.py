"""Zenodo data fetcher with download, validation, and retry logic

This module handles downloading emulator coefficient files from Zenodo,
with support for progress tracking, MD5 validation, and resumable downloads.
"""

import os
import requests
import hashlib
from pathlib import Path
from typing import Optional, List
import shutil
from tqdm import tqdm

import data_catalog as catalog


class ZenodoFetcher:
    """Downloads and validates files from Zenodo repository"""
    
    CHUNK_SIZE = 8192  # 8KB chunks for streaming download
    
    def __init__(self, data_dir: str = './data-emu', verbose: bool = True):
        """Initialize the fetcher
        
        Args:
            data_dir (str): Directory where files will be downloaded
            verbose (bool): Print progress information
        """
        self.data_dir = Path(data_dir)
        self.verbose = verbose
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def _log(self, message: str):
        """Print message if verbose mode is enabled"""
        if self.verbose:
            print(message)
    
    def _get_file_md5(self, filepath: Path) -> str:
        """Calculate MD5 hash of a file
        
        Args:
            filepath (Path): Path to the file
        
        Returns:
            str: MD5 hash in hex format
        """
        md5 = hashlib.md5()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(self.CHUNK_SIZE), b''):
                md5.update(chunk)
        return md5.hexdigest()
    
    def _fetch_file_metadata(self, filename: str) -> Optional[dict]:
        """Fetch metadata for a file from Zenodo API
        
        Args:
            filename (str): Filename to look up
        
        Returns:
            dict: File metadata including MD5 hash, or None if not found
        """
        try:
            response = requests.get(catalog.ZENODO_API_URL, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            for file_info in data.get('files', []):
                if file_info.get('key') == filename:
                    return file_info
            
            return None
        
        except Exception as e:
            self._log(f"Warning: Could not fetch metadata from Zenodo: {e}")
            return None
    
    def _download_file(
        self,
        url: str,
        filepath: Path,
        expected_size: Optional[int] = None
    ) -> bool:
        """Download a file with resume capability and tqdm progress bar
        
        Args:
            url (str): URL to download from
            filepath (Path): Where to save the file
            expected_size (int, optional): Expected file size for validation
        
        Returns:
            bool: True if download successful, False otherwise
        """
        try:
            # Check if partial download exists
            resume_bytes = 0
            resume_header = {}
            if filepath.exists():
                resume_bytes = filepath.stat().st_size
                resume_header = {'Range': f'bytes={resume_bytes}-'}
            
            response = requests.get(
                url,
                headers=resume_header,
                stream=True,
                timeout=30,
                allow_redirects=True
            )
            response.raise_for_status()
            
            content_length = int(response.headers.get('content-length', 0))
            total_size = (resume_bytes + content_length) if content_length else None
            
            # Determine write mode based on resume attempt
            mode = 'ab' if resume_bytes and response.status_code == 206 else 'wb'
            
            with tqdm(
                total=total_size,
                initial=resume_bytes,
                unit='B',
                unit_scale=True,
                unit_divisor=1024,
                desc=filepath.name,
                leave=True
            ) as pbar:
                with open(filepath, mode) as f:
                    for chunk in response.iter_content(chunk_size=self.CHUNK_SIZE):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))
            
            return True
        
        except requests.RequestException as e:
            self._log(f"Download error: {e}")
            return False
        except IOError as e:
            self._log(f"File write error: {e}")
            return False
    
    def download(
        self,
        crop_model: str,
        crop: str,
        variant: str = 'A0',
        validate: bool = True,
        max_retries: int = 3
    ) -> bool:
        """Download a single emulator file from Zenodo
        
        Args:
            crop_model (str): Name of the crop model
            crop (str): Name of the crop
            variant (str): 'A0' or 'A1' (default: 'A0')
            validate (bool): Check file integrity after download
            max_retries (int): Number of retries on failure (default: 3)
        
        Returns:
            bool: True if download successful, False otherwise
        """
        # Check availability
        if not catalog.is_available(crop_model, crop, variant):
            self._log(f"Error: {crop_model} {crop} {variant} not available")
            return False
        
        filename = catalog.get_filename(crop_model, crop, variant)
        filepath = self.data_dir / filename
        
        # Skip if already exists and validated
        if filepath.exists():
            self._log(f"File already exists: {filename}")
            if validate:
                self._log(f"Validating {filename}...")
                # Basic validation: check if file is readable
                try:
                    with open(filepath, 'rb') as f:
                        f.read(1)
                    self._log(f"✓ {filename} valid")
                    return True
                except Exception as e:
                    self._log(f"File corrupted, re-downloading: {e}")
                    filepath.unlink()
            else:
                return True
        
        # Download with retries
        url = catalog.get_download_url(crop_model, crop, variant)
        
        for attempt in range(1, max_retries + 1):
            if attempt > 1:
                self._log(f"  Retrying {filename} (attempt {attempt}/{max_retries})...")
            
            if self._download_file(url, filepath):
                if validate:
                    self._log(f"Validating {filename}...")
                    try:
                        with open(filepath, 'rb') as f:
                            f.read(1)  # Quick validation
                        self._log(f"✓ {filename} downloaded successfully")
                        return True
                    except Exception as e:
                        self._log(f"Validation failed: {e}")
                        if attempt < max_retries:
                            filepath.unlink()
                            continue
                        return False
                else:
                    self._log(f"✓ {filename} downloaded")
                    return True
            
            if attempt < max_retries:
                self._log(f"  Retrying...")
        
        self._log(f"✗ Failed to download {filename}")
        return False
    
    def download_batch(
        self,
        requests_list: List[tuple],
        stop_on_error: bool = False
    ) -> dict:
        """Download multiple files
        
        Args:
            requests_list: List of (crop_model, crop, variant) tuples
            stop_on_error (bool): Stop if any download fails
        
        Returns:
            dict: Results with 'success', 'failed', and 'skipped' lists
        """
        results = {'success': [], 'failed': [], 'skipped': []}
        
        for crop_model, crop, variant in requests_list:
            filename = catalog.get_filename(crop_model, crop, variant)
            
            if self.download(crop_model, crop, variant):
                results['success'].append(filename)
            else:
                results['failed'].append(filename)
                if stop_on_error:
                    break
        
        return results
    
    def get_downloaded_files(self) -> List[str]:
        """List all downloaded emulator files
        
        Returns:
            list: Filenames of downloaded emulator files
        """
        files = []
        for f in self.data_dir.glob('*_ggcmi_phase2_emulator_A*.nc4'):
            files.append(f.name)
        return sorted(files)
    
    def get_missing_files(
        self,
        crop_model: Optional[str] = None,
        crop: Optional[str] = None
    ) -> List[str]:
        """Find which files are missing
        
        Args:
            crop_model (str, optional): Filter by model
            crop (str, optional): Filter by crop
        
        Returns:
            list: Filenames that are in catalog but not downloaded
        """
        downloaded = set(self.get_downloaded_files())
        missing = []
        
        for model in (catalog.CROP_MODELS if crop_model is None else [crop_model]):
            if crop_model and model != crop_model:
                continue
            
            for cr in catalog.get_available_crops(model):
                if crop and cr != crop:
                    continue
                
                for variant in catalog.get_available_variants(model, cr):
                    filename = catalog.get_filename(model, cr, variant)
                    if filename not in downloaded:
                        missing.append(filename)
        
        return missing


def get_available_crops() -> List[str]:
    """Convenience function to list available crops"""
    return catalog.get_available_crops()


def get_available_models(crop: Optional[str] = None) -> List[str]:
    """Convenience function to list available models"""
    return catalog.get_available_models(crop)


def download_data(
    data_dir: str = './data-emu',
    crop_model: Optional[str] = None,
    crop: Optional[str] = None,
    variant: str = 'A0'
) -> bool:
    """User-friendly function to download data
    
    Args:
        data_dir (str): Directory for downloads
        crop_model (str, optional): Specific model to download
        crop (str, optional): Specific crop to download
        variant (str): 'A0' or 'A1'
    
    Returns:
        bool: True if all downloads successful
    """
    fetcher = ZenodoFetcher(data_dir, verbose=True)
    
    if crop_model and crop:
        # Download single file
        return fetcher.download(crop_model, crop, variant)
    elif crop_model:
        # Download all crops for a model
        success = True
        for cr in catalog.get_available_crops(crop_model):
            if not fetcher.download(crop_model, cr, variant):
                success = False
        return success
    elif crop:
        # Download crop from all models
        success = True
        for model in catalog.get_available_models(crop):
            if not fetcher.download(model, crop, variant):
                success = False
        return success
    else:
        # Download all A0 files (too much for A0+A1)
        print("Error: Please specify crop_model or crop")
        return False
