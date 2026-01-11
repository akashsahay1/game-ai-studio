#!/usr/bin/env python3
"""Create realistic feature images showing actual content."""

import sys
from pathlib import Path

if sys.platform == 'win32' and hasattr(sys.stdout, 'buffer'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from PIL import Image, ImageDraw, ImageFont

assets_dir = Path("assets/images")
assets_dir.mkdir(parents=True, exist_ok=True)

print("🎨 Creating realistic feature images...\n")

width, height = 800, 300

# Load fonts
try:
    font_mono = ImageFont.truetype("consola.ttf", 16)
    font_title = ImageFont.truetype("arialbd.ttf", 20)
    font_text = ImageFont.truetype("arial.ttf", 14)
except:
    font_mono = ImageFont.load_default()
    font_title = ImageFont.load_default()
    font_text = ImageFont.load_default()

# 1. Story Designer - Show story text
print("📖 Creating Story Designer image...")
img = Image.new('RGB', (width, height), (25, 25, 30))
draw = ImageDraw.Draw(img)

# Dark editor background
draw.rectangle([(20, 20), (width-20, height-20)], fill=(30, 35, 45))

# Title bar
draw.rectangle([(20, 20), (width-20, 50)], fill=(45, 50, 65))
draw.text((30, 25), "Story Designer - The Lost Temple", fill=(200, 200, 200), font=font_title)

# Story content
story_lines = [
    "Dr. Elena Reyes ventures deep into the uncharted jungles",
    "of Central America, searching for her missing mentor,",
    "Professor Marcus Webb. Armed only with a weathered pistol",
    "and flickering flashlight, she discovers an ancient temple",
    "that predates known civilization.",
    "",
    "As Elena navigates the temple's 11 interconnected chambers,",
    "each more treacherous than the last, she uncovers fragments",
    "of Webb's journal entries that hint at a discovery too",
    "dangerous to reveal..."
]

y = 65
for line in story_lines:
    draw.text((35, y), line, fill=(180, 190, 200), font=font_text)
    y += 20

img.save(assets_dir / "feature_story.jpg", quality=95)
print("   ✅ Saved feature_story.jpg\n")

# 2. 3D Asset Creator - Show 3D models
print("🎨 Creating 3D Asset Creator image...")
img = Image.new('RGB', (width, height), (20, 20, 25))
draw = ImageDraw.Draw(img)

# Dark 3D viewport
draw.rectangle([(20, 20), (width-20, height-20)], fill=(35, 35, 40))

# Title
draw.rectangle([(20, 20), (width-20, 50)], fill=(50, 45, 60))
draw.text((30, 25), "3D Asset Creator - Temple Models", fill=(200, 200, 200), font=font_title)

# Draw simple wireframe cubes to represent 3D models
def draw_wireframe_cube(draw, x, y, size, color):
    # Front face
    draw.line([(x, y), (x+size, y)], fill=color, width=2)
    draw.line([(x+size, y), (x+size, y+size)], fill=color, width=2)
    draw.line([(x+size, y+size), (x, y+size)], fill=color, width=2)
    draw.line([(x, y+size), (x, y)], fill=color, width=2)

    # Back face (offset)
    offset = size // 3
    draw.line([(x+offset, y-offset), (x+size+offset, y-offset)], fill=color, width=2)
    draw.line([(x+size+offset, y-offset), (x+size+offset, y+size-offset)], fill=color, width=2)
    draw.line([(x+size+offset, y+size-offset), (x+offset, y+size-offset)], fill=color, width=2)
    draw.line([(x+offset, y+size-offset), (x+offset, y-offset)], fill=color, width=2)

    # Connecting lines
    draw.line([(x, y), (x+offset, y-offset)], fill=color, width=2)
    draw.line([(x+size, y), (x+size+offset, y-offset)], fill=color, width=2)
    draw.line([(x+size, y+size), (x+size+offset, y+size-offset)], fill=color, width=2)
    draw.line([(x, y+size), (x+offset, y+size-offset)], fill=color, width=2)

# Draw multiple wireframe models
draw_wireframe_cube(draw, 100, 100, 80, (100, 150, 200))
draw_wireframe_cube(draw, 250, 120, 60, (150, 100, 200))
draw_wireframe_cube(draw, 400, 90, 100, (100, 200, 150))
draw_wireframe_cube(draw, 580, 110, 70, (200, 150, 100))

# Labels
draw.text((100, 200), "Player", fill=(100, 150, 200), font=font_text)
draw.text((250, 200), "Enemy", fill=(150, 100, 200), font=font_text)
draw.text((400, 210), "Temple Wall", fill=(100, 200, 150), font=font_text)
draw.text((580, 200), "Pillar", fill=(200, 150, 100), font=font_text)

img.save(assets_dir / "feature_3d.jpg", quality=95)
print("   ✅ Saved feature_3d.jpg\n")

# 3. Code Generator - Show code
print("💻 Creating Code Generator image...")
img = Image.new('RGB', (width, height), (25, 27, 30))
draw = ImageDraw.Draw(img)

# Code editor background
draw.rectangle([(20, 20), (width-20, height-20)], fill=(30, 32, 36))

# Title bar
draw.rectangle([(20, 20), (width-20, 50)], fill=(40, 44, 52))
draw.text((30, 25), "player.gd - Godot Script", fill=(200, 200, 200), font=font_title)

# Code lines with syntax coloring
code_lines = [
    ("extends CharacterBody3D", (200, 150, 100)),
    ("", (150, 150, 150)),
    ("var speed = 5.0", (150, 200, 150)),
    ("var jump_velocity = 4.5", (150, 200, 150)),
    ("var health = 100", (150, 200, 150)),
    ("", (150, 150, 150)),
    ("func _physics_process(delta):", (200, 100, 150)),
    ("    var input_dir = Input.get_vector(", (180, 180, 180)),
    ('        "move_left", "move_right",', (200, 180, 120)),
    ('        "move_forward", "move_back"', (200, 180, 120)),
]

y = 60
line_num = 1
for line, color in code_lines:
    if line:
        # Line number
        draw.text((30, y), str(line_num), fill=(80, 80, 100), font=font_mono)
        # Code
        draw.text((60, y), line, fill=color, font=font_mono)
        line_num += 1
    y += 22

img.save(assets_dir / "feature_code.jpg", quality=95)
print("   ✅ Saved feature_code.jpg\n")

# 4. AI Enhancement - Show before/after
print("⚡ Creating AI Enhancement image...")
img = Image.new('RGB', (width, height), (25, 25, 30))
draw = ImageDraw.Draw(img)

# Split view background
draw.rectangle([(20, 20), (width-20, height-20)], fill=(35, 35, 40))

# Title
draw.rectangle([(20, 20), (width-20, 50)], fill=(60, 50, 45))
draw.text((30, 25), "AI Story Enhancement", fill=(200, 200, 200), font=font_title)

# Before section
draw.rectangle([(30, 60), (width//2 - 10, height-30)], fill=(45, 40, 40))
draw.text((40, 70), "Before (2 lines):", fill=(200, 150, 100), font=font_title)
before_text = [
    "A scientist searches for",
    "her mentor in a temple.",
]
y = 100
for line in before_text:
    draw.text((40, y), line, fill=(170, 170, 170), font=font_text)
    y += 20

# Arrow
draw.text((width//2 - 15, height//2 - 10), "→", fill=(100, 200, 150), font=ImageFont.truetype("arial.ttf", 40) if True else font_title)

# After section
draw.rectangle([(width//2 + 10, 60), (width-30, height-30)], fill=(40, 45, 40))
draw.text((width//2 + 20, 70), "After (expanded):", fill=(100, 200, 150), font=font_title)
after_text = [
    "Dr. Elena Reyes, a brilliant",
    "archaeologist, ventures into",
    "an ancient jungle temple",
    "searching for her missing",
    "mentor, Professor Webb.",
    "Armed with only a pistol",
    "and flashlight, she uncovers",
    "dark secrets...",
]
y = 100
for line in after_text:
    draw.text((width//2 + 20, y), line, fill=(180, 190, 180), font=font_text)
    y += 20

img.save(assets_dir / "feature_ai.jpg", quality=95)
print("   ✅ Saved feature_ai.jpg\n")

print("=" * 60)
print("✅ Realistic feature images created!")
print("📁 Images saved to: " + str(assets_dir.absolute()))
print("=" * 60)
