#!/usr/bin/env python3
"""
3D Code Generator Agent - Generates Godot 3D game code

Generates complete 3D first-person games using Godot Engine 4.x
"""

from pathlib import Path
from typing import Optional
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.local_ai_client import LocalAIClient


class CodeGenerator3DAgent:
    """AI agent for generating 3D game code (Godot)."""

    def __init__(self):
        """Initialize 3D Code Generator Agent."""
        self.ai_client = LocalAIClient(model="codellama:70b")

    def generate_code(
        self,
        game_def,
        story_data,
        output_dir: Path
    ) -> Path:
        """
        Generate complete Godot 3D game code.

        Args:
            game_def: Game definition with mechanics
            story_data: Story data with narrative structure
            output_dir: Directory to save generated code

        Returns:
            Path to main scene file
        """
        output_dir.mkdir(exist_ok=True, parents=True)

        print(f"💻 3D Code Generator: Generating Godot game...")
        print(f"   Engine: Godot 4.3")
        print(f"   Genre: {game_def.genre}")
        print(f"   Output: {output_dir}")

        # Generate Godot project structure
        self._create_project_structure(output_dir)

        # Generate main player script
        player_script = self._generate_player_controller(game_def, output_dir)
        print(f"   ✓ Player controller: {player_script.name}")

        # Generate main game script
        main_script = self._generate_main_game(game_def, story_data, output_dir)
        print(f"   ✓ Main game script: {main_script.name}")

        # Generate project configuration
        self._generate_project_config(game_def, output_dir)
        print(f"   ✓ Project configuration")

        # Generate README
        self._generate_readme(game_def, output_dir)
        print(f"   ✓ README with instructions")

        return output_dir / "project.godot"

    def _create_project_structure(self, output_dir: Path):
        """Create Godot project directory structure."""
        (output_dir / "scripts").mkdir(exist_ok=True)
        (output_dir / "scenes").mkdir(exist_ok=True)
        (output_dir / "assets").mkdir(exist_ok=True)

    def _generate_player_controller(self, game_def, output_dir: Path) -> Path:
        """Generate first-person player controller script."""

        # Build prompt for AI
        prompt = f"""Generate a GDScript for a 3D first-person player controller in Godot 4.3.

Game: {game_def.game_title}
Genre: {game_def.genre}
Gameplay: {game_def.gameplay_elements}

Requirements:
- CharacterBody3D with first-person camera
- WASD movement with mouse look
- Jumping and gravity
- Flashlight toggle (F key)
- Weapon system (pistol and shotgun)
- Health system
- Smooth movement and camera rotation

Output ONLY the GDScript code, no explanations."""

        # Generate with AI
        player_code = self.ai_client.generate(prompt)

        # Save to file
        script_file = output_dir / "scripts" / "player.gd"
        with open(script_file, "w") as f:
            f.write(player_code)

        return script_file

    def _generate_main_game(self, game_def, story_data, output_dir: Path) -> Path:
        """Generate main game logic script."""

        prompt = f"""Generate a GDScript for the main game manager in Godot 4.3.

Game: {game_def.game_title}
Story: {story_data.story_summary if hasattr(story_data, 'story_summary') else game_def.story_summary}
Duration: {game_def.target_duration}

Requirements:
- Node3D main scene
- Level loading system
- Enemy spawning
- Puzzle management
- UI (health bar, ammo counter)
- Win/lose conditions
- Story progression

Output ONLY the GDScript code, no explanations."""

        # Generate with AI
        main_code = self.ai_client.generate(prompt)

        # Save to file
        script_file = output_dir / "scripts" / "main.gd"
        with open(script_file, "w") as f:
            f.write(main_code)

        return script_file

    def _generate_project_config(self, game_def, output_dir: Path):
        """Generate Godot project.godot configuration file."""

        config = f"""; Engine configuration file.
; It's best edited using the editor UI and not directly,
; but it's formatted for manual editing

config_version=5

[application]

config/name="{game_def.game_title}"
run/main_scene="res://scenes/main.tscn"
config/features=PackedStringArray("4.3", "Forward Plus")
config/icon="res://icon.svg"

[display]

window/size/viewport_width=1920
window/size/viewport_height=1080
window/size/mode=2

[input]

move_forward={{
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":87,"key_label":0,"unicode":119,"location":0,"echo":false,"script":null)]
}}
move_back={{
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":83,"key_label":0,"unicode":115,"location":0,"echo":false,"script":null)]
}}
move_left={{
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":65,"key_label":0,"unicode":97,"location":0,"echo":false,"script":null)]
}}
move_right={{
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":68,"key_label":0,"unicode":100,"location":0,"echo":false,"script":null)]
}}
jump={{
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":32,"key_label":0,"unicode":32,"location":0,"echo":false,"script":null)]
}}
shoot={{
"deadzone": 0.5,
"events": [Object(InputEventMouseButton,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"button_mask":1,"position":Vector2(0, 0),"global_position":Vector2(0, 0),"factor":1.0,"button_index":1,"canceled":false,"pressed":false,"double_click":false,"script":null)]
}}
flashlight={{
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":70,"key_label":0,"unicode":102,"location":0,"echo":false,"script":null)]
}}

[rendering]

renderer/rendering_method="forward_plus"
textures/canvas_textures/default_texture_filter=2
anti_aliasing/quality/msaa_3d=2
"""

        with open(output_dir / "project.godot", "w") as f:
            f.write(config)

    def _generate_readme(self, game_def, output_dir: Path):
        """Generate README with instructions."""

        readme = f"""# {game_def.game_title}

**Generated by AI Game Studio**

## 🎮 How to Play

1. **Open in Godot:**
   - Download Godot 4.3: https://godotengine.org/download
   - Open this project folder in Godot
   - Click "Play" (F5)

2. **Controls:**
   - WASD: Move
   - Mouse: Look around
   - Space: Jump
   - Left Click: Shoot
   - F: Toggle flashlight

3. **Objective:**
   {game_def.story_summary}

## 📊 Game Info

- **Genre:** {game_def.genre}
- **Duration:** {game_def.target_duration}
- **Art Style:** {game_def.art_style}

## 🔧 Technical Info

- **Engine:** Godot 4.3
- **Renderer:** Forward+
- **Resolution:** 1920x1080 (fullscreen)

## 🚀 Export to Executable

1. In Godot, go to: Project → Export
2. Add "Windows Desktop" preset
3. Export as .exe

---

Generated with ❤️ by AI Game Studio
"""

        with open(output_dir / "README.md", "w") as f:
            f.write(readme)


if __name__ == "__main__":
    # Test the 3D code generator
    print("Testing 3D Code Generator Agent...")

    # Mock game definition
    class MockGameDef:
        game_title = "The Lost Temple"
        genre = "3D First-Person Shooter (FPS)"
        story_summary = "You are Dr. Elena Reyes searching for your mentor in an ancient temple."
        gameplay_elements = "WASD movement, shooting, puzzles, exploration"
        target_duration = "60 minutes"
        art_style = "Dark atmospheric 3D"

    # Mock story data
    class MockStory:
        story_summary = "Dr. Elena Reyes searches for her missing mentor..."

    agent = CodeGenerator3DAgent()
    test_dir = Path("test_3d_game")

    print("\n⚠️  Note: This test requires codellama:70b model to be downloaded.")
    print("Skipping actual generation for now...\n")

    # Create structure without AI generation
    agent._create_project_structure(test_dir)
    agent._generate_project_config(MockGameDef(), test_dir)
    agent._generate_readme(MockGameDef(), test_dir)

    print("✅ Test structure created!")
    print(f"Project files in: {test_dir}")
