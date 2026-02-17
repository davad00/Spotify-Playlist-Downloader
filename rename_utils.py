import os
import re
import json
from pathlib import Path

def normalize_name(name):
    """Normalize track name for matching"""
    normalized = re.sub(r'[^a-z0-9]', '', name.lower())
    return normalized

def parse_track_name(track_name):
    """Extract artist and title from 'Artist - Title' format"""
    parts = track_name.split(' - ', 1)
    if len(parts) == 2:
        artist, title = parts
        title_clean = re.sub(r'\s*\(.*?\)\s*', '', title).strip()
        title_clean = re.sub(r'\s*\[.*?\]\s*', '', title_clean).strip()
        title_clean = re.sub(r'\s+(feat|ft|with)\.?\s+.*', '', title_clean, flags=re.IGNORECASE).strip()
        return artist, title_clean
    return None, None

def find_matching_file(track_name, files):
    """Find the MP3 file that matches the track name"""
    artist, title = parse_track_name(track_name)
    if not artist or not title:
        return None
    
    artist_norm = normalize_name(artist)
    title_norm = normalize_name(title)
    
    for filename in files:
        if not filename.lower().endswith('.mp3'):
            continue
        
        if re.match(r'^\d+\s*[-_.]', filename):
            continue
        
        file_norm = normalize_name(filename.replace('.mp3', ''))
        
        if artist_norm in file_norm and title_norm in file_norm:
            return filename
    
    return None

def load_playlist_cache():
    """Load all cached playlists"""
    cache_dir = Path.home() / ".spotify_dl_cache"
    
    if not cache_dir.exists():
        return []
    
    playlists = []
    for cache_file in cache_dir.glob("*.json"):
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                playlists.append({
                    'id': data['playlist_id'],
                    'tracks': data['tracks'],
                    'count': len(data['tracks'])
                })
        except:
            pass
    
    return playlists

def rename_files(folder, tracks, log_callback):
    """Rename files to match playlist order"""
    try:
        files = os.listdir(folder)
    except Exception as e:
        log_callback(f"ERROR: {e}")
        return 0, 0, 0
    
    padding = len(str(len(tracks)))
    renamed = 0
    not_found = 0
    already_numbered = 0
    
    for i, track in enumerate(tracks, 1):
        prefix = f"{i:0{padding}d}"
        
        # Check if already numbered
        already_has_prefix = False
        for filename in files:
            if filename.startswith(prefix) and filename.lower().endswith('.mp3'):
                already_has_prefix = True
                log_callback(f"[{prefix}] {track[:50]} - Already numbered")
                already_numbered += 1
                break
        
        if already_has_prefix:
            continue
        
        # Find matching file
        matching_file = find_matching_file(track, files)
        
        if matching_file:
            old_path = os.path.join(folder, matching_file)
            new_filename = f"{prefix} - {matching_file}"
            new_path = os.path.join(folder, new_filename)
            
            try:
                os.rename(old_path, new_path)
                log_callback(f"[{prefix}] {track[:50]} ✓")
                renamed += 1
                
                files.remove(matching_file)
                files.append(new_filename)
            except Exception as e:
                log_callback(f"[{prefix}] {track[:50]} - Error: {e}")
                not_found += 1
        else:
            log_callback(f"[{prefix}] {track[:50]} - Not found")
            not_found += 1
    
    return renamed, already_numbered, not_found
