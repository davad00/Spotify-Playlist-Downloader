@echo off
setlocal enabledelayedexpansion

REM Change to script directory
cd /d "%~dp0"

echo ========================================
echo   Spotify Playlist Downloader - Build
echo ========================================
echo.

REM Check uv
uv --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: uv not found! Please install uv first.
    echo Visit: https://docs.astral.sh/uv/getting-started/installation/
    pause
    exit /b 1
)

REM Download FFmpeg if not present
if not exist ffmpeg\ffmpeg.exe (
    echo [1/5] Downloading FFmpeg...
    
    REM Try different Python aliases
    set PYTHON_CMD=
    
    py --version >nul 2>&1
    if not errorlevel 1 (
        set PYTHON_CMD=py
        goto :python_found
    )
    
    python --version >nul 2>&1
    if not errorlevel 1 (
        set PYTHON_CMD=python
        goto :python_found
    )
    
    python3 --version >nul 2>&1
    if not errorlevel 1 (
        set PYTHON_CMD=python3
        goto :python_found
    )
    
    echo ERROR: Python not found! Please install Python first.
    echo Visit: https://www.python.org/downloads/
    pause
    exit /b 1
    
    :python_found
    echo Using Python: !PYTHON_CMD!
    !PYTHON_CMD! "%~dp0download_ffmpeg.py"
    if errorlevel 1 (
        echo ERROR: Failed to download FFmpeg
        pause
        exit /b 1
    )
    echo.
) else (
    echo [1/5] FFmpeg already downloaded, skipping...
    echo.
)

REM Install build dependencies
echo [2/5] Installing dependencies with uv...
uv pip install --system spotipy yt-dlp customtkinter pillow pyinstaller
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

REM Clean previous build
echo [3/5] Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist SpotifyDownloader.spec del SpotifyDownloader.spec
echo.

REM Build executable with FFmpeg bundled
echo [4/5] Building executable with bundled FFmpeg...
pyinstaller --onefile --windowed ^
    --name "SpotifyPlaylistDownloader" ^
    --add-data "rename_utils.py;." ^
    --add-data "ffmpeg;ffmpeg" ^
    --version-file "version_info.txt" ^
    --clean ^
    main_ctk.py

if errorlevel 1 (
    echo ERROR: Build failed
    pause
    exit /b 1
)
echo.

REM Create release folder
echo [5/5] Creating release package...
if not exist release mkdir release
copy dist\SpotifyPlaylistDownloader.exe release\
copy README.md release\
copy LICENSE release\
copy SETUP_GUIDE.md release\

echo.
echo ========================================
echo  BUILD COMPLETE!
echo ========================================
echo.
echo Executable: release\SpotifyPlaylistDownloader.exe
echo Size: ~100MB (includes FFmpeg)
echo.
echo IMPORTANT NOTES:
echo 1. FFmpeg is now BUNDLED - no installation needed!
echo 2. Users need to get Spotify API credentials
echo 3. Optional: YouTube cookies for better success
echo.
echo Next steps:
echo - Test the exe in release folder
echo - Create installer with Inno Setup (optional)
echo - Distribute!
echo.
pause
