"""Modern UI theme configuration"""

# Color palette - Modern dark theme with Spotify-inspired accents
COLORS = {
    'bg_dark': '#0a0e27',
    'bg_medium': '#151932',
    'bg_light': '#1e2139',
    'bg_hover': '#252a47',
    'accent': '#1db954',  # Spotify green
    'accent_hover': '#1ed760',
    'accent_dark': '#169c46',
    'text_primary': '#ffffff',
    'text_secondary': '#b3b3b3',
    'text_muted': '#6b7280',
    'border': '#2d3250',
    'error': '#ef4444',
    'warning': '#f59e0b',
    'success': '#10b981',
    'info': '#3b82f6',
}

# Font configuration
FONTS = {
    'title': ('Segoe UI', 16, 'bold'),
    'heading': ('Segoe UI', 12, 'bold'),
    'body': ('Segoe UI', 10),
    'small': ('Segoe UI', 9),
    'mono': ('Consolas', 9),
}

def apply_modern_style(root):
    """Apply modern styling to the root window"""
    root.configure(bg=COLORS['bg_dark'])
    
    # Configure ttk styles
    from tkinter import ttk
    style = ttk.Style()
    
    # Use 'clam' theme as base for better customization
    style.theme_use('clam')
    
    # Configure Notebook (tabs)
    style.configure('TNotebook', 
                   background=COLORS['bg_dark'],
                   borderwidth=0)
    style.configure('TNotebook.Tab',
                   background=COLORS['bg_medium'],
                   foreground=COLORS['text_secondary'],
                   padding=[20, 10],
                   borderwidth=0,
                   font=FONTS['body'])
    style.map('TNotebook.Tab',
             background=[('selected', COLORS['bg_light'])],
             foreground=[('selected', COLORS['text_primary'])],
             expand=[('selected', [1, 1, 1, 0])])
    
    # Configure Frame
    style.configure('TFrame',
                   background=COLORS['bg_dark'])
    
    # Configure LabelFrame
    style.configure('TLabelframe',
                   background=COLORS['bg_light'],
                   foreground=COLORS['text_primary'],
                   borderwidth=1,
                   relief='flat',
                   bordercolor=COLORS['border'])
    style.configure('TLabelframe.Label',
                   background=COLORS['bg_light'],
                   foreground=COLORS['accent'],
                   font=FONTS['heading'])
    
    # Configure Label
    style.configure('TLabel',
                   background=COLORS['bg_dark'],
                   foreground=COLORS['text_primary'],
                   font=FONTS['body'])
    
    # Configure Entry
    style.configure('TEntry',
                   fieldbackground=COLORS['bg_medium'],
                   foreground=COLORS['text_primary'],
                   borderwidth=1,
                   relief='flat',
                   insertcolor=COLORS['text_primary'])
    style.map('TEntry',
             fieldbackground=[('focus', COLORS['bg_light'])],
             bordercolor=[('focus', COLORS['accent'])])
    
    # Configure Button - Primary (accent)
    style.configure('Accent.TButton',
                   background=COLORS['accent'],
                   foreground='white',
                   borderwidth=0,
                   relief='flat',
                   font=FONTS['body'],
                   padding=[20, 10])
    style.map('Accent.TButton',
             background=[('active', COLORS['accent_hover']),
                        ('pressed', COLORS['accent_dark'])])
    
    # Configure Button - Secondary
    style.configure('TButton',
                   background=COLORS['bg_medium'],
                   foreground=COLORS['text_primary'],
                   borderwidth=1,
                   bordercolor=COLORS['border'],
                   relief='flat',
                   font=FONTS['body'],
                   padding=[15, 8])
    style.map('TButton',
             background=[('active', COLORS['bg_hover'])],
             bordercolor=[('active', COLORS['accent'])])
    
    # Configure Progressbar
    style.configure('TProgressbar',
                   background=COLORS['accent'],
                   troughcolor=COLORS['bg_medium'],
                   borderwidth=0,
                   thickness=8)
    
    return style
