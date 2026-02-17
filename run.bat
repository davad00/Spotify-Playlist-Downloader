@echo off
echo Starting Spotify Playlist Downloader...
echo.

REM Check uv
uv --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: uv not found! Please install uv first.
    echo Visit: https://docs.astral.sh/uv/getting-started/installation/
    pause
    exit /b 1
)

REM Run with inline dependencies
uv run --with spotipy --with yt-dlp --with customtkinter --with pillow main_ctk.py
