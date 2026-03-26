#!/usr/bin/env python3
"""
AI Game Studio - Professional Windows Desktop Application

Modern, professional GUI optimized for 4K displays with refined design.
"""

import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from typing import Optional
import threading
import queue

# Document parsing libraries
try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from PyPDF2 import PdfReader
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Image handling
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import customtkinter as ctk
except ImportError:
    print("Installing customtkinter...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "customtkinter>=5.2.2"])
    import customtkinter as ctk

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config.game_definition import GameDefinition
from config.model_selector import get_system_ram_gb
from agents.story_designer import StoryDesignerAgent
from agents.artist_2d import Artist2DAgent
from agents.code_generator import CodeGeneratorAgent


# Professional color scheme
COLORS = {
    "sidebar_bg": "#1a1a1a",           # Sidebar bg (dark by default)
    "sidebar_nav_active": "#000000",   # Active nav: always black bg
    "sidebar_nav_active_text": "#ffffff",  # Active nav: always white text
    "sidebar_nav_text": "#9ca3af",     # Inactive nav text (light grey on dark)
    "sidebar_nav_hover": "#2d2d2d",    # Hover on dark sidebar
    "sidebar_title": "#ffffff",        # Sidebar title text
    "sidebar_meta": "#9ca3af",         # Sidebar subtitle/meta text
    "bg_dark": "#1a1a1a",
    "bg_medium": "#252525",
    "bg_light": "#2d2d2d",
    "accent": "#0ea5e9",
    "accent_hover": "#0284c7",
    "success": "#10b981",
    "success_hover": "#059669",
    "danger": "#ef4444",
    "text_primary": "#ffffff",
    "text_secondary": "#9ca3af",
    "border": "#3f3f46",
    # Buttons
    "glass_btn": "#1f1f1f",
    "glass_btn_hover": "#2a2a2a",
    "glass_border": "#404040",
    # Feature cards
    "card_bg": "#2d2d2d",
    "card_border": "#444444",
}

# Set appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class AIGameStudioProfessional:
    """Professional AI Game Studio GUI application."""

    def __init__(self):
        # Enable DPI awareness for 4K monitors
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except:
            pass

        self.window = ctk.CTk()
        self.window.title("AI Game Studio - Professional Edition")

        # Professional window size (scales well on 4K)
        self.window.geometry("1400x960")
        self.window.minsize(1200, 860)

        # Output directory
        self.output_dir = Path("generated_games")
        self.output_dir.mkdir(exist_ok=True)

        # Track active nav for theme refresh
        self.active_nav = "Home"

        # Progress tracking
        self.generation_queue = queue.Queue()
        self.is_generating = False

        # Build UI
        self.create_professional_layout()
        self.show_home()

    def create_professional_layout(self):
        """Create professional application layout."""

        # Configure grid
        self.window.grid_columnconfigure(1, weight=1)
        self.window.grid_rowconfigure(0, weight=1)

        # Sidebar (Fixed width, always white)
        self.sidebar = ctk.CTkFrame(
            self.window,
            width=220,
            corner_radius=0,
            fg_color=COLORS["sidebar_bg"]
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(7, weight=1)
        self.sidebar.grid_propagate(False)

        # Logo/Title Section
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=20, pady=(25, 20), sticky="ew")

        self.sidebar_title_label = ctk.CTkLabel(
            logo_frame,
            text="AI GAME STUDIO",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLORS["sidebar_title"]
        )
        self.sidebar_title_label.pack()

        self.sidebar_version_label = ctk.CTkLabel(
            logo_frame,
            text="v0.3.0 Professional",
            font=ctk.CTkFont(size=10),
            text_color=COLORS["sidebar_meta"]
        )
        self.sidebar_version_label.pack()

        # Navigation buttons (professional styling)
        nav_buttons = [
            ("Home", "🏠", self.show_home),
            ("New Game", "✨", self.show_new_game),
            ("Library", "📚", self.show_library),
            ("AI Engine", "⚙️", self.show_ai_engine),
            ("System", "📊", self.show_status),
        ]

        self.nav_button_widgets = {}
        for idx, (name, icon, command) in enumerate(nav_buttons, 1):
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"{icon}  {name}",
                command=command,
                height=36,
                font=ctk.CTkFont(size=13),
                fg_color="transparent",
                text_color=COLORS["sidebar_nav_text"],
                hover_color=COLORS["sidebar_nav_hover"],
                anchor="w",
                corner_radius=6
            )
            btn.grid(row=idx, column=0, padx=12, pady=4, sticky="ew")
            self.nav_button_widgets[name] = btn

        # Spacer
        # (row 7 has weight=1, creates space)

        # Settings section at bottom
        settings_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        settings_frame.grid(row=8, column=0, padx=12, pady=(10, 20), sticky="ew")

        self.sidebar_theme_label = ctk.CTkLabel(
            settings_frame,
            text="Theme:",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["sidebar_meta"]
        )
        self.sidebar_theme_label.pack(side="left", padx=(8, 5))

        self.theme_switch = ctk.CTkSwitch(
            settings_frame,
            text="Dark",
            command=self.toggle_theme,
            onvalue="dark",
            offvalue="light",
            width=40,
            height=20,
            font=ctk.CTkFont(size=10)
        )
        self.theme_switch.pack(side="left")
        self.theme_switch.select()

        # Debug logs toggle button
        self.logs_button = ctk.CTkButton(
            settings_frame,
            text="Show Logs",
            command=self.toggle_logs,
            width=90,
            height=26,
            font=ctk.CTkFont(size=11),
            fg_color="#000000",
            hover_color="#333333",
            text_color="#ffffff",
            border_width=0,
            corner_radius=6
        )
        self.logs_button.pack(side="left", padx=10)

        # Logs window (hidden by default)
        self.logs_visible = False
        self.logs_window = None

        # Main content area
        self.main_frame = ctk.CTkFrame(
            self.window,
            corner_radius=0,
            fg_color=COLORS["bg_medium"]
        )
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)

    def set_active_nav(self, active_name):
        """Highlight active navigation button."""
        self.active_nav = active_name
        for name, btn in self.nav_button_widgets.items():
            if name == active_name:
                btn.configure(
                    fg_color=COLORS["sidebar_nav_active"],
                    text_color=COLORS["sidebar_nav_active_text"],
                    hover_color=COLORS["sidebar_nav_active"]
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLORS["sidebar_nav_text"],
                    hover_color=COLORS["sidebar_nav_hover"]
                )

    def toggle_logs(self):
        """Toggle the debug logs window."""
        if self.logs_visible:
            # Hide logs
            if self.logs_window:
                self.logs_window.destroy()
                self.logs_window = None
            self.logs_visible = False
            self.logs_button.configure(text="📋 Show Logs")
        else:
            # Show logs
            self.logs_window = ctk.CTkToplevel(self.window)
            self.logs_window.title("Debug Logs - AI Game Studio")
            self.logs_window.geometry("700x400")

            # Logs text area
            self.logs_text = ctk.CTkTextbox(
                self.logs_window,
                font=ctk.CTkFont(family="Consolas", size=11),
                wrap="word"
            )
            self.logs_text.pack(fill="both", expand=True, padx=10, pady=10)

            # Redirect print statements to logs window
            import sys
            from io import StringIO

            class LogRedirector:
                def __init__(self, text_widget):
                    self.text_widget = text_widget
                    self.buffer = StringIO()

                def write(self, text):
                    if text.strip():
                        self.text_widget.insert("end", text)
                        self.text_widget.see("end")
                    sys.__stdout__.write(text)  # Also print to console

                def flush(self):
                    pass

            self.log_redirector = LogRedirector(self.logs_text)
            sys.stdout = self.log_redirector

            self.logs_visible = True
            self.logs_button.configure(text="📋 Hide Logs")

            # Show initial message
            self.logs_text.insert("end", "🚀 AI Game Studio - Debug Logs\n")
            self.logs_text.insert("end", "=" * 50 + "\n\n")

    def toggle_theme(self):
        """Toggle between dark and light mode."""
        mode = self.theme_switch.get()  # "dark" or "light"
        ctk.set_appearance_mode(mode.capitalize())

        # Update color palette
        if mode == "light":
            COLORS["bg_dark"] = "#ffffff"
            COLORS["bg_medium"] = "#f5f5f5"
            COLORS["bg_light"] = "#e0e0e0"
            COLORS["text_primary"] = "#111111"
            COLORS["text_secondary"] = "#555555"
            COLORS["border"] = "#cccccc"
            COLORS["glass_btn"] = "#e0e0e0"
            COLORS["glass_btn_hover"] = "#d0d0d0"
            COLORS["glass_border"] = "#bbbbbb"
        else:
            COLORS["bg_dark"] = "#1a1a1a"
            COLORS["bg_medium"] = "#252525"
            COLORS["bg_light"] = "#2d2d2d"
            COLORS["text_primary"] = "#ffffff"
            COLORS["text_secondary"] = "#9ca3af"
            COLORS["border"] = "#3f3f46"
            COLORS["glass_btn"] = "#1f1f1f"
            COLORS["glass_btn_hover"] = "#2a2a2a"
            COLORS["glass_border"] = "#404040"

        # Update sidebar colors with theme
        if mode == "light":
            COLORS["sidebar_bg"] = "#ffffff"
            COLORS["sidebar_nav_text"] = "#333333"
            COLORS["sidebar_nav_hover"] = "#f0f0f0"
            COLORS["sidebar_title"] = "#111111"
            COLORS["sidebar_meta"] = "#777777"
            COLORS["card_bg"] = "#f0f0f0"
            COLORS["card_border"] = "#cccccc"
        else:
            COLORS["sidebar_bg"] = "#1a1a1a"
            COLORS["sidebar_nav_text"] = "#9ca3af"
            COLORS["sidebar_nav_hover"] = "#2d2d2d"
            COLORS["sidebar_title"] = "#ffffff"
            COLORS["sidebar_meta"] = "#9ca3af"
            COLORS["card_bg"] = "#2d2d2d"
            COLORS["card_border"] = "#444444"

        # Reconfigure sidebar and main frame
        self.sidebar.configure(fg_color=COLORS["sidebar_bg"])
        self.main_frame.configure(fg_color=COLORS["bg_medium"])

        # Reconfigure sidebar labels
        self.sidebar_title_label.configure(text_color=COLORS["sidebar_title"])
        self.sidebar_version_label.configure(text_color=COLORS["sidebar_meta"])
        self.sidebar_theme_label.configure(text_color=COLORS["sidebar_meta"])

        # Reconfigure nav buttons (active stays black always)
        self.set_active_nav(self.active_nav)

        # Update switch label
        self.theme_switch.configure(text="Dark" if mode == "dark" else "Light")

        # Refresh active screen content
        active_method = f"show_{self.active_nav.lower().replace(' ', '_')}"
        getattr(self, active_method, self.show_home)()


    def clear_main_frame(self):
        """Clear the main content area."""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    # ========================================================================
    # HOME SCREEN
    # ========================================================================

    def show_home(self):
        """Show home/welcome screen."""
        self.clear_main_frame()
        self.set_active_nav("Home")

        # Scrollable frame with hidden scrollbar (appears only when actively scrolling)
        content = ctk.CTkScrollableFrame(
            self.main_frame,
            fg_color="transparent",
            scrollbar_fg_color=COLORS["bg_medium"],
            scrollbar_button_color=COLORS["bg_medium"],
            scrollbar_button_hover_color=COLORS["bg_light"]
        )
        content.grid(row=0, column=0, sticky="nsew", padx=40, pady=20)

        # Inner content (all widgets go here)
        inner_content = ctk.CTkFrame(content, fg_color="transparent")
        inner_content.pack(fill="both", expand=True)

        # Welcome section (compact)
        welcome_title = ctk.CTkLabel(
            inner_content,
            text="Welcome to AI Game Studio",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=COLORS["text_primary"]
        )
        welcome_title.pack(pady=(0, 10))

        welcome_subtitle = ctk.CTkLabel(
            inner_content,
            text="Create complete 3D games from simple descriptions using free local AI models",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        welcome_subtitle.pack(pady=(0, 30))

        # Platform Features title
        features_label = ctk.CTkLabel(
            inner_content,
            text="Platform Features",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        features_label.pack(fill="x", pady=(0, 20))

        # Feature cards with actual images
        features_data = [
            ("🎬 Story Designer", "AI-powered narrative generation with character depth and plot twists", "feature_story.jpg"),
            ("🎨 3D Asset Creator", "Procedural 3D models optimized for Godot Engine", "feature_3d.jpg"),
            ("💻 Code Generator", "Complete game code with physics, AI, and mechanics", "feature_code.jpg"),
            ("⚡ AI Enhancement", "Expand 2-3 line ideas into professional stories", "feature_ai.jpg"),
        ]

        # 2x2 grid using grid manager with equal columns
        cards_frame = ctk.CTkFrame(inner_content, fg_color="transparent")
        cards_frame.pack(fill="both", expand=True, pady=(0, 15))
        cards_frame.grid_columnconfigure(0, weight=1, uniform="card_col")
        cards_frame.grid_columnconfigure(1, weight=1, uniform="card_col")
        cards_frame.grid_rowconfigure(0, weight=1, uniform="card_row")
        cards_frame.grid_rowconfigure(1, weight=1, uniform="card_row")

        for idx, (title, desc, img_file) in enumerate(features_data):
            row = idx // 2
            col = idx % 2

            feature_card = ctk.CTkFrame(
                cards_frame,
                fg_color=COLORS["card_bg"],
                corner_radius=12,
                border_width=1,
                border_color=COLORS["card_border"]
            )
            feature_card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)

            # Dynamic canvas - fills card width, height proportional
            img_canvas = tk.Canvas(
                feature_card,
                highlightthickness=0,
                bg=COLORS["card_bg"],
                height=180
            )
            img_canvas.pack(fill="x", padx=0, pady=0)

            img_path = Path("assets/images") / img_file
            pil_img = None
            if PIL_AVAILABLE and img_path.exists():
                try:
                    pil_img = Image.open(img_path).convert("RGB")
                except Exception as e:
                    print(f"Error loading image {img_file}: {e}")

            def make_resize_handler(canvas, source_img, border_col):
                from PIL import ImageDraw
                def on_resize(event):
                    w = event.width
                    if w < 10:
                        return
                    h = int(w * 0.52)
                    canvas.configure(height=h)
                    if source_img:
                        ir = source_img.width / source_img.height
                        tr = w / h
                        if ir > tr:
                            nh = h
                            nw = int(h * ir)
                        else:
                            nw = w
                            nh = int(w / ir)
                        resized = source_img.resize((nw, nh), Image.Resampling.LANCZOS)
                        lx = (nw - w) // 2
                        ty = (nh - h) // 2
                        cropped = resized.crop((lx, ty, lx + w, ty + h))
                        # Draw border on top/left/right with rounded top corners
                        draw = ImageDraw.Draw(cropped)
                        r = 12  # match card corner_radius
                        bc = tuple(int(border_col.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))
                        # Top-left arc
                        draw.arc([(0, 0), (r*2, r*2)], start=180, end=270, fill=bc, width=1)
                        # Top-right arc
                        draw.arc([(w-r*2-1, 0), (w-1, r*2)], start=270, end=360, fill=bc, width=1)
                        # Top line between arcs
                        draw.line([(r, 0), (w-r, 0)], fill=bc, width=1)
                        # Left line (below arc to bottom)
                        draw.line([(0, r), (0, h)], fill=bc, width=1)
                        # Right line
                        draw.line([(w-1, r), (w-1, h)], fill=bc, width=1)
                        tk_img = ImageTk.PhotoImage(cropped)
                        canvas._tk_img = tk_img
                        canvas.delete("all")
                        canvas.create_image(0, 0, anchor="nw", image=tk_img)
                return on_resize

            img_canvas.bind("<Configure>", make_resize_handler(img_canvas, pil_img, COLORS["card_border"]))

            feature_title = ctk.CTkLabel(
                feature_card,
                text=title,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=COLORS["text_primary"],
                anchor="w"
            )
            feature_title.pack(padx=20, pady=(8, 4), anchor="w", fill="x")

            feature_desc = ctk.CTkLabel(
                feature_card,
                text=desc,
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text_secondary"],
                anchor="w",
                wraplength=500,
                justify="left"
            )
            feature_desc.pack(padx=20, pady=(0, 16), anchor="w", fill="x")

        # CTA button - always dark with white text and white border
        cta_button = ctk.CTkButton(
            inner_content,
            text="Create Game",
            command=self.show_new_game,
            height=48,
            width=200,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#111111",
            hover_color="#333333",
            text_color="#ffffff",
            border_width=1,
            border_color="#ffffff",
            corner_radius=10
        )
        cta_button.pack(pady=30)

    # ========================================================================
    # NEW GAME SCREEN
    # ========================================================================

    def show_new_game(self):
        """Show professional new game creation form."""
        self.clear_main_frame()
        self.set_active_nav("New Game")

        # Content with proper padding
        content = ctk.CTkScrollableFrame(
            self.main_frame,
            fg_color="transparent"
        )
        content.grid(row=0, column=0, sticky="nsew", padx=40, pady=30)
        content.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkLabel(
            content,
            text="Create New Game",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        header.grid(row=0, column=0, pady=(0, 8), sticky="w")

        subtitle = ctk.CTkLabel(
            content,
            text="Fill in the details below to generate your complete 3D game",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"],
            anchor="w"
        )
        subtitle.grid(row=1, column=0, pady=(0, 30), sticky="w")

        # Form container
        form_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_dark"], corner_radius=12)
        form_frame.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        form_frame.grid_columnconfigure(0, weight=1)

        # Padding inside form
        form_content = ctk.CTkFrame(form_frame, fg_color="transparent")
        form_content.pack(padx=30, pady=30, fill="both", expand=True)
        form_content.grid_columnconfigure(0, weight=1)

        row = 0

        # Game Title & Genre in one row (2 columns)
        title_genre_frame = ctk.CTkFrame(form_content, fg_color="transparent")
        title_genre_frame.grid(row=row, column=0, sticky="ew", pady=(0, 20))
        title_genre_frame.grid_columnconfigure(0, weight=3)  # Title gets more space
        title_genre_frame.grid_columnconfigure(1, weight=2)  # Genre gets less space

        # Game Title (left column)
        title_container = ctk.CTkFrame(title_genre_frame, fg_color="transparent")
        title_container.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        title_container.grid_columnconfigure(0, weight=1)

        title_label = ctk.CTkLabel(
            title_container,
            text="Game Title *",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        title_label.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.title_entry = ctk.CTkEntry(
            title_container,
            placeholder_text="e.g., The Lost Temple",
            height=38,
            font=ctk.CTkFont(size=13),
            corner_radius=6
        )
        self.title_entry.grid(row=1, column=0, sticky="ew")

        # Genre (right column)
        genre_container = ctk.CTkFrame(title_genre_frame, fg_color="transparent")
        genre_container.grid(row=0, column=1, sticky="ew", padx=(10, 0))
        genre_container.grid_columnconfigure(0, weight=1)

        genre_label = ctk.CTkLabel(
            genre_container,
            text="Genre *",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        genre_label.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.genre_combo = ctk.CTkComboBox(
            genre_container,
            values=[
                "3D First-Person Shooter (FPS)",
                "3D Third-Person Adventure",
                "3D First-Person Mystery/Horror",
                "3D Puzzle Game",
                "3D Platformer",
                "2D Platformer",
                "2D Puzzle",
                "2D Adventure"
            ],
            height=38,
            font=ctk.CTkFont(size=13),
            dropdown_font=ctk.CTkFont(size=12),
            corner_radius=6,
            state="normal"  # Allow clicking anywhere
        )
        self.genre_combo.grid(row=1, column=0, sticky="ew")
        self.genre_combo.set("3D First-Person Shooter (FPS)")

        # Set pointer cursor on hover
        self.genre_combo.configure(cursor="hand2")

        # Prevent typing, only allow selection from dropdown
        def _prevent_typing(event):
            return "break"  # Block all key inputs

        try:
            self.genre_combo._entry.bind("<Key>", _prevent_typing)
            # Also set cursor on the entry part
            self.genre_combo._entry.configure(cursor="hand2")
        except:
            pass

        # Make dropdown match the full width of the field
        def _update_dropdown_width(event=None):
            try:
                # Set dropdown width to match combobox width
                self.genre_combo._dropdown_menu.configure(width=self.genre_combo.winfo_width())
            except:
                pass

        # Update dropdown width after widget is rendered
        self.genre_combo.bind("<Map>", _update_dropdown_width)
        genre_container.bind("<Configure>", _update_dropdown_width)

        row += 1

        # Story Summary with AI Enhancement
        story_header_frame = ctk.CTkFrame(form_content, fg_color="transparent")
        story_header_frame.grid(row=row, column=0, pady=(0, 8), sticky="ew")
        story_header_frame.grid_columnconfigure(0, weight=1)

        story_label = ctk.CTkLabel(
            story_header_frame,
            text="Story Summary *",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        story_label.grid(row=0, column=0, sticky="w")

        self.story_spinner = ctk.CTkLabel(
            story_header_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"]
        )
        self.story_spinner.grid(row=0, column=1, sticky="e", padx=(0, 5))
        self._spinner_running = False
        self._spinner_chars = ["|", "/", "-", "\\"]
        self._spinner_idx = 0


        self.story_text = ctk.CTkTextbox(
            form_content,
            height=220,
            font=ctk.CTkFont(size=13),
            corner_radius=6,
            border_width=1,
            border_color=COLORS["border"]
        )
        self.story_text.grid(row=row+1, column=0, pady=(0, 10), sticky="ew")
        self.story_text.insert("1.0", "Write your game story here (2-3 lines is enough)...\n\nExample: A detective investigates a locked room murder.")
        row += 2

        # Upload Document Button (new feature)
        upload_frame = ctk.CTkFrame(form_content, fg_color="transparent")
        upload_frame.grid(row=row, column=0, pady=(0, 10), sticky="ew")
        upload_frame.grid_columnconfigure(0, weight=1)

        upload_btn = ctk.CTkButton(
            upload_frame,
            text="📁 Upload Story Document (.docx, .pdf)",
            command=self.upload_story_document,
            height=38,
            font=ctk.CTkFont(size=12),
            fg_color=COLORS["glass_btn"],
            hover_color=COLORS["glass_btn_hover"],
            border_width=1,
            border_color=COLORS["glass_border"],
            corner_radius=8
        )
        upload_btn.pack(fill="x")
        row += 1

        # AI Enhancement buttons (refined design)
        enhance_frame = ctk.CTkFrame(form_content, fg_color="transparent")
        enhance_frame.grid(row=row, column=0, pady=(0, 5), sticky="ew")
        enhance_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        enhance_buttons = [
            ("✨ Expand", "expand"),
            ("🎭 Characters", "characters"),
            ("🎲 Twist", "twist"),
            ("✍️ Polish", "polish")
        ]

        for idx, (text, action) in enumerate(enhance_buttons):
            btn = ctk.CTkButton(
                enhance_frame,
                text=text,
                command=lambda a=action: self.enhance_story(a),
                height=36,
                font=ctk.CTkFont(size=12),
                fg_color=COLORS["glass_btn"],
                hover_color=COLORS["glass_btn_hover"],
                border_width=1,
                border_color=COLORS["glass_border"],
                corner_radius=8
            )
            btn.grid(row=0, column=idx, padx=4, sticky="ew")

        hint_label = ctk.CTkLabel(
            enhance_frame,
            text="💡 AI Story Enhancement: Write 2-3 lines and click a button to expand",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["text_secondary"]
        )
        hint_label.grid(row=1, column=0, columnspan=4, pady=(8, 0))
        row += 1


        # Save Location
        self.create_form_label(form_content, row, "Save Location")

        save_location_frame = ctk.CTkFrame(form_content, fg_color="transparent")
        save_location_frame.grid(row=row+1, column=0, pady=(0, 20), sticky="ew")
        save_location_frame.grid_columnconfigure(0, weight=1)

        self.save_location_entry = ctk.CTkEntry(
            save_location_frame,
            placeholder_text="Click 'Browse' to choose where to save your game...",
            height=38,
            font=ctk.CTkFont(size=13),
            corner_radius=6,
            state="readonly"
        )
        self.save_location_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        browse_btn = ctk.CTkButton(
            save_location_frame,
            text="📁 Browse",
            command=self.browse_save_location,
            width=120,
            height=38,
            font=ctk.CTkFont(size=13),
            fg_color=COLORS["glass_btn"],
            hover_color=COLORS["glass_btn_hover"],
            border_width=1,
            border_color=COLORS["glass_border"],
            corner_radius=6
        )
        browse_btn.grid(row=0, column=1)

        # Set default save location
        self.save_location = Path("generated_games")
        self.save_location_entry.configure(state="normal")
        self.save_location_entry.delete(0, "end")
        self.save_location_entry.insert(0, str(self.save_location.absolute()))
        self.save_location_entry.configure(state="readonly")

        row += 2

        # Generate button (outside form, full width, glassmorphism black)
        self.generate_btn = ctk.CTkButton(
            content,
            text="🚀  Generate Game",
            command=self.start_generation,
            height=56,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=COLORS["glass_btn"],
            hover_color=COLORS["glass_btn_hover"],
            border_width=2,
            border_color=COLORS["glass_border"],
            corner_radius=10
        )
        self.generate_btn.grid(row=3, column=0, pady=20, sticky="ew")

        # Progress section (hidden initially)
        self.progress_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_dark"], corner_radius=12)
        self.progress_label = ctk.CTkLabel(
            self.progress_frame,
            text="",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text_primary"]
        )
        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame,
            height=8,
            corner_radius=4
        )
        self.progress_bar.set(0)
        self.progress_log = ctk.CTkTextbox(
            self.progress_frame,
            height=200,
            font=ctk.CTkFont(size=12),
            corner_radius=6
        )

    def create_form_label(self, parent, row, text, required=False):
        """Create a form field label."""
        label_text = f"{text} {'*' if required else ''}"
        label = ctk.CTkLabel(
            parent,
            text=label_text,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=COLORS["text_primary"] if required else COLORS["text_secondary"],
            anchor="w"
        )
        label.grid(row=row, column=0, pady=(0, 8), sticky="w")

    def create_form_field(self, parent, row, label_text, placeholder, required=False):
        """Create a complete form field (label + input)."""
        self.create_form_label(parent, row, label_text, required)

        entry = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            height=38,
            font=ctk.CTkFont(size=13),
            corner_radius=6
        )
        entry.grid(row=row+1, column=0, pady=(0, 20), sticky="ew")

    # ========================================================================
    # DOCUMENT UPLOAD FEATURE
    # ========================================================================

    def upload_story_document(self):
        """Upload and parse a story document (.docx, .pdf)."""
        # File dialog to select document
        file_path = filedialog.askopenfilename(
            title="Select Story Document",
            filetypes=[
                ("Word Documents", "*.docx"),
                ("PDF Files", "*.pdf"),
                ("All Documents", "*.docx;*.pdf")
            ]
        )

        if not file_path:
            return  # User cancelled

        # Show loading message
        self.story_text.delete("1.0", "end")
        self.story_text.insert("1.0", "📖 Loading document...\n\nParsing text from file...")
        self.window.update()

        try:
            # Parse document based on file type
            file_ext = Path(file_path).suffix.lower()

            if file_ext == ".docx":
                story_text = self.parse_docx(file_path)
            elif file_ext == ".pdf":
                story_text = self.parse_pdf(file_path)
            else:
                messagebox.showerror(
                    "Unsupported Format",
                    f"File type '{file_ext}' is not supported.\n\nSupported formats:\n- .docx (Word)\n- .pdf (PDF)"
                )
                self.story_text.delete("1.0", "end")
                return

            # Update story text field
            self.story_text.delete("1.0", "end")
            self.story_text.insert("1.0", story_text)

            messagebox.showinfo(
                "Document Loaded",
                f"Successfully loaded story from:\n{Path(file_path).name}\n\n{len(story_text)} characters extracted"
            )

        except Exception as e:
            messagebox.showerror(
                "Error Loading Document",
                f"Failed to parse document:\n\n{str(e)}\n\nPlease check the file format and try again."
            )
            self.story_text.delete("1.0", "end")

    def browse_save_location(self):
        """Let user choose where to save the game project."""
        folder_path = filedialog.askdirectory(
            title="Choose where to save your game project",
            initialdir=str(self.save_location.absolute())
        )

        if folder_path:
            self.save_location = Path(folder_path)
            self.save_location_entry.configure(state="normal")
            self.save_location_entry.delete(0, "end")
            self.save_location_entry.insert(0, str(self.save_location.absolute()))
            self.save_location_entry.configure(state="readonly")

    def parse_docx(self, file_path: str) -> str:
        """Parse text from .docx file."""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx library not installed. Run: pip install python-docx")

        doc = Document(file_path)
        paragraphs = []

        for para in doc.paragraphs:
            text = para.text.strip()
            if text:  # Skip empty paragraphs
                paragraphs.append(text)

        return "\n\n".join(paragraphs)

    def parse_pdf(self, file_path: str) -> str:
        """Parse text from PDF file."""
        if not PDF_AVAILABLE:
            raise ImportError("PyPDF2 library not installed. Run: pip install PyPDF2")

        reader = PdfReader(file_path)
        text_parts = []

        for page in reader.pages:
            text = page.extract_text()
            if text.strip():
                text_parts.append(text.strip())

        # Join pages with double newline
        full_text = "\n\n".join(text_parts)

        # Clean up common PDF artifacts
        full_text = full_text.replace("\x00", "")  # Remove null bytes
        full_text = "\n".join(line for line in full_text.split("\n") if line.strip())  # Remove empty lines

        return full_text

    # ========================================================================
    # AI STORY ENHANCEMENT
    # ========================================================================

    def _start_spinner(self):
        """Start processing spinner next to Story Summary label."""
        self._spinner_running = True
        self._spinner_idx = 0
        self._animate_spinner()

    def _stop_spinner(self):
        """Stop the processing spinner."""
        self._spinner_running = False
        try:
            self.story_spinner.configure(text="")
        except:
            pass

    def _animate_spinner(self):
        """Animate the spinner label."""
        if not self._spinner_running:
            return
        chars = ["|   Processing", "/   Processing", "-   Processing", "*   Processing"]
        try:
            self.story_spinner.configure(text=chars[self._spinner_idx % 4])
            self._spinner_idx += 1
            self.window.after(200, self._animate_spinner)
        except:
            pass

    def enhance_story(self, enhancement_type):
        """Enhance story with AI (placeholder for now)."""
        current_story = self.story_text.get("1.0", "end").strip()

        # Check if story is empty or still has placeholder text
        if not current_story or "Write your game story here" in current_story or "Example:" in current_story:
            messagebox.showwarning(
                "No Story",
                "Please write your own story first!\n\n1. Clear the example text\n2. Write 2-3 lines of your story\n3. Then click enhance"
            )
            return

        # Check minimum length
        if len(current_story) < 50:
            messagebox.showwarning(
                "Story Too Short",
                "Please write at least 2-3 sentences (50+ characters) before enhancing."
            )
            return

        # Save original
        self.original_story = current_story

        # Show spinner instead of clearing text
        self.story_text.configure(state="disabled")
        self._start_spinner()


        # Run enhancement in thread
        thread = threading.Thread(
            target=self._enhance_story_thread,
            args=(current_story, self.genre_combo.get(), enhancement_type),
            daemon=True
        )
        thread.start()

    def _enhance_story_thread(self, current_story, genre, enhancement_type):
        """Background thread for story enhancement."""
        try:
            print(f"\n[START] AI enhancement: {enhancement_type}")
            print(f"[INFO] Story length: {len(current_story)} characters")
            print(f"[INFO] Genre: {genre}")

            from config.local_ai_client import LocalAIClient
            # Use faster 8B model for story enhancement (10x faster than 70B)
            ai_client = LocalAIClient(model="llama3.1:8b")

            prompts = {
                "expand": f"""Expand this game story into 2-3 detailed paragraphs (max 300 words):

{current_story}

Include: protagonist, setting, conflict, twist. Output only the story.""",

                "characters": f"""Add memorable characters to this story (max 250 words):

{current_story}

Include: protagonist details, antagonist, supporting cast. Output only the story.""",

                "twist": f"""Add a plot twist to this story (max 250 words):

{current_story}

Include a surprising twist that changes everything. Output only the story.""",

                "polish": f"""Polish this game story (max 250 words):

{current_story}

Improve: style, flow, emotional impact. Output only the story."""
            }

            prompt = prompts.get(enhancement_type, prompts["expand"])
            print(f"[GENERATING] Prompt: {len(prompt)} chars, Max tokens: 400")

            # Generate with output limit for faster response
            enhanced_story = ai_client.generate(
                prompt,
                temperature=0.7,
                num_predict=400  # Limit output tokens for speed (~300 words)
            )

            print(f"[SUCCESS] AI generation complete! Output: {len(enhanced_story)} chars")
            self.window.after(0, self._update_enhanced_story, enhanced_story)

        except Exception as e:
            error_msg = f"[ERROR] Enhancement failed: {str(e)}"
            print(error_msg)
            import traceback
            traceback.print_exc()
            self.window.after(0, self._enhancement_error, str(e))

    def _update_enhanced_story(self, enhanced_story):
        """Update UI with enhanced story."""
        self._stop_spinner()
        self.story_text.configure(state="normal")
        self.story_text.delete("1.0", "end")
        self.story_text.insert("1.0", enhanced_story)

        result = messagebox.askyesno(
            "Story Enhanced!",
            "AI has enhanced your story! Keep this version?",
            icon="question"
        )

        if not result and hasattr(self, "original_story"):
            self.story_text.delete("1.0", "end")
            self.story_text.insert("1.0", self.original_story)

    def _enhancement_error(self, error_message):
        """Handle enhancement error."""
        self._stop_spinner()
        self.story_text.configure(state="normal")
        self.story_text.delete("1.0", "end")
        if hasattr(self, "original_story"):
            self.story_text.insert("1.0", self.original_story)
        else:
            self.story_text.insert("1.0", "Write your game story here...")
        messagebox.showerror("Enhancement Failed", f"Error: {error_message}")

    def start_generation(self):
        """Start game generation with all AI agents."""
        # Validate inputs
        title = self.title_entry.get().strip()
        genre = self.genre_combo.get()
        story = self.story_text.get("1.0", "end").strip()

        if not title:
            messagebox.showwarning("Missing Title", "Please enter a game title.")
            return

        if not story or "Write your game story here" in story or len(story) < 50:
            messagebox.showwarning("Missing Story", "Please write or enhance your story first (at least 50 characters).")
            return

        # Confirm generation
        result = messagebox.askyesno(
            "Generate Game?",
            f"Ready to generate: {title}\n\n"
            f"Genre: {genre}\n"
            f"Story: {len(story)} characters\n\n"
            f"This will take 10-20 minutes.\n"
            f"Continue?"
        )

        if not result:
            return

        # Start generation in background thread
        thread = threading.Thread(
            target=self._generate_game_thread,
            args=(title, genre, story),
            daemon=True
        )
        thread.start()

        # Switch to progress view
        self.show_generation_progress()

    def _generate_game_thread(self, title, genre, story):
        """Background thread for game generation."""
        try:
            print("\n" + "=" * 70)
            print(f"[GAME GENERATION STARTED] {title}")
            print("=" * 70)

            # Update progress
            self.window.after(0, self._update_progress, "Initializing AI agents...", 0.1)

            # Import orchestrator
            from orchestrator.main import GameOrchestrator
            from config.game_definition import GameDefinition

            # Create game definition with correct field names
            game_def = GameDefinition(
                game_title=title,
                genre=genre,
                story_summary=story,
                gameplay_elements=[
                    {"movement": {"walk": True, "run": True, "jump": True}},
                    {"combat": {"weapon": "pistol", "melee": True}},
                    {"exploration": {"interactive_objects": True, "secrets": True}},
                ],
                art_style="low-poly 3D",
                audio_mood="mysterious",
                target_duration="15-20 minutes",
                difficulty="medium"
            )

            self.window.after(0, self._update_progress, "Saving game definition...", 0.2)

            # Save game definition to YAML
            import tempfile, os
            save_dir = Path(str(self.save_location))
            save_dir.mkdir(parents=True, exist_ok=True)
            yaml_path = str(save_dir / f"{title.replace(chr(32), '_')}_definition.yaml")
            game_def.to_yaml(yaml_path)
            print(f"[INFO] Game definition saved to: {yaml_path}")

            self.window.after(0, self._update_progress, "Initializing orchestrator...", 0.3)

            # Initialize orchestrator
            orchestrator = GameOrchestrator(output_dir=str(self.save_location))

            self.window.after(0, self._update_progress, "Running AI agents...", 0.4)

            # Run generation
            result = orchestrator.generate_game(yaml_path)
            success = result is not None

            if success:
                self.window.after(0, self._generation_complete, title)
            else:
                self.window.after(0, self._generation_error, "Game generation failed")

        except Exception as e:
            print(f"[ERROR] Game generation failed: {str(e)}")
            import traceback
            traceback.print_exc()
            self.window.after(0, self._generation_error, str(e))

    def show_generation_progress(self):
        """Show generation progress screen."""
        self.clear_main_frame()

        # Progress container
        progress_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        progress_container.pack(fill="both", expand=True, padx=50, pady=50)

        # Title
        title_label = ctk.CTkLabel(
            progress_container,
            text="Generating Your Game...",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text_primary"]
        )
        title_label.pack(pady=(0, 30))

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            progress_container,
            width=600,
            height=20,
            corner_radius=10
        )
        self.progress_bar.pack(pady=20)
        self.progress_bar.set(0)

        # Status label
        self.status_label = ctk.CTkLabel(
            progress_container,
            text="Starting...",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        self.status_label.pack(pady=10)

        # Log output
        self.log_output = ctk.CTkTextbox(
            progress_container,
            width=800,
            height=300,
            font=ctk.CTkFont(family="Consolas", size=11)
        )
        self.log_output.pack(pady=20, fill="both", expand=True)

    def _update_progress(self, message, progress):
        """Update progress bar and message."""
        self.status_label.configure(text=message)
        self.progress_bar.set(progress)
        self.log_output.insert("end", f"{message}\n")
        self.log_output.see("end")

    def _generation_complete(self, game_title):
        """Handle successful generation."""
        self.progress_bar.set(1.0)
        self.status_label.configure(text="Generation Complete!")

        messagebox.showinfo(
            "Success!",
            f"Game '{game_title}' generated successfully!\n\n"
            f"Location: {self.save_location}\n\n"
            f"You can now play your game!"
        )

        self.show_library()

    def _generation_error(self, error_msg):
        """Handle generation error."""
        messagebox.showerror(
            "Generation Failed",
            f"An error occurred during generation:\n\n{error_msg}\n\n"
            f"Check the logs for details."
        )

    # ========================================================================
    # OTHER SCREENS (Placeholder implementations)
    # ========================================================================

    def show_library(self):
        """Show games library (placeholder)."""
        self.clear_main_frame()
        self.set_active_nav("Library")

        label = ctk.CTkLabel(
            self.main_frame,
            text="Library (Coming Soon)",
            font=ctk.CTkFont(size=24)
        )
        label.place(relx=0.5, rely=0.5, anchor="center")

    def show_ai_engine(self):
        """Show AI engine info (placeholder)."""
        self.clear_main_frame()
        self.set_active_nav("AI Engine")

        label = ctk.CTkLabel(
            self.main_frame,
            text="AI Engine (Coming Soon)",
            font=ctk.CTkFont(size=24)
        )
        label.place(relx=0.5, rely=0.5, anchor="center")

    def show_status(self):
        """Show system status (placeholder)."""
        self.clear_main_frame()
        self.set_active_nav("System")

        label = ctk.CTkLabel(
            self.main_frame,
            text="System Status (Coming Soon)",
            font=ctk.CTkFont(size=24)
        )
        label.place(relx=0.5, rely=0.5, anchor="center")

    def run(self):
        """Start the application."""
        self.window.mainloop()


def main():
    """Main entry point."""
    app = AIGameStudioProfessional()
    app.run()


if __name__ == "__main__":
    main()
