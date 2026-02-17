import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
import os
import sys
import threading
from pathlib import Path
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import yt_dlp
import re
from datetime import datetime
from theme import apply_modern_style, COLORS, FONTS

class ModernScrolledText(tk.Frame):
    """Custom scrolled text widget with modern styling"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS['bg_medium'])
        
        # Create text widget
        self.text = tk.Text(self,
                           bg=COLORS['bg_medium'],
                           fg=COLORS['text_primary'],
                           insertbackground=COLORS['text_primary'],
                           selectbackground=COLORS['accent'],
                           selectforeground='white',
                           relief='flat',
                           borderwidth=0,
                           font=FONTS['mono'],
                           **kwargs)
        
        # Create scrollbar
        scrollbar = tk.Scrollbar(self, command=self.text.yview,
                                bg=COLORS['bg_medium'],
                                troughcolor=COLORS['bg_dark'],
                                activebackground=COLORS['accent'])
        self.text.configure(yscrollcommand=scrollbar.set)
        
        # Pack widgets
        scrollbar.pack(side='right', fill='y')
        self.text.pack(side='left', fill='both', expand=True)
    
    def insert(self, *args, **kwargs):
        self.text.insert(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        self.text.delete(*args, **kwargs)
    
    def see(self, *args, **kwargs):
        self.text.see(*args, **kwargs)
    
    def update(self):
        self.text.update()

class SpotifyDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Spotify Playlist Downloader")
        self.root.geometry("900x750")
        self.root.resizable(True, True)
        
        # Apply modern theme
        self.style = apply_modern_style(root)
        
        # Config file path
        self.config_file = Path.home() / ".spotify_dl_gui" / "config.json"
        self.config_file.parent.mkdir(exist_ok=True)
        
        # Load config
        self.config = self.load_config()
        
        # Download state
        self.is_downloading = False
        self.stop_download = False
        
        self.create_widgets()
        self.load_settings()
    
    def load_config(self):
        """Load configuration from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {
            'client_id': '',
            'client_secret': '',
            'cookies_file': '',
            'download_folder': str(Path.home() / 'Music' / 'Spotify_Downloads')
        }
    
    def save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save config: {e}")

    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Header
        header = tk.Frame(self.root, bg=COLORS['bg_dark'], height=80)
        header.pack(fill='x', padx=0, pady=0)
        header.pack_propagate(False)
        
        title_label = tk.Label(header,
                              text="🎵 Spotify Playlist Downloader",
                              font=FONTS['title'],
                              bg=COLORS['bg_dark'],
                              fg=COLORS['text_primary'])
        title_label.pack(pady=25)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=0, pady=0)
        
        # Tab 1: Download
        download_frame = ttk.Frame(notebook)
        notebook.add(download_frame, text='📥 Download')
        self.create_download_tab(download_frame)
        
        # Tab 2: Rename
        rename_frame = ttk.Frame(notebook)
        notebook.add(rename_frame, text='🔢 Rename Files')
        self.create_rename_tab(rename_frame)
        
        # Tab 3: Settings
        settings_frame = ttk.Frame(notebook)
        notebook.add(settings_frame, text='⚙️ Settings')
        self.create_settings_tab(settings_frame)
    
    def create_download_tab(self, parent):
        """Create download tab widgets"""
        parent.configure(style='TFrame')
        
        # Main container with padding
        container = ttk.Frame(parent)
        container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # URL input
        url_frame = ttk.LabelFrame(container, text="🔗 Playlist URL", padding=15)
        url_frame.pack(fill='x', pady=(0, 15))
        
        self.url_entry = ttk.Entry(url_frame, font=FONTS['body'])
        self.url_entry.pack(fill='x', pady=5)
        
        # Download folder
        folder_frame = ttk.LabelFrame(container, text="📁 Download Folder", padding=15)
        folder_frame.pack(fill='x', pady=(0, 15))
        
        folder_inner = ttk.Frame(folder_frame)
        folder_inner.pack(fill='x')
        
        self.folder_entry = ttk.Entry(folder_inner, font=FONTS['body'])
        self.folder_entry.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        ttk.Button(folder_inner, text="Browse", command=self.browse_folder).pack(side='right')
        
        # Download button
        button_frame = ttk.Frame(container)
        button_frame.pack(fill='x', pady=(0, 15))
        
        self.download_btn = ttk.Button(button_frame, text="▶ Start Download", 
                                       command=self.start_download,
                                       style='Accent.TButton')
        self.download_btn.pack(side='left', padx=(0, 10))
        
        self.stop_btn = ttk.Button(button_frame, text="⏹ Stop", 
                                   command=self.stop_download_process, 
                                   state='disabled')
        self.stop_btn.pack(side='left')
        
        # Progress
        progress_frame = ttk.LabelFrame(container, text="📊 Progress", padding=15)
        progress_frame.pack(fill='both', expand=True)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='determinate')
        self.progress_bar.pack(fill='x', pady=(5, 10))
        
        self.status_label = tk.Label(progress_frame, 
                                     text="Ready to download",
                                     font=FONTS['body'],
                                     bg=COLORS['bg_light'],
                                     fg=COLORS['text_secondary'],
                                     anchor='w')
        self.status_label.pack(fill='x', pady=(0, 10))
        
        # Log output
        self.log_text = ModernScrolledText(progress_frame, height=15)
        self.log_text.pack(fill='both', expand=True)

    
    def create_rename_tab(self, parent):
        """Create rename tab widgets"""
        parent.configure(style='TFrame')
        
        # Main container with padding
        container = ttk.Frame(parent)
        container.pack(fill='both', expand=True, padx=20, pady=20)
        
        info_label = tk.Label(container, 
                             text="Rename downloaded files to match playlist order",
                             font=FONTS['body'],
                             bg=COLORS['bg_dark'],
                             fg=COLORS['text_secondary'],
                             pady=10)
        info_label.pack(anchor='w')
        
        # Folder selection
        folder_frame = ttk.LabelFrame(container, text="📁 Music Folder", padding=15)
        folder_frame.pack(fill='x', pady=(0, 15))
        
        folder_inner = ttk.Frame(folder_frame)
        folder_inner.pack(fill='x')
        
        self.rename_folder_entry = ttk.Entry(folder_inner, font=FONTS['body'])
        self.rename_folder_entry.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        ttk.Button(folder_inner, text="Browse", command=self.browse_rename_folder).pack(side='right')
        
        # Rename button
        self.rename_btn = ttk.Button(container, text="🔢 Rename Files", 
                                     command=self.start_rename,
                                     style='Accent.TButton')
        self.rename_btn.pack(pady=(0, 15))
        
        # Log output
        log_frame = ttk.LabelFrame(container, text="📋 Log", padding=15)
        log_frame.pack(fill='both', expand=True)
        
        self.rename_log_text = ModernScrolledText(log_frame, height=20)
        self.rename_log_text.pack(fill='both', expand=True)
    
    def create_settings_tab(self, parent):
        """Create settings tab widgets"""
        parent.configure(style='TFrame')
        
        # Main container with padding
        container = ttk.Frame(parent)
        container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Spotify API settings
        spotify_frame = ttk.LabelFrame(container, text="🎵 Spotify API Credentials", padding=15)
        spotify_frame.pack(fill='x', pady=(0, 15))
        
        # Client ID
        id_container = ttk.Frame(spotify_frame)
        id_container.pack(fill='x', pady=(0, 10))
        
        tk.Label(id_container, text="Client ID:",
                font=FONTS['body'],
                bg=COLORS['bg_light'],
                fg=COLORS['text_primary'],
                width=15,
                anchor='w').pack(side='left', padx=(0, 10))
        
        self.client_id_entry = ttk.Entry(id_container, font=FONTS['body'])
        self.client_id_entry.pack(side='left', fill='x', expand=True)
        
        # Client Secret
        secret_container = ttk.Frame(spotify_frame)
        secret_container.pack(fill='x')
        
        tk.Label(secret_container, text="Client Secret:",
                font=FONTS['body'],
                bg=COLORS['bg_light'],
                fg=COLORS['text_primary'],
                width=15,
                anchor='w').pack(side='left', padx=(0, 10))
        
        self.client_secret_entry = ttk.Entry(secret_container, font=FONTS['body'], show='●')
        self.client_secret_entry.pack(side='left', fill='x', expand=True)
        
        # Info link
        info_container = ttk.Frame(spotify_frame)
        info_container.pack(fill='x', pady=(10, 0))
        
        info_link = tk.Label(info_container,
                            text="💡 Get credentials from: developer.spotify.com/dashboard",
                            font=FONTS['small'],
                            bg=COLORS['bg_light'],
                            fg=COLORS['info'],
                            cursor='hand2')
        info_link.pack(anchor='w')
        info_link.bind('<Button-1>', lambda e: self.open_url('https://developer.spotify.com/dashboard'))
        
        # Cookies file
        cookies_frame = ttk.LabelFrame(container, text="🍪 YouTube Cookies (Optional)", padding=15)
        cookies_frame.pack(fill='x', pady=(0, 15))
        
        cookies_inner = ttk.Frame(cookies_frame)
        cookies_inner.pack(fill='x')
        
        self.cookies_entry = ttk.Entry(cookies_inner, font=FONTS['body'])
        self.cookies_entry.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        ttk.Button(cookies_inner, text="Browse", command=self.browse_cookies).pack(side='right')
        
        cookies_info = tk.Label(cookies_frame,
                               text="For better download success rates, export your YouTube cookies",
                               font=FONTS['small'],
                               bg=COLORS['bg_light'],
                               fg=COLORS['text_muted'])
        cookies_info.pack(anchor='w', pady=(10, 0))
        
        # Save button
        ttk.Button(container, text="💾 Save Settings", 
                  command=self.save_settings,
                  style='Accent.TButton').pack(pady=(10, 0))
    
    def open_url(self, url):
        """Open URL in browser"""
        import webbrowser
        webbrowser.open(url)

    
    def browse_folder(self):
        """Browse for download folder"""
        folder = filedialog.askdirectory(title="Select Download Folder")
        if folder:
            self.folder_entry.delete(0, tk.END)
            self.folder_entry.insert(0, folder)
    
    def browse_rename_folder(self):
        """Browse for rename folder"""
        folder = filedialog.askdirectory(title="Select Music Folder")
        if folder:
            self.rename_folder_entry.delete(0, tk.END)
            self.rename_folder_entry.insert(0, folder)
    
    def browse_cookies(self):
        """Browse for cookies file"""
        file = filedialog.askopenfilename(
            title="Select Cookies File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file:
            self.cookies_entry.delete(0, tk.END)
            self.cookies_entry.insert(0, file)
    
    def load_settings(self):
        """Load settings into UI"""
        self.client_id_entry.insert(0, self.config.get('client_id', ''))
        self.client_secret_entry.insert(0, self.config.get('client_secret', ''))
        self.cookies_entry.insert(0, self.config.get('cookies_file', ''))
        self.folder_entry.insert(0, self.config.get('download_folder', ''))
    
    def save_settings(self):
        """Save settings from UI"""
        self.config['client_id'] = self.client_id_entry.get().strip()
        self.config['client_secret'] = self.client_secret_entry.get().strip()
        self.config['cookies_file'] = self.cookies_entry.get().strip()
        self.config['download_folder'] = self.folder_entry.get().strip()
        
        self.save_config()
        messagebox.showinfo("Success", "Settings saved successfully!")
    
    def log(self, message, text_widget=None):
        """Add message to log"""
        if text_widget is None:
            text_widget = self.log_text
        
        text_widget.insert(tk.END, message + '\n')
        text_widget.see(tk.END)
        text_widget.update()

    
    def parse_spotify_url(self, url):
        """Parse Spotify URL to get playlist ID"""
        clean_url = re.split(r'\?', url)[0]
        pattern = r'open\.spotify\.com/playlist/([a-zA-Z0-9]{22})'
        match = re.search(pattern, clean_url)
        if match:
            return match.group(1)
        return None
    
    def get_playlist_tracks(self, playlist_id, sp):
        """Get tracks from Spotify playlist"""
        cache_dir = Path.home() / ".spotify_dl_cache"
        cache_dir.mkdir(exist_ok=True)
        cache_file = cache_dir / f"{playlist_id}.json"
        
        # Check cache
        if cache_file.exists():
            import time
            cache_age = time.time() - cache_file.stat().st_mtime
            if cache_age < 86400:  # 24 hours
                self.log("Loading from cache...")
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                    return cache_data['tracks']
        
        # Fetch from Spotify
        self.log("Loading playlist from Spotify...")
        tracks = []
        results = sp.playlist_tracks(playlist_id)
        while results:
            for item in results['items']:
                track = item['track']
                if track and not track['is_local']:
                    artist = track['artists'][0]['name']
                    title = track['name']
                    tracks.append(f"{artist} - {title}")
            results = sp.next(results) if results['next'] else None
        
        # Save cache
        cache_data = {
            'playlist_id': playlist_id,
            'fetched_at': datetime.now().isoformat(),
            'tracks': tracks
        }
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)
        
        return tracks
    
    def download_track(self, track_name, download_path, cookies_file, downloaded_in_session):
        """Download a single track"""
        # Check if already exists (only check files that existed before this session)
        if os.path.exists(download_path):
            existing_files = os.listdir(download_path)
            parts = track_name.split(' - ', 1)
            if len(parts) == 2:
                artist, title = parts
                title_clean = re.sub(r'\s*\(.*?\)\s*', '', title).strip()
                title_clean = re.sub(r'\s*\[.*?\]\s*', '', title_clean).strip()
                title_clean = re.sub(r'\s+(feat|ft|with)\.?\s+.*', '', title_clean, flags=re.IGNORECASE).strip()
                
                artist_norm = re.sub(r'[^a-z0-9]', '', artist.lower())
                title_norm = re.sub(r'[^a-z0-9]', '', title_clean.lower())
                
                for existing in existing_files:
                    # Skip files downloaded in this session
                    if existing in downloaded_in_session:
                        continue
                    
                    if existing.lower().endswith('.mp3'):
                        existing_norm = re.sub(r'[^a-z0-9]', '', existing.lower())
                        if artist_norm in existing_norm and title_norm in existing_norm:
                            return 'skip'
        
        search_url = f"ytsearch1:{track_name}"
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(download_path, '%(artist)s - %(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320'
            }],
            'noplaylist': True,
            'quiet': True,
            'no_warnings': True,
        }
        
        if cookies_file and os.path.exists(cookies_file):
            ydl_opts['cookiefile'] = cookies_file
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([search_url])
            return True
        except Exception as e:
            error_msg = str(e).lower()
            if 'cookie' in error_msg or 'bot' in error_msg:
                return 'cookie_error'
            return False

    
    def download_worker(self, url, download_folder):
        """Worker thread for downloading"""
        try:
            # Validate settings
            client_id = self.config.get('client_id', '').strip()
            client_secret = self.config.get('client_secret', '').strip()
            
            if not client_id or not client_secret:
                self.log("ERROR: Spotify API credentials not set!")
                self.log("Please configure them in the Settings tab.")
                messagebox.showerror("Error", "Please configure Spotify API credentials in Settings tab")
                return
            
            # Parse URL
            playlist_id = self.parse_spotify_url(url)
            if not playlist_id:
                self.log("ERROR: Invalid Spotify playlist URL!")
                messagebox.showerror("Error", "Invalid Spotify playlist URL")
                return
            
            # Create Spotify client
            self.log("Connecting to Spotify...")
            sp = spotipy.Spotify(
                client_credentials_manager=SpotifyClientCredentials(client_id, client_secret)
            )
            
            # Get tracks
            tracks = self.get_playlist_tracks(playlist_id, sp)
            total = len(tracks)
            self.log(f"Found {total} tracks")
            
            # Create download folder
            os.makedirs(download_folder, exist_ok=True)
            
            # Get list of files before starting (to track what we download in this session)
            files_before = set(os.listdir(download_folder)) if os.path.exists(download_folder) else set()
            
            # Download tracks
            success, failed, skipped = 0, 0, 0
            cookies_file = self.config.get('cookies_file', '')
            
            for i, track in enumerate(tracks, 1):
                if self.stop_download:
                    self.log("\nDownload stopped by user")
                    break
                
                self.log(f"[{i}/{total}] {track}")
                self.status_label.config(text=f"Downloading: {track[:50]}...")
                
                # Get current files to track what was just downloaded
                files_now = set(os.listdir(download_folder)) if os.path.exists(download_folder) else set()
                downloaded_in_session = files_now - files_before
                
                result = self.download_track(track, download_folder, cookies_file, downloaded_in_session)
                
                if result == 'skip':
                    self.log("  ⏭️ Already exists")
                    skipped += 1
                elif result == 'cookie_error':
                    self.log("  ❌ Cookie error - stopping")
                    failed += 1
                    break
                elif result:
                    self.log("  ✅ Downloaded")
                    success += 1
                else:
                    self.log("  ❌ Failed")
                    failed += 1
                
                # Update progress
                progress = (i / total) * 100
                self.progress_bar['value'] = progress
                self.root.update()
            
            # Summary
            self.log("\n" + "="*50)
            self.log(f"✅ Downloaded: {success}/{total}")
            self.log(f"⏭️ Skipped: {skipped}/{total}")
            self.log(f"❌ Failed: {failed}/{total}")
            self.log("="*50)
            
            messagebox.showinfo("Complete", f"Download complete!\n\n✅ {success} downloaded\n⏭️ {skipped} skipped\n❌ {failed} failed")
            
        except Exception as e:
            self.log(f"ERROR: {str(e)}")
            messagebox.showerror("Error", str(e))
        
        finally:
            self.is_downloading = False
            self.download_btn.config(state='normal')
            self.stop_btn.config(state='disabled')
            self.status_label.config(text="Ready")
            self.progress_bar['value'] = 0
    
    def start_download(self):
        """Start download process"""
        if self.is_downloading:
            messagebox.showwarning("Warning", "Download already in progress")
            return
        
        url = self.url_entry.get().strip()
        download_folder = self.folder_entry.get().strip()
        
        if not url:
            messagebox.showwarning("Warning", "Please enter a playlist URL")
            return
        
        if not download_folder:
            messagebox.showwarning("Warning", "Please select a download folder")
            return
        
        # Clear log
        self.log_text.delete(1.0, tk.END)
        
        # Start download in thread
        self.is_downloading = True
        self.stop_download = False
        self.download_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        
        thread = threading.Thread(target=self.download_worker, args=(url, download_folder))
        thread.daemon = True
        thread.start()
    
    def stop_download_process(self):
        """Stop download process"""
        self.stop_download = True
        self.log("\nStopping download...")
    
    def start_rename(self):
        """Start rename process"""
        from rename_utils import load_playlist_cache, rename_files
        
        folder = self.rename_folder_entry.get().strip()
        
        if not folder:
            messagebox.showwarning("Warning", "Please select a music folder")
            return
        
        if not os.path.exists(folder):
            messagebox.showerror("Error", "Folder does not exist")
            return
        
        # Load playlists
        playlists = load_playlist_cache()
        
        if not playlists:
            messagebox.showerror("Error", "No cached playlists found!\nDownload a playlist first.")
            return
        
        # If multiple playlists, let user choose
        if len(playlists) > 1:
            choice_window = tk.Toplevel(self.root)
            choice_window.title("Select Playlist")
            choice_window.geometry("400x300")
            
            ttk.Label(choice_window, text="Select a playlist:", font=('Arial', 10)).pack(pady=10)
            
            listbox = tk.Listbox(choice_window, font=('Arial', 9))
            listbox.pack(fill='both', expand=True, padx=10, pady=10)
            
            for pl in playlists:
                listbox.insert(tk.END, f"{pl['id']} - {pl['count']} tracks")
            
            selected_playlist = [None]
            
            def on_select():
                selection = listbox.curselection()
                if selection:
                    selected_playlist[0] = playlists[selection[0]]
                    choice_window.destroy()
            
            ttk.Button(choice_window, text="Select", command=on_select).pack(pady=10)
            
            choice_window.wait_window()
            
            if not selected_playlist[0]:
                return
            
            tracks = selected_playlist[0]['tracks']
        else:
            tracks = playlists[0]['tracks']
        
        # Clear log
        self.rename_log_text.delete(1.0, tk.END)
        
        # Rename files
        self.log(f"Renaming files in: {folder}\n", self.rename_log_text)
        
        def log_rename(msg):
            self.log(msg, self.rename_log_text)
        
        renamed, already_numbered, not_found = rename_files(folder, tracks, log_rename)
        
        # Summary
        self.log("\n" + "="*50, self.rename_log_text)
        self.log(f"✓ Renamed: {renamed}", self.rename_log_text)
        self.log(f"⏭️ Already numbered: {already_numbered}", self.rename_log_text)
        self.log(f"❌ Not found: {not_found}", self.rename_log_text)
        self.log("="*50, self.rename_log_text)
        
        messagebox.showinfo("Complete", f"Rename complete!\n\n✓ {renamed} renamed\n⏭️ {already_numbered} already numbered\n❌ {not_found} not found")


def main():
    root = tk.Tk()
    app = SpotifyDownloaderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
