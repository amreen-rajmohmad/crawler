#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script to download Quran audio files from emaanlibrary.com
With file selection - keeps original filenames

run using  python3 download_quranurdu.py
"""

import os
from pathlib import Path
import time
import re
from html.parser import HTMLParser
import urllib.request
import urllib.error
import urllib.parse

class AudioLinkParser(HTMLParser):
    """Parse HTML to find audio links"""
    def __init__(self):
        super().__init__()
        self.audio_links = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)

        if tag == 'audio' and 'src' in attrs_dict:
            self.audio_links.append(attrs_dict['src'])
        elif tag == 'source' and 'src' in attrs_dict:
            self.audio_links.append(attrs_dict['src'])
        elif tag == 'a' and 'href' in attrs_dict:
            href = attrs_dict['href']
            if any(href.lower().endswith(ext) for ext in ['.mp3', '.wav', '.ogg', '.m4a', '.aac']):
                self.audio_links.append(href)

def fetch_page_content(url):
    """Fetch the HTML content of a page"""
    try:
        print("Fetching page content...")

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read().decode('utf-8', errors='ignore')
            return content
    except Exception as e:
        print(f"Error fetching page: {e}")
        return None

def find_audio_links(url):
    """Find all audio links on the page"""
    content = fetch_page_content(url)

    if not content:
        return []

    parser = AudioLinkParser()
    try:
        parser.feed(content)
    except:
        pass

    additional_links = []
    mp3_pattern = r'(?:href|src)=["\']([^"\']*\.(?:mp3|MP3)[^"\']*)["\']'
    additional_links.extend(re.findall(mp3_pattern, content))

    data_pattern = r'data-[^=]*=["\']([^"\']*\.(?:mp3|MP3)[^"\']*)["\']'
    additional_links.extend(re.findall(data_pattern, content))

    all_links = list(set(parser.audio_links + additional_links))

    base_url = '/'.join(url.split('/')[:3])
    absolute_links = []
    for link in all_links:
        if link.startswith('http'):
            absolute_links.append(link)
        elif link.startswith('//'):
            absolute_links.append('https:' + link)
        elif link.startswith('/'):
            absolute_links.append(base_url + link)
        else:
            page_base = '/'.join(url.split('/')[:-1])
            absolute_links.append(page_base + '/' + link)

    return absolute_links

def sanitize_filename(filename):
    """Clean filename while keeping as much as possible"""
    # Only replace truly invalid characters for filesystems
    invalid_chars = '<>:"|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')

    # Replace path separators
    filename = filename.replace('\\', '_').replace('/', '_')

    # Remove leading/trailing spaces and dots
    filename = filename.strip('. ')

    # If empty after sanitization, use hash
    if not filename:
        filename = f"audio_{abs(hash(filename)) % 100000}.mp3"

    return filename

def download_file_manual(url, output_path):
    """Download file manually with chunking"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    url_parts = urllib.parse.urlparse(url)
    url_encoded = urllib.parse.urlunparse((
        url_parts.scheme,
        url_parts.netloc,
        urllib.parse.quote(url_parts.path.encode('utf-8'), safe='/'),
        url_parts.params,
        urllib.parse.quote(url_parts.query.encode('utf-8') if url_parts.query else '', safe='=&'),
        url_parts.fragment
    ))

    req = urllib.request.Request(url_encoded, headers=headers)

    with urllib.request.urlopen(req, timeout=30) as response:
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        chunk_size = 8192

        with open(output_path, 'wb') as f:
            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break

                f.write(chunk)
                downloaded += len(chunk)

                if total_size > 0:
                    percent = (downloaded / total_size) * 100
                    mb_down = downloaded / (1024 * 1024)
                    mb_total = total_size / (1024 * 1024)
                    print(f"\r  Progress: {percent:.1f}% ({mb_down:.1f}/{mb_total:.1f} MB)", end='')
                else:
                    mb_down = downloaded / (1024 * 1024)
                    print(f"\r  Downloaded: {mb_down:.1f} MB", end='')

        print()

def download_file(url, output_dir):
    """Download a single file keeping original filename"""
    try:
        # Get original filename from URL
        original_filename = url.split('/')[-1].split('?')[0]

        # Decode URL-encoded filename
        original_filename = urllib.parse.unquote(original_filename)

        # Sanitize but keep original name
        safe_filename = sanitize_filename(original_filename)

        output_path = os.path.join(output_dir, safe_filename)

        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"Already exists: {safe_filename} ({size_mb:.1f} MB)")
            return True

        print(f"Downloading: {safe_filename}")

        download_file_manual(url, output_path)

        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"Success: {safe_filename} ({size_mb:.1f} MB)")
            return True
        else:
            print(f"Failed: File is empty")
            if os.path.exists(output_path):
                os.remove(output_path)
            return False

    except Exception as e:
        print(f"Error: {e}")
        return False

def select_files_to_download(audio_links):
    """Let user select which files to download"""
    print("\n" + "="*60)
    print("FOUND AUDIO FILES:")
    print("="*60)

    for i, link in enumerate(audio_links, 1):
        filename = link.split('/')[-1].split('?')[0]
        filename = urllib.parse.unquote(filename)
        print(f"{i:3d}. {filename}")

    print("\n" + "="*60)
    print("SELECT FILES TO DOWNLOAD:")
    print("="*60)
    print("Options:")
    print("  1. Download all files")
    print("  2. Download only Surah files (exclude intro/outro)")
    print("  3. Manually select files to download")
    print("  4. Manually select files to EXCLUDE")
    print()

    choice = input("Enter your choice (1-4): ").strip()

    if choice == '1':
        return list(range(len(audio_links)))

    elif choice == '2':
        print("\nHow many Surah files are there? (default: 114): ", end='')
        try:
            num_surahs = int(input().strip() or "114")
        except:
            num_surahs = 114

        if len(audio_links) <= num_surahs:
            return list(range(len(audio_links)))

        print("\nWhich files are NOT surahs?")
        print("  1. First file only")
        print("  2. Last file only")
        print("  3. First and last files")
        print("  4. First two files")
        print("  5. Last two files")

        exclude_choice = input("Enter choice (1-5): ").strip()

        indices = list(range(len(audio_links)))

        if exclude_choice == '1':
            indices = indices[1:]
        elif exclude_choice == '2':
            indices = indices[:-1]
        elif exclude_choice == '3':
            indices = indices[1:-1]
        elif exclude_choice == '4':
            indices = indices[2:]
        elif exclude_choice == '5':
            indices = indices[:-2]

        return indices

    elif choice == '3':
        print("\nEnter file numbers to download (e.g., 1,2,3 or 1-5 or 1,3-5,7):")
        selection = input("Selection: ").strip()
        return parse_selection(selection, len(audio_links))

    elif choice == '4':
        print("\nEnter file numbers to EXCLUDE (e.g., 1,2 or 1,116):")
        selection = input("Exclude: ").strip()
        exclude_indices = set(parse_selection(selection, len(audio_links)))
        all_indices = set(range(len(audio_links)))
        return sorted(list(all_indices - exclude_indices))

    else:
        print("Invalid choice, downloading all files")
        return list(range(len(audio_links)))

def parse_selection(selection, max_num):
    """Parse user selection string like '1,2,5-10,15'"""
    indices = []
    parts = selection.split(',')

    for part in parts:
        part = part.strip()
        if '-' in part:
            try:
                start, end = part.split('-')
                start = int(start.strip()) - 1
                end = int(end.strip()) - 1
                indices.extend(range(start, end + 1))
            except:
                pass
        else:
            try:
                num = int(part.strip()) - 1
                if 0 <= num < max_num:
                    indices.append(num)
            except:
                pass

    return sorted(list(set(indices)))

def main():
    """Main function"""
    url = "https://www.emaanlibrary.com/lecture/audio-complete-quran-with-urdu-translation/"
    output_dir = "Quran Download - Emaan Library"

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    print("=== Emaan Library Quran Downloader ===")
    print(f"Output directory: {output_dir}")
    print()

    print("Searching for audio files...")
    audio_links = find_audio_links(url)

    if not audio_links:
        print("\nNo audio files found.")
        return

    # Let user select files
    selected_indices = select_files_to_download(audio_links)

    if not selected_indices:
        print("\nNo files selected. Exiting.")
        return

    selected_links = [audio_links[i] for i in selected_indices]

    print(f"\n{'='*60}")
    print(f"READY TO DOWNLOAD {len(selected_links)} FILES")
    print("="*60)

    response = input("Proceed? (yes/no): ").strip().lower()

    if response not in ['yes', 'y']:
        print("Cancelled")
        return

    print("\nDownloading...\n")

    successful = 0
    failed = 0

    for i, link in enumerate(selected_links, 1):
        print(f"[{i}/{len(selected_links)}]")
        if download_file(link, output_dir):
            successful += 1
        else:
            failed += 1
        print()

        if i < len(selected_links):
            time.sleep(1)

    print("="*60)
    print("=== Summary ===")
    print(f"Total selected: {len(selected_links)}")
    print(f"Success: {successful}")
    print(f"Failed: {failed}")
    print(f"Location: {os.path.abspath(output_dir)}")

if __name__ == "__main__":
    main()