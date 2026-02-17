"""
Download FFmpeg binaries for bundling with the application
"""
import urllib.request
import zipfile
import os
import shutil
from pathlib import Path

def download_ffmpeg():
    """Download FFmpeg essentials build for Windows"""
    print("Downloading FFmpeg...")
    
    # FFmpeg essentials build (smaller, includes ffmpeg.exe and ffprobe.exe)
    url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    
    zip_path = "ffmpeg.zip"
    
    # Download
    print(f"Downloading from {url}")
    urllib.request.urlretrieve(url, zip_path)
    print("Download complete!")
    
    # Extract
    print("Extracting...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall("ffmpeg_temp")
    
    # Find the bin folder (it's nested in a versioned folder)
    ffmpeg_dir = None
    for item in os.listdir("ffmpeg_temp"):
        if item.startswith("ffmpeg-"):
            ffmpeg_dir = os.path.join("ffmpeg_temp", item, "bin")
            break
    
    if not ffmpeg_dir or not os.path.exists(ffmpeg_dir):
        print("ERROR: Could not find FFmpeg bin folder")
        return False
    
    # Create ffmpeg folder in project
    os.makedirs("ffmpeg", exist_ok=True)
    
    # Copy only the executables we need
    for exe in ["ffmpeg.exe", "ffprobe.exe"]:
        src = os.path.join(ffmpeg_dir, exe)
        dst = os.path.join("ffmpeg", exe)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"Copied {exe}")
    
    # Cleanup
    print("Cleaning up...")
    os.remove(zip_path)
    shutil.rmtree("ffmpeg_temp")
    
    print("\n✅ FFmpeg downloaded successfully!")
    print("Files are in the 'ffmpeg' folder")
    return True

if __name__ == "__main__":
    download_ffmpeg()
