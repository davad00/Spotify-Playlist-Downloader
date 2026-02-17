import customtkinter as ctk
from tkinter import filedialog, messagebox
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

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# Setup FFmpeg path for bundled executable
def setup_ffmpeg():
    """Setup FFmpeg path - use bundled version if available"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        bundle_dir = Path(sys._MEIPASS)
        ffmpeg_path = bundle_dir / "ffmpeg" / "ffmpeg.exe"
        ffprobe_path = bundle_dir / "ffmpeg" / "ffprobe.exe"
    else:
        # Running as script
        bundle_dir = Path(__file__).parent
        ffmpeg_path = bundle_dir / "ffmpeg" / "ffmpeg.exe"
        ffprobe_path = bundle_dir / "ffmpeg" / "ffprobe.exe"
    
    if ffmpeg_path.exists():
        # Add to PATH so yt-dlp can find it
        ffmpeg_dir = str(ffmpeg_path.parent)
        os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")
        return True
    return False

# Initialize FFmpeg
setup_ffmpeg()

class ModernCard(ctk.CTkFrame):
    """Modern card component with shadow effect"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, corner_radius=15, fg_color="#1a1a1a", 
                        border_width=1, border_color="#2a2a2a", **kwargs)

class SpotifyDownloaderGUI:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Spotify Playlist Downloader")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        self.config_file = Path.home() / ".spotify_dl_gui" / "config.json"
        self.config_file.parent.mkdir(exist_ok=True)
        self.config = self.load_config()
        
        self.is_downloading = False
        self.stop_download = False
        self.current_tab = "download"
        
        self.create_ui()
        self.load_settings()
    
    def load_config(self):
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
            'download_folder': str(Path.home() / 'Music' / 'Spotify_Downloads'),
            'auto_rename': True
        }
    
    def save_config(self):
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save config: {e}")

    
    def create_ui(self):
        # Grid layout
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        
        # SIDEBAR
        sidebar = ctk.CTkFrame(self.root, width=240, corner_radius=0, fg_color="#0a0a0a")
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        
        # Logo section
        logo_container = ctk.CTkFrame(sidebar, fg_color="transparent")
        logo_container.pack(pady=40, padx=20)
        
        logo = ctk.CTkLabel(logo_container, text="🎵", font=ctk.CTkFont(size=50))
        logo.pack()
        
        app_title = ctk.CTkLabel(logo_container, text="Spotify Playlist", 
                                 font=ctk.CTkFont(size=20, weight="bold"))
        app_title.pack()
        
        app_subtitle = ctk.CTkLabel(logo_container, text="Downloader",
                                    font=ctk.CTkFont(size=20, weight="bold"))
        app_subtitle.pack(pady=(0, 5))
        
        version_label = ctk.CTkLabel(logo_container, text="v1.0.0",
                                    font=ctk.CTkFont(size=11),
                                    text_color="gray")
        version_label.pack()
        
        # Navigation
        nav_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav_frame.pack(fill="x", padx=15, pady=20)
        
        self.download_btn = self.create_nav_button(nav_frame, "📥", "Download", "download", True)
        self.rename_btn = self.create_nav_button(nav_frame, "🔢", "Rename", "rename", False)
        self.settings_btn = self.create_nav_button(nav_frame, "⚙️", "Settings", "settings", False)
        
        # Footer
        footer_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(footer_frame, text="Made with ❤️",
                    font=ctk.CTkFont(size=11), text_color="gray").pack()
        ctk.CTkLabel(footer_frame, text="Spotify Playlist Downloader",
                    font=ctk.CTkFont(size=9), text_color="#404040").pack()
        
        disclaimer = ctk.CTkLabel(footer_frame, 
                                 text="Not affiliated with Spotify AB",
                                 font=ctk.CTkFont(size=8), 
                                 text_color="#303030")
        disclaimer.pack(pady=(5, 0))
        
        # MAIN CONTENT
        self.content = ctk.CTkFrame(self.root, corner_radius=0, fg_color="#0d0d0d")
        self.content.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        
        # Tab frames
        self.download_frame = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        self.rename_frame = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        self.settings_frame = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        
        self.create_download_tab()
        self.create_rename_tab()
        self.create_settings_tab()
        
        self.show_tab("download")
    
    def create_nav_button(self, parent, icon, text, tab_name, active=False):
        fg = "#1DB954" if active else "transparent"
        hover = "#1ed760" if active else "#1a1a1a"
        
        btn = ctk.CTkButton(
            parent, text=f"{icon}  {text}", height=55,
            font=ctk.CTkFont(size=15, weight="bold" if active else "normal"),
            fg_color=fg, hover_color=hover,
            corner_radius=12, anchor="w",
            command=lambda: self.show_tab(tab_name)
        )
        btn.pack(fill="x", pady=8)
        return btn
    
    def show_tab(self, tab_name):
        # Hide all
        self.download_frame.pack_forget()
        self.rename_frame.pack_forget()
        self.settings_frame.pack_forget()
        
        # Update nav buttons
        self.download_btn.configure(fg_color="transparent" if tab_name != "download" else "#1DB954",
                                    font=ctk.CTkFont(size=15, weight="bold" if tab_name == "download" else "normal"))
        self.rename_btn.configure(fg_color="transparent" if tab_name != "rename" else "#1DB954",
                                 font=ctk.CTkFont(size=15, weight="bold" if tab_name == "rename" else "normal"))
        self.settings_btn.configure(fg_color="transparent" if tab_name != "settings" else "#1DB954",
                                   font=ctk.CTkFont(size=15, weight="bold" if tab_name == "settings" else "normal"))
        
        # Show selected
        if tab_name == "download":
            self.download_frame.pack(fill="both", expand=True, padx=30, pady=30)
        elif tab_name == "rename":
            self.rename_frame.pack(fill="both", expand=True, padx=30, pady=30)
        elif tab_name == "settings":
            self.settings_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        self.current_tab = tab_name

    
    def create_download_tab(self):
        tab = self.download_frame
        
        # Header
        header = ctk.CTkLabel(tab, text="Download Playlist",
                             font=ctk.CTkFont(size=32, weight="bold"))
        header.pack(anchor="w", pady=(0, 10))
        
        subtitle = ctk.CTkLabel(tab, text="Download your favorite Spotify playlists as MP3 files",
                               font=ctk.CTkFont(size=14), text_color="gray")
        subtitle.pack(anchor="w", pady=(0, 30))
        
        # URL Card
        url_card = ModernCard(tab)
        url_card.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(url_card, text="🔗 Playlist URL",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=25, pady=(25, 10))
        
        self.url_entry = ctk.CTkEntry(url_card, height=50, font=ctk.CTkFont(size=14),
                                      placeholder_text="https://open.spotify.com/playlist/...",
                                      border_width=0, fg_color="#0d0d0d")
        self.url_entry.pack(fill="x", padx=25, pady=(0, 25))
        
        # Folder Card
        folder_card = ModernCard(tab)
        folder_card.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(folder_card, text="📁 Download Location",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=25, pady=(25, 10))
        
        folder_inner = ctk.CTkFrame(folder_card, fg_color="transparent")
        folder_inner.pack(fill="x", padx=25, pady=(0, 25))
        
        self.folder_entry = ctk.CTkEntry(folder_inner, height=50, font=ctk.CTkFont(size=14),
                                        border_width=0, fg_color="#0d0d0d")
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 15))
        
        ctk.CTkButton(folder_inner, text="Browse", height=50, width=120,
                     font=ctk.CTkFont(size=14, weight="bold"),
                     fg_color="#2a2a2a", hover_color="#3a3a3a",
                     command=self.browse_folder).pack(side="right")
        
        # Action Buttons
        btn_container = ctk.CTkFrame(tab, fg_color="transparent")
        btn_container.pack(fill="x", pady=(0, 20))
        
        self.download_btn_main = ctk.CTkButton(
            btn_container, text="▶  Start Download", height=60, width=220,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#1DB954", hover_color="#1ed760",
            corner_radius=15, command=self.start_download
        )
        self.download_btn_main.pack(side="left", padx=(0, 15))
        
        self.stop_btn_main = ctk.CTkButton(
            btn_container, text="⏹  Stop", height=60, width=120,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#dc2626", hover_color="#b91c1c",
            corner_radius=15, state="disabled",
            command=self.stop_download_process
        )
        self.stop_btn_main.pack(side="left")
        
        # Auto-rename option
        options_card = ModernCard(tab)
        options_card.pack(fill="x", pady=(0, 30))
        
        options_inner = ctk.CTkFrame(options_card, fg_color="transparent")
        options_inner.pack(fill="x", padx=25, pady=25)
        
        options_left = ctk.CTkFrame(options_inner, fg_color="transparent")
        options_left.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(options_left, text="🔢 Auto-rename after download",
                    font=ctk.CTkFont(size=15, weight="bold"),
                    anchor="w").pack(anchor="w")
        
        ctk.CTkLabel(options_left, text="Automatically rename files to match playlist order",
                    font=ctk.CTkFont(size=12), text_color="gray",
                    anchor="w").pack(anchor="w", pady=(5, 0))
        
        self.auto_rename_switch = ctk.CTkSwitch(
            options_inner, text="", 
            command=self.toggle_auto_rename,
            onvalue=True, offvalue=False,
            fg_color="#3d3d3d", 
            progress_color="#1DB954",
            button_color="#ffffff", 
            button_hover_color="#e8e8e8",
            border_color="#2a2a2a",
            border_width=2
        )
        self.auto_rename_switch.pack(side="right", padx=10)
        
        # Set initial state
        if self.config.get('auto_rename', True):
            self.auto_rename_switch.select()
        
        # Progress Card
        progress_card = ModernCard(tab)
        progress_card.pack(fill="both", expand=True)
        
        ctk.CTkLabel(progress_card, text="📊 Progress",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=25, pady=(25, 15))
        
        self.progress_bar = ctk.CTkProgressBar(progress_card, height=25, corner_radius=10)
        self.progress_bar.pack(fill="x", padx=25, pady=(0, 15))
        self.progress_bar.set(0)
        
        self.status_label = ctk.CTkLabel(progress_card, text="Ready to download",
                                        font=ctk.CTkFont(size=13), text_color="gray")
        self.status_label.pack(anchor="w", padx=25, pady=(0, 15))
        
        self.log_text = ctk.CTkTextbox(progress_card, height=250, font=ctk.CTkFont(family="Consolas", size=12),
                                       fg_color="#0d0d0d", border_width=0)
        self.log_text.pack(fill="both", expand=True, padx=25, pady=(0, 25))

    
    def create_rename_tab(self):
        tab = self.rename_frame
        
        # Header
        header = ctk.CTkLabel(tab, text="Rename Files",
                             font=ctk.CTkFont(size=32, weight="bold"))
        header.pack(anchor="w", pady=(0, 10))
        
        subtitle = ctk.CTkLabel(tab, text="Organize your downloads with playlist order numbers",
                               font=ctk.CTkFont(size=14), text_color="gray")
        subtitle.pack(anchor="w", pady=(0, 30))
        
        # Folder Card
        folder_card = ModernCard(tab)
        folder_card.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(folder_card, text="📁 Music Folder",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=25, pady=(25, 10))
        
        folder_inner = ctk.CTkFrame(folder_card, fg_color="transparent")
        folder_inner.pack(fill="x", padx=25, pady=(0, 25))
        
        self.rename_folder_entry = ctk.CTkEntry(folder_inner, height=50, font=ctk.CTkFont(size=14),
                                               border_width=0, fg_color="#0d0d0d",
                                               placeholder_text="Select folder with downloaded files")
        self.rename_folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 15))
        
        ctk.CTkButton(folder_inner, text="Browse", height=50, width=120,
                     font=ctk.CTkFont(size=14, weight="bold"),
                     fg_color="#2a2a2a", hover_color="#3a3a3a",
                     command=self.browse_rename_folder).pack(side="right")
        
        # Action Button
        btn_container = ctk.CTkFrame(tab, fg_color="transparent")
        btn_container.pack(pady=(0, 30))
        
        self.rename_btn_main = ctk.CTkButton(
            btn_container, text="🔢  Rename Files", height=60, width=200,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#1DB954", hover_color="#1ed760",
            corner_radius=15, command=self.start_rename
        )
        self.rename_btn_main.pack()
        
        # Log Card
        log_card = ModernCard(tab)
        log_card.pack(fill="both", expand=True)
        
        ctk.CTkLabel(log_card, text="📋 Activity Log",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=25, pady=(25, 15))
        
        self.rename_log_text = ctk.CTkTextbox(log_card, height=400, font=ctk.CTkFont(family="Consolas", size=12),
                                             fg_color="#0d0d0d", border_width=0)
        self.rename_log_text.pack(fill="both", expand=True, padx=25, pady=(0, 25))

    
    def create_settings_tab(self):
        tab = self.settings_frame
        
        # Header
        header = ctk.CTkLabel(tab, text="Settings",
                             font=ctk.CTkFont(size=32, weight="bold"))
        header.pack(anchor="w", pady=(0, 10))
        
        subtitle = ctk.CTkLabel(tab, text="Configure your Spotify API credentials and preferences",
                               font=ctk.CTkFont(size=14), text_color="gray")
        subtitle.pack(anchor="w", pady=(0, 30))
        
        # Spotify API Card
        api_card = ModernCard(tab)
        api_card.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(api_card, text="🎵 Spotify API Credentials",
                    font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=25, pady=(25, 20))
        
        # Client ID
        ctk.CTkLabel(api_card, text="Client ID",
                    font=ctk.CTkFont(size=13), text_color="gray").pack(anchor="w", padx=25, pady=(0, 8))
        
        self.client_id_entry = ctk.CTkEntry(api_card, height=50, font=ctk.CTkFont(size=14),
                                           placeholder_text="Enter your Spotify Client ID",
                                           border_width=0, fg_color="#0d0d0d")
        self.client_id_entry.pack(fill="x", padx=25, pady=(0, 20))
        
        # Client Secret
        ctk.CTkLabel(api_card, text="Client Secret",
                    font=ctk.CTkFont(size=13), text_color="gray").pack(anchor="w", padx=25, pady=(0, 8))
        
        self.client_secret_entry = ctk.CTkEntry(api_card, height=50, font=ctk.CTkFont(size=14),
                                               placeholder_text="Enter your Spotify Client Secret",
                                               border_width=0, fg_color="#0d0d0d", show="●")
        self.client_secret_entry.pack(fill="x", padx=25, pady=(0, 20))
        
        # Info box
        info_box = ctk.CTkFrame(api_card, fg_color="#1a2332", corner_radius=10)
        info_box.pack(fill="x", padx=25, pady=(0, 25))
        
        info_inner = ctk.CTkFrame(info_box, fg_color="transparent")
        info_inner.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(info_inner, text="💡", font=ctk.CTkFont(size=20)).pack(side="left", padx=(0, 15))
        
        info_text_frame = ctk.CTkFrame(info_inner, fg_color="transparent")
        info_text_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(info_text_frame, text="Get your API credentials",
                    font=ctk.CTkFont(size=13, weight="bold"),
                    anchor="w").pack(anchor="w")
        
        link_btn = ctk.CTkButton(info_text_frame, text="developer.spotify.com/dashboard →",
                                fg_color="transparent", hover_color="#2a3a4a",
                                font=ctk.CTkFont(size=12, underline=True),
                                anchor="w", width=0,
                                command=lambda: self.open_url('https://developer.spotify.com/dashboard'))
        link_btn.pack(anchor="w")
        
        # Cookies Card
        cookies_card = ModernCard(tab)
        cookies_card.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(cookies_card, text="🍪 YouTube Cookies (Optional)",
                    font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=25, pady=(25, 10))
        
        ctk.CTkLabel(cookies_card, text="For better download success rates with age-restricted content",
                    font=ctk.CTkFont(size=12), text_color="gray").pack(anchor="w", padx=25, pady=(0, 15))
        
        cookies_inner = ctk.CTkFrame(cookies_card, fg_color="transparent")
        cookies_inner.pack(fill="x", padx=25, pady=(0, 25))
        
        self.cookies_entry = ctk.CTkEntry(cookies_inner, height=50, font=ctk.CTkFont(size=14),
                                         placeholder_text="Path to cookies.txt file",
                                         border_width=0, fg_color="#0d0d0d")
        self.cookies_entry.pack(side="left", fill="x", expand=True, padx=(0, 15))
        
        ctk.CTkButton(cookies_inner, text="Browse", height=50, width=120,
                     font=ctk.CTkFont(size=14, weight="bold"),
                     fg_color="#2a2a2a", hover_color="#3a3a3a",
                     command=self.browse_cookies).pack(side="right")
        
        # Save Button
        save_btn = ctk.CTkButton(
            tab, text="💾  Save Settings", height=60,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#1DB954", hover_color="#1ed760",
            corner_radius=15, command=self.save_settings
        )
        save_btn.pack(pady=(10, 0))

    
    # Helper methods
    def browse_folder(self):
        folder = filedialog.askdirectory(title="Select Download Folder")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)
    
    def browse_rename_folder(self):
        folder = filedialog.askdirectory(title="Select Music Folder")
        if folder:
            self.rename_folder_entry.delete(0, "end")
            self.rename_folder_entry.insert(0, folder)
    
    def browse_cookies(self):
        file = filedialog.askopenfilename(
            title="Select Cookies File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file:
            self.cookies_entry.delete(0, "end")
            self.cookies_entry.insert(0, file)
    
    def load_settings(self):
        self.client_id_entry.insert(0, self.config.get('client_id', ''))
        self.client_secret_entry.insert(0, self.config.get('client_secret', ''))
        self.cookies_entry.insert(0, self.config.get('cookies_file', ''))
        self.folder_entry.insert(0, self.config.get('download_folder', ''))
    
    def save_settings(self):
        self.config['client_id'] = self.client_id_entry.get().strip()
        self.config['client_secret'] = self.client_secret_entry.get().strip()
        self.config['cookies_file'] = self.cookies_entry.get().strip()
        self.config['download_folder'] = self.folder_entry.get().strip()
        self.save_config()
        messagebox.showinfo("Success", "✅ Settings saved successfully!")
    
    def toggle_auto_rename(self):
        """Toggle auto-rename setting"""
        self.config['auto_rename'] = self.auto_rename_switch.get()
        self.save_config()
    
    def log(self, message, text_widget=None):
        if text_widget is None:
            text_widget = self.log_text
        text_widget.insert("end", message + '\n')
        text_widget.see("end")
    
    def open_url(self, url):
        import webbrowser
        webbrowser.open(url)
    
    def parse_spotify_url(self, url):
        clean_url = re.split(r'\?', url)[0]
        pattern = r'open\.spotify\.com/playlist/([a-zA-Z0-9]{22})'
        match = re.search(pattern, clean_url)
        if match:
            return match.group(1)
        return None
    
    def get_playlist_tracks(self, playlist_id, sp):
        cache_dir = Path.home() / ".spotify_dl_cache"
        cache_dir.mkdir(exist_ok=True)
        cache_file = cache_dir / f"{playlist_id}.json"
        
        if cache_file.exists():
            import time
            cache_age = time.time() - cache_file.stat().st_mtime
            if cache_age < 86400:
                self.log("📦 Loading from cache...")
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                    return cache_data['tracks']
        
        self.log("🔄 Loading playlist from Spotify...")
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
        
        cache_data = {
            'playlist_id': playlist_id,
            'fetched_at': datetime.now().isoformat(),
            'tracks': tracks
        }
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)
        
        return tracks

    
    def download_track(self, track_name, download_path, cookies_file, downloaded_in_session):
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
        try:
            client_id = self.config.get('client_id', '').strip()
            client_secret = self.config.get('client_secret', '').strip()
            
            if not client_id or not client_secret:
                self.log("❌ ERROR: Spotify API credentials not set!")
                self.log("Please configure them in the Settings tab.")
                messagebox.showerror("Error", "Please configure Spotify API credentials in Settings tab")
                return
            
            playlist_id = self.parse_spotify_url(url)
            if not playlist_id:
                self.log("❌ ERROR: Invalid Spotify playlist URL!")
                messagebox.showerror("Error", "Invalid Spotify playlist URL")
                return
            
            self.log("🔗 Connecting to Spotify...")
            sp = spotipy.Spotify(
                client_credentials_manager=SpotifyClientCredentials(client_id, client_secret)
            )
            
            tracks = self.get_playlist_tracks(playlist_id, sp)
            total = len(tracks)
            self.log(f"✅ Found {total} tracks\n")
            
            os.makedirs(download_folder, exist_ok=True)
            
            files_before = set(os.listdir(download_folder)) if os.path.exists(download_folder) else set()
            
            success, failed, skipped = 0, 0, 0
            cookies_file = self.config.get('cookies_file', '')
            
            for i, track in enumerate(tracks, 1):
                if self.stop_download:
                    self.log("\n⏹ Download stopped by user")
                    break
                
                self.log(f"[{i}/{total}] {track}")
                self.status_label.configure(text=f"Downloading: {track[:50]}...")
                
                files_now = set(os.listdir(download_folder)) if os.path.exists(download_folder) else set()
                downloaded_in_session = files_now - files_before
                
                result = self.download_track(track, download_folder, cookies_file, downloaded_in_session)
                
                if result == 'skip':
                    self.log("  ⏭️  Already exists")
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
                
                progress = (i / total)
                self.progress_bar.set(progress)
                self.root.update()
            
            self.log("\n" + "="*60)
            self.log(f"✅ Downloaded: {success}/{total}")
            self.log(f"⏭️  Skipped: {skipped}/{total}")
            self.log(f"❌ Failed: {failed}/{total}")
            self.log("="*60)
            
            # Auto-rename if enabled
            if self.config.get('auto_rename', True) and success > 0:
                self.log("\n🔢 Auto-renaming files...")
                try:
                    from rename_utils import rename_files
                    
                    def log_rename(msg):
                        self.log(msg)
                    
                    renamed, already_numbered, not_found = rename_files(download_folder, tracks, log_rename)
                    
                    self.log("\n" + "="*60)
                    self.log(f"✅ Renamed: {renamed}")
                    self.log(f"⏭️  Already numbered: {already_numbered}")
                    self.log(f"❌ Not found: {not_found}")
                    self.log("="*60)
                    
                    messagebox.showinfo("Complete", 
                        f"🎉 Download & Rename complete!\n\n"
                        f"Downloaded:\n✅ {success} downloaded\n⏭️ {skipped} skipped\n❌ {failed} failed\n\n"
                        f"Renamed:\n✅ {renamed} renamed\n⏭️ {already_numbered} already numbered\n❌ {not_found} not found")
                except Exception as e:
                    self.log(f"\n❌ Auto-rename failed: {str(e)}")
                    messagebox.showinfo("Complete", 
                        f"🎉 Download complete!\n\n✅ {success} downloaded\n⏭️ {skipped} skipped\n❌ {failed} failed\n\n"
                        f"⚠️ Auto-rename failed: {str(e)}")
            else:
                messagebox.showinfo("Complete", f"🎉 Download complete!\n\n✅ {success} downloaded\n⏭️ {skipped} skipped\n❌ {failed} failed")
            
        except Exception as e:
            self.log(f"❌ ERROR: {str(e)}")
            messagebox.showerror("Error", str(e))
        
        finally:
            self.is_downloading = False
            self.download_btn_main.configure(state="normal")
            self.stop_btn_main.configure(state="disabled")
            self.status_label.configure(text="Ready to download")
            self.progress_bar.set(0)
    
    def start_download(self):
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
        
        self.log_text.delete("1.0", "end")
        
        self.is_downloading = True
        self.stop_download = False
        self.download_btn_main.configure(state="disabled")
        self.stop_btn_main.configure(state="normal")
        
        thread = threading.Thread(target=self.download_worker, args=(url, download_folder))
        thread.daemon = True
        thread.start()
    
    def stop_download_process(self):
        self.stop_download = True
        self.log("\n⏹ Stopping download...")

    
    def start_rename(self):
        from rename_utils import load_playlist_cache, rename_files
        
        folder = self.rename_folder_entry.get().strip()
        
        if not folder:
            messagebox.showwarning("Warning", "Please select a music folder")
            return
        
        if not os.path.exists(folder):
            messagebox.showerror("Error", "Folder does not exist")
            return
        
        playlists = load_playlist_cache()
        
        if not playlists:
            messagebox.showerror("Error", "No cached playlists found!\nDownload a playlist first.")
            return
        
        if len(playlists) > 1:
            dialog = ctk.CTkToplevel(self.root)
            dialog.title("Select Playlist")
            dialog.geometry("550x450")
            dialog.transient(self.root)
            dialog.grab_set()
            
            ctk.CTkLabel(dialog, text="Select a Playlist",
                        font=ctk.CTkFont(size=20, weight="bold")).pack(pady=30)
            
            selected = [None]
            
            def on_select(idx):
                selected[0] = playlists[idx]
                dialog.destroy()
            
            scroll_frame = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
            scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
            
            for i, pl in enumerate(playlists):
                btn = ctk.CTkButton(scroll_frame, text=f"🎵 {pl['id']}\n{pl['count']} tracks",
                                   height=70, font=ctk.CTkFont(size=14),
                                   fg_color="#1a1a1a", hover_color="#2a2a2a",
                                   command=lambda idx=i: on_select(idx))
                btn.pack(pady=8, fill="x")
            
            dialog.wait_window()
            
            if not selected[0]:
                return
            
            tracks = selected[0]['tracks']
        else:
            tracks = playlists[0]['tracks']
        
        self.rename_log_text.delete("1.0", "end")
        
        self.log(f"📁 Renaming files in: {folder}\n", self.rename_log_text)
        
        def log_rename(msg):
            self.log(msg, self.rename_log_text)
        
        renamed, already_numbered, not_found = rename_files(folder, tracks, log_rename)
        
        self.log("\n" + "="*60, self.rename_log_text)
        self.log(f"✅ Renamed: {renamed}", self.rename_log_text)
        self.log(f"⏭️  Already numbered: {already_numbered}", self.rename_log_text)
        self.log(f"❌ Not found: {not_found}", self.rename_log_text)
        self.log("="*60, self.rename_log_text)
        
        messagebox.showinfo("Complete", f"🎉 Rename complete!\n\n✅ {renamed} renamed\n⏭️ {already_numbered} already numbered\n❌ {not_found} not found")
    
    def run(self):
        self.root.mainloop()


def main():
    app = SpotifyDownloaderGUI()
    app.run()


if __name__ == "__main__":
    main()
