#!/usr/bin/env python3
"""
AI Game Studio - Windows Desktop Application

Modern GUI interface for generating games with AI.
"""

import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from typing import Optional
import threading
import queue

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
from config.model_selector import get_system_ram_gb, print_hardware_info
from agents.story_designer import StoryDesignerAgent
from agents.artist_2d import Artist2DAgent
from agents.code_generator import CodeGeneratorAgent


# Set appearance
ctk.set_appearance_mode("dark")  # Modes: "dark", "light", "system"
ctk.set_default_color_theme("blue")  # Themes: "blue", "green", "dark-blue"


class AIGameStudioGUI:
    """Main GUI application for AI Game Studio."""

    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("AI Game Studio v0.2.0")
        self.window.geometry("1200x800")

        # Set window icon (optional)
        # self.window.iconbitmap("icon.ico")

        # Output directory
        self.output_dir = Path("generated_games")
        self.output_dir.mkdir(exist_ok=True)

        # Progress tracking
        self.generation_queue = queue.Queue()
        self.is_generating = False

        # Build UI
        self.create_layout()
        self.show_home()

    def create_layout(self):
        """Create main application layout."""

        # Configure grid
        self.window.grid_columnconfigure(1, weight=1)
        self.window.grid_rowconfigure(0, weight=1)

        # Sidebar navigation
        self.sidebar = ctk.CTkFrame(self.window, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(6, weight=1)  # Spacer

        # Logo/Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="🎮 AI Game Studio",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))

        # Navigation buttons
        self.nav_home = ctk.CTkButton(
            self.sidebar,
            text="🏠 Home",
            command=self.show_home,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.nav_home.grid(row=1, column=0, padx=20, pady=10)

        self.nav_new_game = ctk.CTkButton(
            self.sidebar,
            text="✨ New Game",
            command=self.show_new_game,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.nav_new_game.grid(row=2, column=0, padx=20, pady=10)

        self.nav_library = ctk.CTkButton(
            self.sidebar,
            text="📚 Library",
            command=self.show_library,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.nav_library.grid(row=3, column=0, padx=20, pady=10)

        self.nav_ai_engine = ctk.CTkButton(
            self.sidebar,
            text="⚙️ AI Engine",
            command=self.show_ai_engine,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.nav_ai_engine.grid(row=4, column=0, padx=20, pady=10)

        self.nav_status = ctk.CTkButton(
            self.sidebar,
            text="📊 System Status",
            command=self.show_status,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.nav_status.grid(row=5, column=0, padx=20, pady=10)

        # Theme toggle
        self.theme_switch = ctk.CTkSwitch(
            self.sidebar,
            text="Dark Mode",
            command=self.toggle_theme,
            onvalue="dark",
            offvalue="light"
        )
        self.theme_switch.grid(row=7, column=0, padx=20, pady=(10, 20))
        self.theme_switch.select()

        # Main content area
        self.main_frame = ctk.CTkFrame(self.window, corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)

    def toggle_theme(self):
        """Toggle between dark and light mode."""
        mode = self.theme_switch.get()
        ctk.set_appearance_mode(mode)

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

        # Scrollable content
        content = ctk.CTkScrollableFrame(self.main_frame)
        content.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure(0, weight=1)

        # Welcome header
        welcome = ctk.CTkLabel(
            content,
            text="Welcome to AI Game Studio",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        welcome.grid(row=0, column=0, pady=(0, 10))

        subtitle = ctk.CTkLabel(
            content,
            text="Generate complete playable games from simple descriptions\n100% free • Runs locally • Unlimited usage",
            font=ctk.CTkFont(size=16),
            text_color="gray"
        )
        subtitle.grid(row=1, column=0, pady=(0, 30))

        # Feature cards
        self.create_feature_card(
            content,
            "🚀 Quick Start",
            "Click 'New Game' to create your first game.\nDescribe your idea and let AI do the rest.",
            2
        )

        self.create_feature_card(
            content,
            "📖 Story Designer",
            "AI creates complete narratives with characters, dialogue, and story beats.",
            3
        )

        self.create_feature_card(
            content,
            "🎨 Art Generator",
            "Automatically generates all sprites and visual assets for your game.",
            4
        )

        self.create_feature_card(
            content,
            "💻 Code Generator",
            "Writes complete game code with all mechanics and gameplay systems.",
            5
        )

        # Quick action button
        quick_start = ctk.CTkButton(
            content,
            text="Create Your First Game →",
            command=self.show_new_game,
            height=50,
            font=ctk.CTkFont(size=18, weight="bold"),
            fg_color="#2B9348",
            hover_color="#1A5928"
        )
        quick_start.grid(row=6, column=0, pady=30, sticky="ew")

    def create_feature_card(self, parent, title, description, row):
        """Create a feature card."""
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=row, column=0, pady=10, sticky="ew")

        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w"
        )
        title_label.pack(padx=20, pady=(15, 5), anchor="w")

        desc_label = ctk.CTkLabel(
            card,
            text=description,
            font=ctk.CTkFont(size=14),
            text_color="gray",
            anchor="w",
            justify="left"
        )
        desc_label.pack(padx=20, pady=(5, 15), anchor="w")

    # ========================================================================
    # NEW GAME SCREEN
    # ========================================================================

    def show_new_game(self):
        """Show new game creation form."""
        self.clear_main_frame()

        # Scrollable content
        content = ctk.CTkScrollableFrame(self.main_frame)
        content.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkLabel(
            content,
            text="Create New Game",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        header.grid(row=0, column=0, pady=(0, 20), sticky="w")

        # Form fields
        row = 1

        # Game Title
        ctk.CTkLabel(content, text="Game Title *", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, pady=(10, 5), sticky="w"
        )
        row += 1
        self.title_entry = ctk.CTkEntry(content, placeholder_text="e.g., The Lost Temple", height=40)
        self.title_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1

        # Genre
        ctk.CTkLabel(content, text="Genre *", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, pady=(10, 5), sticky="w"
        )
        row += 1
        self.genre_combo = ctk.CTkComboBox(
            content,
            values=[
                "3D First-Person Shooter (FPS)",
                "3D Third-Person Adventure",
                "3D First-Person Mystery/Horror",
                "3D Puzzle Game",
                "3D Platformer",
                "2D Platformer",
                "2D Puzzle",
                "2D Adventure",
                "2D Shooter"
            ],
            height=40
        )
        self.genre_combo.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        self.genre_combo.set("3D First-Person Shooter (FPS)")
        row += 1

        # Story Summary
        ctk.CTkLabel(content, text="Story Summary *", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, pady=(10, 5), sticky="w"
        )
        row += 1
        self.story_text = ctk.CTkTextbox(content, height=150)
        self.story_text.grid(row=row, column=0, pady=(0, 5), sticky="ew")
        self.story_text.insert("1.0", "Describe your game story here...\n\nExample: You are Dr. Elena Reyes, searching for your missing mentor in 'The Lost Temple' - an ancient structure deep in the jungle. Armed with a pistol and flashlight, you must navigate 11 connected areas filled with puzzles, enemies, and dark secrets. Twist ending: your mentor has been dead all along.")
        row += 1

        # AI Story Enhancement Buttons
        enhancement_frame = ctk.CTkFrame(content, fg_color="transparent")
        enhancement_frame.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        enhancement_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        enhance_btn1 = ctk.CTkButton(
            enhancement_frame,
            text="✨ Expand Story",
            command=lambda: self.enhance_story("expand"),
            height=30,
            fg_color="#2B9348",
            hover_color="#1A5928",
            font=ctk.CTkFont(size=12)
        )
        enhance_btn1.grid(row=0, column=0, padx=2, sticky="ew")

        enhance_btn2 = ctk.CTkButton(
            enhancement_frame,
            text="🎭 Add Characters",
            command=lambda: self.enhance_story("characters"),
            height=30,
            fg_color="#2B9348",
            hover_color="#1A5928",
            font=ctk.CTkFont(size=12)
        )
        enhance_btn2.grid(row=0, column=1, padx=2, sticky="ew")

        enhance_btn3 = ctk.CTkButton(
            enhancement_frame,
            text="🎲 Add Plot Twist",
            command=lambda: self.enhance_story("twist"),
            height=30,
            fg_color="#2B9348",
            hover_color="#1A5928",
            font=ctk.CTkFont(size=12)
        )
        enhance_btn3.grid(row=0, column=2, padx=2, sticky="ew")

        enhance_btn4 = ctk.CTkButton(
            enhancement_frame,
            text="✍️ Professional Polish",
            command=lambda: self.enhance_story("polish"),
            height=30,
            fg_color="#2B9348",
            hover_color="#1A5928",
            font=ctk.CTkFont(size=12)
        )
        enhance_btn4.grid(row=0, column=3, padx=2, sticky="ew")

        # Add hint label
        hint_label = ctk.CTkLabel(
            enhancement_frame,
            text="💡 Tip: Write 2-3 lines and use AI to expand into a complete story!",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        hint_label.grid(row=1, column=0, columnspan=4, pady=(5, 0))

        row += 1

        # Gameplay Elements
        ctk.CTkLabel(content, text="Gameplay Elements", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, pady=(10, 5), sticky="w"
        )
        row += 1
        self.gameplay_text = ctk.CTkTextbox(content, height=100)
        self.gameplay_text.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        self.gameplay_text.insert("1.0", "- movement: WASD + mouse look, flashlight toggle\n- weapons: Pistol, shotgun\n- puzzles: Light reflection, lever switches, platform alignment\n- enemies: Temple guards, creatures\n- exploration: 11 connected areas\n- goal: Find your mentor and escape")
        row += 1

        # Art Style
        ctk.CTkLabel(content, text="Art Style", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, pady=(10, 5), sticky="w"
        )
        row += 1
        self.art_entry = ctk.CTkEntry(content, placeholder_text="e.g., Dark atmospheric 3D, realistic lighting, Uncharted-style", height=40)
        self.art_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1

        # Target Duration
        ctk.CTkLabel(content, text="Target Duration", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, pady=(10, 5), sticky="w"
        )
        row += 1
        self.duration_combo = ctk.CTkComboBox(
            content,
            values=["15 minutes", "30 minutes", "45 minutes", "60 minutes", "90 minutes", "120 minutes"],
            height=40
        )
        self.duration_combo.grid(row=row, column=0, pady=(0, 20), sticky="ew")
        self.duration_combo.set("60 minutes")
        row += 1

        # Generate button
        self.generate_btn = ctk.CTkButton(
            content,
            text="🚀 Generate Game",
            command=self.start_generation,
            height=50,
            font=ctk.CTkFont(size=18, weight="bold"),
            fg_color="#2B9348",
            hover_color="#1A5928"
        )
        self.generate_btn.grid(row=row, column=0, pady=20, sticky="ew")
        row += 1

        # Progress section (hidden initially)
        self.progress_frame = ctk.CTkFrame(content, corner_radius=10)
        self.progress_label = ctk.CTkLabel(
            self.progress_frame,
            text="",
            font=ctk.CTkFont(size=14)
        )
        self.progress_bar = ctk.CTkProgressBar(self.progress_frame)
        self.progress_bar.set(0)

        self.progress_log = ctk.CTkTextbox(self.progress_frame, height=200)

    def enhance_story(self, enhancement_type):
        """Enhance the story using AI."""
        # Get current story
        current_story = self.story_text.get("1.0", "end").strip()

        if not current_story or current_story == "Describe your game story here...":
            messagebox.showwarning("No Story", "Please write at least 2-3 lines of story first!")
            return

        # Save original story for undo
        self.original_story = current_story

        # Show loading message
        self.story_text.delete("1.0", "end")
        self.story_text.insert("1.0", "✨ AI is enhancing your story...\n\nThis takes 30-60 seconds...")
        self.story_text.configure(state="disabled")

        # Get genre for context
        genre = self.genre_combo.get()

        # Run enhancement in background thread
        thread = threading.Thread(
            target=self._enhance_story_thread,
            args=(current_story, genre, enhancement_type),
            daemon=True
        )
        thread.start()

    def _enhance_story_thread(self, current_story, genre, enhancement_type):
        """Background thread for story enhancement."""
        try:
            from config.local_ai_client import LocalAIClient

            ai_client = LocalAIClient(model="llama3.1:70b")

            # Build enhancement prompt based on type
            prompts = {
                "expand": f"""You are a professional game writer. Take this brief game story and expand it into a complete, detailed narrative suitable for a {genre} game.

Original story:
{current_story}

Expand this into 3-4 paragraphs that include:
- Detailed protagonist background and motivation
- Clear setting and atmosphere
- Main conflict and stakes
- Key story beats
- Compelling hook and twist potential

Keep the core idea but add depth, emotion, and professional storytelling. Output ONLY the expanded story, no explanations.""",

                "characters": f"""You are a professional game writer. Take this game story and enrich it with deep, memorable characters.

Original story:
{current_story}

Genre: {genre}

Enhance the story by adding:
- Detailed protagonist with personality, fears, and desires
- Compelling antagonist or opposing force
- Supporting characters with distinct personalities
- Character relationships and dynamics
- Character growth arc

Rewrite the story to showcase these characters while keeping the plot. Output ONLY the enhanced story, no explanations.""",

                "twist": f"""You are a professional game writer specializing in plot twists. Take this story and add a surprising, satisfying twist.

Original story:
{current_story}

Genre: {genre}

Add a major plot twist that:
- Completely recontextualizes the story
- Is foreshadowed but unexpected
- Creates emotional impact
- Works well for a {genre} game

Rewrite the story to build toward this twist. Output ONLY the story with twist, no explanations.""",

                "polish": f"""You are a professional game writer and editor. Polish this game story to professional, publishable quality.

Original story:
{current_story}

Genre: {genre}

Improve:
- Writing style and flow
- Emotional impact and engagement
- Clarity and conciseness
- Tone appropriate for {genre}
- Grammar and word choice

Keep the same length and core plot. Output ONLY the polished story, no explanations."""
            }

            prompt = prompts.get(enhancement_type, prompts["expand"])

            # Generate enhanced story
            enhanced_story = ai_client.generate(prompt, max_tokens=800)

            # Update UI on main thread
            self.window.after(0, self._update_enhanced_story, enhanced_story)

        except Exception as e:
            self.window.after(0, self._enhancement_error, str(e))

    def _update_enhanced_story(self, enhanced_story):
        """Update UI with enhanced story."""
        self.story_text.configure(state="normal")
        self.story_text.delete("1.0", "end")
        self.story_text.insert("1.0", enhanced_story)

        # Show success message with undo option
        result = messagebox.askyesno(
            "Story Enhanced! ✨",
            "AI has enhanced your story!\n\nDo you like the new version?\n\n"
            "Yes = Keep it\n"
            "No = Revert to original",
            icon="question"
        )

        if not result and hasattr(self, 'original_story'):
            # Revert to original
            self.story_text.delete("1.0", "end")
            self.story_text.insert("1.0", self.original_story)
            messagebox.showinfo("Reverted", "Story has been reverted to your original version.")

    def _enhancement_error(self, error_message):
        """Handle enhancement error."""
        self.story_text.configure(state="normal")
        self.story_text.delete("1.0", "end")
        if hasattr(self, 'original_story'):
            self.story_text.insert("1.0", self.original_story)
        else:
            self.story_text.insert("1.0", "Describe your game story here...")

        messagebox.showerror(
            "Enhancement Failed",
            f"Could not enhance story:\n\n{error_message}\n\n"
            "Your original text has been restored."
        )

    def start_generation(self):
        """Start game generation process."""
        # Validate inputs
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showerror("Error", "Please enter a game title")
            return

        story = self.story_text.get("1.0", "end").strip()
        if not story or story == "Describe your game story here...":
            messagebox.showerror("Error", "Please enter a story summary")
            return

        # Show progress UI
        self.progress_frame.grid(row=100, column=0, pady=20, sticky="ew")
        self.progress_label.pack(padx=20, pady=(15, 5))
        self.progress_bar.pack(padx=20, pady=10, fill="x")
        self.progress_log.pack(padx=20, pady=(10, 15), fill="both", expand=True)

        self.progress_label.configure(text="🚀 Starting generation...")
        self.progress_bar.set(0)
        self.progress_log.delete("1.0", "end")

        # Disable generate button
        self.generate_btn.configure(state="disabled", text="Generating...")

        # Create game definition
        gameplay = self.gameplay_text.get("1.0", "end").strip()

        game_data = {
            "game_title": title,
            "genre": self.genre_combo.get(),
            "story_summary": story,
            "gameplay_elements": gameplay,
            "art_style": self.art_entry.get() or "Pixel art",
            "target_duration": self.duration_combo.get(),
            "difficulty": "medium"
        }

        # Start generation in background thread
        thread = threading.Thread(target=self.generate_game, args=(game_data,), daemon=True)
        thread.start()

        # Start progress monitoring
        self.monitor_progress()

    def generate_game(self, game_data):
        """Generate game in background thread."""
        try:
            # Create game definition
            game_def = GameDefinition(**game_data)

            # Determine output path
            safe_name = "".join(c for c in game_def.game_title if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_name = safe_name.replace(' ', '_').lower()
            output_path = self.output_dir / safe_name
            output_path.mkdir(exist_ok=True, parents=True)

            # Phase 1: Story Generation
            self.log_progress(0.1, "📖 Phase 1: Generating story...")
            story_agent = StoryDesignerAgent()
            story_data = story_agent.generate_story(game_def)

            # Save story
            import json
            story_file = output_path / "story.json"
            with open(story_file, "w") as f:
                json.dump(story_data.model_dump(), f, indent=2)

            self.log_progress(0.3, f"✅ Story complete! ({len(story_data.characters)} characters)")

            # Phase 2: Art Generation
            self.log_progress(0.4, "🎨 Phase 2: Generating sprites...")
            art_agent = Artist2DAgent(use_ai=False)
            sprites_dir = output_path / "sprites"
            assets = art_agent.generate_assets(game_def, story_data, sprites_dir)

            total_sprites = sum(len(v) for v in assets.values())
            self.log_progress(0.6, f"✅ Art complete! ({total_sprites} sprites)")

            # Phase 3: Code Generation
            self.log_progress(0.7, "💻 Phase 3: Generating game code...")
            code_agent = CodeGeneratorAgent()
            code_dir = output_path / "game"
            main_file = code_agent.generate_code(game_def, story_data, code_dir)

            self.log_progress(0.9, "✅ Code complete!")

            # Complete
            self.log_progress(1.0, f"✨ Game generation complete!\n\nSaved to: {output_path}")

            self.generation_queue.put(("success", output_path))

        except Exception as e:
            self.generation_queue.put(("error", str(e)))

    def log_progress(self, progress, message):
        """Log progress message."""
        self.generation_queue.put(("progress", progress, message))

    def monitor_progress(self):
        """Monitor generation progress."""
        try:
            while True:
                msg = self.generation_queue.get_nowait()

                if msg[0] == "progress":
                    _, progress, text = msg
                    self.progress_bar.set(progress)
                    self.progress_log.insert("end", text + "\n")
                    self.progress_log.see("end")

                elif msg[0] == "success":
                    _, output_path = msg
                    self.progress_bar.set(1.0)
                    self.generate_btn.configure(state="normal", text="🚀 Generate Game")
                    messagebox.showinfo(
                        "Success!",
                        f"Game generated successfully!\n\nLocation: {output_path}\n\nClick 'Library' to see your game."
                    )
                    return

                elif msg[0] == "error":
                    _, error = msg
                    self.generate_btn.configure(state="normal", text="🚀 Generate Game")
                    messagebox.showerror("Error", f"Generation failed:\n\n{error}")
                    return

        except queue.Empty:
            pass

        # Schedule next check
        self.window.after(100, self.monitor_progress)

    # ========================================================================
    # LIBRARY SCREEN
    # ========================================================================

    def show_library(self):
        """Show games library."""
        self.clear_main_frame()

        # Scrollable content
        content = ctk.CTkScrollableFrame(self.main_frame)
        content.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkLabel(
            content,
            text="Your Games Library",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        header.grid(row=0, column=0, pady=(0, 20), sticky="w")

        # Get generated games
        if not self.output_dir.exists():
            no_games = ctk.CTkLabel(
                content,
                text="No games yet. Click 'New Game' to create your first game!",
                font=ctk.CTkFont(size=16),
                text_color="gray"
            )
            no_games.grid(row=1, column=0, pady=50)
            return

        games = [d for d in self.output_dir.iterdir() if d.is_dir()]

        if not games:
            no_games = ctk.CTkLabel(
                content,
                text="No games yet. Click 'New Game' to create your first game!",
                font=ctk.CTkFont(size=16),
                text_color="gray"
            )
            no_games.grid(row=1, column=0, pady=50)
            return

        # Display game cards
        for i, game_dir in enumerate(games, 1):
            self.create_game_card(content, game_dir, i)

    def create_game_card(self, parent, game_dir, row):
        """Create a game card in the library."""
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=row, column=0, pady=10, sticky="ew")
        card.grid_columnconfigure(1, weight=1)

        # Game title
        title = game_dir.name.replace('_', ' ').title()
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w"
        )
        title_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(15, 5), sticky="w")

        # Check completeness
        has_story = (game_dir / "story.json").exists()
        has_sprites = (game_dir / "sprites").exists()
        has_code = (game_dir / "game" / "main.py").exists()

        status = "✅ Complete" if (has_story and has_sprites and has_code) else "⚠️ Incomplete"
        status_label = ctk.CTkLabel(
            card,
            text=status,
            font=ctk.CTkFont(size=14),
            text_color="green" if "Complete" in status else "orange",
            anchor="w"
        )
        status_label.grid(row=1, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="w")

        # Buttons
        play_btn = ctk.CTkButton(
            card,
            text="▶️ Play",
            command=lambda: self.play_game(game_dir),
            width=100,
            height=35
        )
        play_btn.grid(row=2, column=0, padx=20, pady=(0, 15), sticky="w")

        open_btn = ctk.CTkButton(
            card,
            text="📁 Open Folder",
            command=lambda: self.open_game_folder(game_dir),
            width=120,
            height=35,
            fg_color="gray40",
            hover_color="gray30"
        )
        open_btn.grid(row=2, column=1, padx=20, pady=(0, 15), sticky="e")

    def play_game(self, game_dir):
        """Launch a game."""
        main_file = game_dir / "game" / "main.py"
        if not main_file.exists():
            messagebox.showerror("Error", "Game code not found!")
            return

        import subprocess
        try:
            subprocess.Popen([sys.executable, str(main_file)], cwd=str(main_file.parent))
            messagebox.showinfo("Launching", f"Game is starting...")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch game:\n{e}")

    def open_game_folder(self, game_dir):
        """Open game folder in file explorer."""
        import subprocess
        subprocess.Popen(f'explorer "{game_dir}"')

    # ========================================================================
    # AI ENGINE SCREEN
    # ========================================================================

    def show_ai_engine(self):
        """Show AI Engine information and settings."""
        self.clear_main_frame()

        # Scrollable content
        content = ctk.CTkScrollableFrame(self.main_frame)
        content.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkLabel(
            content,
            text="AI Game Engine",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        header.grid(row=0, column=0, pady=(0, 10), sticky="w")

        subtitle = ctk.CTkLabel(
            content,
            text="Powered by free local AI models running on your machine",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        subtitle.grid(row=1, column=0, pady=(0, 30), sticky="w")

        # AI Agents section
        agents_label = ctk.CTkLabel(
            content,
            text="🤖 AI Agents",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        agents_label.grid(row=2, column=0, pady=(10, 15), sticky="w")

        # Story Designer
        self.create_agent_card(
            content,
            "📖 Story Designer Agent",
            "Model: llama3.1:70b (42 GB)\nGenerates complete narratives with characters, dialogue, and story beats.\nQuality: Excellent • Speed: 1-3 minutes",
            3
        )

        # 2D Artist
        self.create_agent_card(
            content,
            "🎨 2D Artist Agent",
            "Model: Placeholder Mode (MVP)\nGenerates colored sprite rectangles for rapid prototyping.\nUpgrade: Phase 3 will add Stable Diffusion XL for professional sprites.",
            4
        )

        # Code Generator
        self.create_agent_card(
            content,
            "💻 Code Generator Agent",
            "Model: codellama:70b (38 GB)\nWrites complete game code with mechanics, physics, and gameplay systems.\nQuality: Excellent • Speed: 1-2 minutes",
            5
        )

        # Coming Soon section
        coming_label = ctk.CTkLabel(
            content,
            text="🚀 Coming Soon",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        coming_label.grid(row=6, column=0, pady=(30, 15), sticky="w")

        self.create_agent_card(
            content,
            "🎵 Music Composer Agent (Phase 2)",
            "Model: MusicGen\nGenerates background music, themes, and adaptive soundtracks.",
            7
        )

        self.create_agent_card(
            content,
            "🔊 SFX Designer Agent (Phase 2)",
            "Model: AudioCraft\nCreates 50-100 sound effects for all game events.",
            8
        )

        self.create_agent_card(
            content,
            "🎬 Cinematic Director (Phase 3)",
            "Model: Stable Video Diffusion\nGenerates 5-10 minute opening/ending cinematics.",
            9
        )

        self.create_agent_card(
            content,
            "🎮 3D Artist Agent (Phase 4)",
            "Model: TripoSR\nGenerates 3D models and environments for 3D games.",
            10
        )

        # Settings section
        settings_label = ctk.CTkLabel(
            content,
            text="⚙️ Generation Settings",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        settings_label.grid(row=11, column=0, pady=(30, 15), sticky="w")

        settings_card = ctk.CTkFrame(content, corner_radius=10)
        settings_card.grid(row=12, column=0, pady=10, sticky="ew")

        # Quality setting
        quality_label = ctk.CTkLabel(
            settings_card,
            text="Generation Quality:",
            font=ctk.CTkFont(size=14)
        )
        quality_label.pack(padx=20, pady=(15, 5), anchor="w")

        quality_slider = ctk.CTkSlider(
            settings_card,
            from_=1,
            to=3,
            number_of_steps=2
        )
        quality_slider.pack(padx=20, pady=(5, 5), fill="x")
        quality_slider.set(2)

        quality_desc = ctk.CTkLabel(
            settings_card,
            text="Fast (1) • Balanced (2) • Best Quality (3)",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        quality_desc.pack(padx=20, pady=(0, 15), anchor="w")

    def create_agent_card(self, parent, title, description, row):
        """Create an agent info card."""
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=row, column=0, pady=10, sticky="ew")

        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        title_label.pack(padx=20, pady=(15, 5), anchor="w")

        desc_label = ctk.CTkLabel(
            card,
            text=description,
            font=ctk.CTkFont(size=13),
            text_color="gray",
            anchor="w",
            justify="left"
        )
        desc_label.pack(padx=20, pady=(5, 15), anchor="w")

    # ========================================================================
    # SYSTEM STATUS SCREEN
    # ========================================================================

    def show_status(self):
        """Show system status."""
        self.clear_main_frame()

        # Scrollable content
        content = ctk.CTkScrollableFrame(self.main_frame)
        content.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkLabel(
            content,
            text="System Status",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        header.grid(row=0, column=0, pady=(0, 20), sticky="w")

        # Hardware info
        hw_label = ctk.CTkLabel(
            content,
            text="💻 Hardware",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        hw_label.grid(row=1, column=0, pady=(10, 15), sticky="w")

        # Get hardware info
        import psutil
        ram_gb = psutil.virtual_memory().total / (1024**3)

        hw_card = ctk.CTkFrame(content, corner_radius=10)
        hw_card.grid(row=2, column=0, pady=10, sticky="ew")

        hw_text = f"RAM: {ram_gb:.1f} GB\n"

        try:
            import subprocess
            gpu_result = subprocess.run(
                ["wmic", "path", "win32_VideoController", "get", "name"],
                capture_output=True,
                text=True
            )
            if gpu_result.returncode == 0:
                gpu_lines = [l.strip() for l in gpu_result.stdout.split('\n') if l.strip() and 'Name' not in l]
                if gpu_lines:
                    hw_text += f"GPU: {gpu_lines[0]}"
        except:
            hw_text += "GPU: Detection failed"

        hw_info = ctk.CTkLabel(
            hw_card,
            text=hw_text,
            font=ctk.CTkFont(size=14),
            anchor="w",
            justify="left"
        )
        hw_info.pack(padx=20, pady=15, anchor="w")

        # Models status
        models_label = ctk.CTkLabel(
            content,
            text="📦 AI Models",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        models_label.grid(row=3, column=0, pady=(30, 15), sticky="w")

        models_card = ctk.CTkFrame(content, corner_radius=10)
        models_card.grid(row=4, column=0, pady=10, sticky="ew")

        # Check Ollama models
        try:
            import subprocess
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=5
            )

            if result.returncode == 0 and result.stdout.strip():
                models_text = ctk.CTkTextbox(models_card, height=150)
                models_text.pack(padx=20, pady=15, fill="both", expand=True)
                models_text.insert("1.0", result.stdout)
                models_text.configure(state="disabled")
            else:
                no_models = ctk.CTkLabel(
                    models_card,
                    text="⚠️ No models installed yet.\n\nModels will auto-download on first game generation.",
                    font=ctk.CTkFont(size=14),
                    text_color="orange"
                )
                no_models.pack(padx=20, pady=15)
        except FileNotFoundError:
            error_label = ctk.CTkLabel(
                models_card,
                text="❌ Ollama not installed!\n\nInstall from: https://ollama.com/download",
                font=ctk.CTkFont(size=14),
                text_color="red"
            )
            error_label.pack(padx=20, pady=15)
        except Exception as e:
            error_label = ctk.CTkLabel(
                models_card,
                text=f"⚠️ Could not check models: {e}",
                font=ctk.CTkFont(size=14),
                text_color="orange"
            )
            error_label.pack(padx=20, pady=15)

    def run(self):
        """Start the application."""
        self.window.mainloop()


def main():
    """Main entry point."""
    app = AIGameStudioGUI()
    app.run()


if __name__ == "__main__":
    main()
