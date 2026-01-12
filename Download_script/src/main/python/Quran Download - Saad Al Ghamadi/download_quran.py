#!/usr/bin/env python3
"""
Simple script to download MP3 files from https://server7.mp3quran.net/s_gmd/
Uses only standard library - no external dependencies needed

run using python3 download_quran.py
"""

import os
import urllib.request
import urllib.error
from pathlib import Path
import time

def download_file(url, output_dir):
    """Download a single file from the given URL"""
    try:
        filename = url.split('/')[-1]
        output_path = os.path.join(output_dir, filename)
        
        # Skip if file already exists
        if os.path.exists(output_path):
            print(f"File already exists: {filename}")
            return True
        
        print(f"Downloading: {filename}...")
        
        # Download the file
        urllib.request.urlretrieve(url, output_path)
        
        print(f"Successfully downloaded: {filename}")
        return True
        
    except urllib.error.HTTPError as e:
        if e.code != 404:  # Only print if not "file not found"
            print(f"Error downloading {url}: HTTP {e.code}")
        return False
    except Exception as e:
        print(f"Error downloading {url}: {str(e)}")
        return False

def main():
    """Main function"""
    base_url = "https://server7.mp3quran.net/s_gmd/"
    output_dir = "quran_downloads"
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    print("=== Quran MP3 Downloader ===")
    print(f"Source: {base_url}")
    print(f"Output directory: {output_dir}")
    print()
    
    successful = 0
    failed = 0
    
    # Try downloading files 1-114 (Quran chapters)
    for num in range(1, 115):
        # Try different naming patterns
        patterns = [
            f"{num:03d}.mp3",  # 001.mp3
            f"{num}.mp3",      # 1.mp3
        ]
        
        downloaded = False
        for pattern in patterns:
            url = base_url + pattern
            if download_file(url, output_dir):
                successful += 1
                downloaded = True
                break
        
        if not downloaded:
            failed += 1
        
        # Small delay between files
        time.sleep(0.5)
    
    print(f"\n=== Download Summary ===")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Files saved in: {os.path.abspath(output_dir)}")

if __name__ == "__main__":
    main()