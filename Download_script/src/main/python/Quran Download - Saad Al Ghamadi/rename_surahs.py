#!/usr/bin/env python3
"""
Script to rename Quran MP3 files by appending Surah names
Renames files like 001.mp3 to 001_Al-Fatihah.mp3
dry run : python3 rename_surahs.py --dry-run
run : python3 rename_surahs.py
"""

import os
from pathlib import Path

# List of all 114 Surah names in order
SURAH_NAMES = [
    "Al-Fatihah", "Al-Baqarah", "Aal-E-Imran", "An-Nisa", "Al-Maidah",
    "Al-Anam", "Al-Araf", "Al-Anfal", "At-Tawbah", "Yunus",
    "Hud", "Yusuf", "Ar-Rad", "Ibrahim", "Al-Hijr",
    "An-Nahl", "Al-Isra", "Al-Kahf", "Maryam", "Ta-Ha",
    "Al-Anbiya", "Al-Hajj", "Al-Muminun", "An-Nur", "Al-Furqan",
    "Ash-Shuara", "An-Naml", "Al-Qasas", "Al-Ankabut", "Ar-Rum",
    "Luqman", "As-Sajdah", "Al-Ahzab", "Saba", "Fatir",
    "Ya-Sin", "As-Saffat", "Sad", "Az-Zumar", "Ghafir",
    "Fussilat", "Ash-Shura", "Az-Zukhruf", "Ad-Dukhan", "Al-Jathiyah",
    "Al-Ahqaf", "Muhammad", "Al-Fath", "Al-Hujurat", "Qaf",
    "Adh-Dhariyat", "At-Tur", "An-Najm", "Al-Qamar", "Ar-Rahman",
    "Al-Waqiah", "Al-Hadid", "Al-Mujadila", "Al-Hashr", "Al-Mumtahanah",
    "As-Saff", "Al-Jumuah", "Al-Munafiqun", "At-Taghabun", "At-Talaq",
    "At-Tahrim", "Al-Mulk", "Al-Qalam", "Al-Haqqah", "Al-Maarij",
    "Nuh", "Al-Jinn", "Al-Muzzammil", "Al-Muddaththir", "Al-Qiyamah",
    "Al-Insan", "Al-Mursalat", "An-Naba", "An-Naziat", "Abasa",
    "At-Takwir", "Al-Infitar", "Al-Mutaffifin", "Al-Inshiqaq", "Al-Buruj",
    "At-Tariq", "Al-Ala", "Al-Ghashiyah", "Al-Fajr", "Al-Balad",
    "Ash-Shams", "Al-Lail", "Ad-Duha", "Ash-Sharh", "At-Tin",
    "Al-Alaq", "Al-Qadr", "Al-Bayyinah", "Az-Zalzalah", "Al-Adiyat",
    "Al-Qariah", "At-Takathur", "Al-Asr", "Al-Humazah", "Al-Fil",
    "Quraysh", "Al-Maun", "Al-Kawthar", "Al-Kafirun", "An-Nasr",
    "Al-Masad", "Al-Ikhlas", "Al-Falaq", "An-Nas"
]

def rename_files(directory="quran_downloads", dry_run=False):
    """
    Rename MP3 files by appending Surah names
    
    Args:
        directory: Directory containing the MP3 files
        dry_run: If True, only show what would be renamed without actually renaming
    """
    if not os.path.exists(directory):
        print(f"Error: Directory '{directory}' not found!")
        return
    
    print(f"=== Renaming files in: {directory} ===")
    if dry_run:
        print("(DRY RUN - no files will be actually renamed)")
    print()
    
    renamed_count = 0
    skipped_count = 0
    error_count = 0
    
    # Get all files in directory
    files = sorted(os.listdir(directory))
    
    for filename in files:
        # Skip if not an MP3 file
        if not filename.lower().endswith('.mp3'):
            continue
        
        # Extract the number from filename
        try:
            # Try to get number from filename (e.g., "001.mp3" or "1.mp3")
            base_name = os.path.splitext(filename)[0]
            
            # Handle both "001" and "1" formats
            surah_number = int(base_name)
            
            # Check if valid Surah number (1-114)
            if surah_number < 1 or surah_number > 114:
                print(f"Skipping '{filename}': Invalid Surah number ({surah_number})")
                skipped_count += 1
                continue
            
            # Get the Surah name
            surah_name = SURAH_NAMES[surah_number - 1]  # -1 because list is 0-indexed
            
            # Create new filename: number_SurahName.mp3
            new_filename = f"{surah_number:03d}_{surah_name}.mp3"
            
            # Check if already renamed
            if filename == new_filename:
                print(f"Already renamed: {filename}")
                skipped_count += 1
                continue
            
            old_path = os.path.join(directory, filename)
            new_path = os.path.join(directory, new_filename)
            
            # Check if target file already exists
            if os.path.exists(new_path):
                print(f"Target already exists: {new_filename}")
                skipped_count += 1
                continue
            
            print(f"Renaming: {filename} → {new_filename}")
            
            if not dry_run:
                os.rename(old_path, new_path)
            
            renamed_count += 1
            
        except ValueError:
            print(f"Skipping '{filename}': Cannot extract Surah number")
            skipped_count += 1
        except Exception as e:
            print(f"Error renaming '{filename}': {str(e)}")
            error_count += 1
    
    print()
    print("=== Summary ===")
    print(f"Renamed: {renamed_count}")
    print(f"Skipped: {skipped_count}")
    print(f"Errors: {error_count}")

def main():
    """Main function"""
    import sys
    
    # Check if user wants dry run
    dry_run = False
    directory = "quran_downloads"
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--dry-run" or sys.argv[1] == "-d":
            dry_run = True
        else:
            directory = sys.argv[1]
    
    if len(sys.argv) > 2:
        if sys.argv[2] == "--dry-run" or sys.argv[2] == "-d":
            dry_run = True
    
    rename_files(directory, dry_run)
    
    if dry_run:
        print("\nTo actually rename files, run without --dry-run flag")

if __name__ == "__main__":
    main()