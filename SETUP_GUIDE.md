# Setup Guide for Users

## SETUP_GUIDE.md

### 1. FFmpeg (No longer needed!)
**FFmpeg is now bundled with the application!** No separate installation required.

### 2. Spotify API Credentials (Required)

1. Go to https://developer.spotify.com/dashboard
2. Log in with your Spotify account
3. Click "Create an App"
4. Fill in:
   - App name: "My Playlist Downloader" (or any name)
   - App description: "Personal playlist downloader"
   - Redirect URI: Leave empty
5. Click "Create"
6. Copy your **Client ID** and **Client Secret**
7. Paste them in the Settings tab of the application

### 3. YouTube Cookies (Optional)

For better download success rates, especially with age-restricted content:

1. Install a browser extension like "Get cookies.txt"
2. Go to youtube.com and make sure you're logged in
3. Export cookies using the extension
4. Save as `youtube_cookies.txt`
5. Configure the path in Settings tab

## First Time Setup

1. Launch SpotifyDownloader.exe
2. Go to Settings tab
3. Enter your Spotify Client ID and Client Secret
4. (Optional) Set YouTube cookies file path
5. Click "Save Settings"
6. Go to Download tab and start downloading!

## Usage

### Download Playlist
1. Copy a Spotify playlist URL
2. Paste it in the "Playlist URL" field
3. Select download folder
4. Enable/disable auto-rename
5. Click "Start Download"

### Rename Files
1. Go to Rename Files tab
2. Select folder with downloaded MP3s
3. Click "Rename Files"
4. Select playlist if multiple are cached
5. Files will be renamed with order numbers (001, 002, etc.)

## Troubleshooting

### "FFmpeg not found"
- This should not happen as FFmpeg is bundled
- If you see this error, try reinstalling the application

### "Invalid credentials"
- Double-check your Spotify API credentials
- Make sure you copied both Client ID and Secret correctly

### Downloads failing
- Try adding YouTube cookies file
- Check your internet connection
- Some videos may be region-restricted

### "No cached playlists" when renaming
- Download a playlist first
- The app caches playlist data for 24 hours

## Tips

- Enable auto-rename to automatically organize files after download
- Downloaded files are cached to avoid re-downloading
- Playlist data is cached for 24 hours for faster operations
- Failed downloads are logged for retry

## Support

For issues or questions, check the README.md file or create an issue on the project repository.
