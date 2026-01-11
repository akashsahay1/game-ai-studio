#!/usr/bin/env python3
"""Create better feature card images with visual elements."""

import sys
from pathlib import Path

# Fix Unicode output on Windows
if sys.platform == 'win32' and hasattr(sys.stdout, 'buffer'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from PIL import Image, ImageDraw, ImageFont

assets_dir = Path("assets/images")
assets_dir.mkdir(parents=True, exist_ok=True)

print("🎨 Creating enhanced feature card images...\n")

width, height = 800, 300

features = [
    {
        "name": "feature_story.jpg",
        "title": "Story Designer",
        "subtitle": "AI-Powered Narratives",
        "gradient": [(20, 40, 80), (40, 70, 120)],
        "icon": "📖",
        "elements": [
            "• Character Development",
            "• Plot Twists",
            "• Dialogue Generation"
        ]
    },
    {
        "name": "feature_3d.jpg",
        "title": "3D Asset Creator",
        "subtitle": "Procedural 3D Models",
        "gradient": [(50, 30, 70), (80, 50, 110)],
        "icon": "🎨",
        "elements": [
            "• Characters & Props",
            "• Environments",
            "• Godot Optimized"
        ]
    },
    {
        "name": "feature_code.jpg",
        "title": "Code Generator",
        "subtitle": "Complete Game Logic",
        "gradient": [(20, 60, 40), (40, 90, 65)],
        "icon": "💻",
        "elements": [
            "• Physics & AI",
            "• Player Controllers",
            "• Game Mechanics"
        ]
    },
    {
        "name": "feature_ai.jpg",
        "title": "AI Enhancement",
        "subtitle": "Story Expansion",
        "gradient": [(70, 50, 30), (110, 80, 50)],
        "icon": "⚡",
        "elements": [
            "• 2-3 Lines → Full Story",
            "• Character Depth",
            "• Professional Polish"
        ]
    }
]

for feature in features:
    print(f"🖼️  Creating: {feature['title']}")

    img = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(img)

    # Draw gradient background
    color1 = feature["gradient"][0]
    color2 = feature["gradient"][1]

    for y in range(height):
        ratio = y / height
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        draw.rectangle([(0, y), (width, y + 1)], fill=(r, g, b))

    # Add grid pattern for tech feel
    for i in range(0, width, 50):
        draw.line([(i, 0), (i, height)], fill=(255, 255, 255, 15), width=1)
    for i in range(0, height, 50):
        draw.line([(0, i), (width, i)], fill=(255, 255, 255, 15), width=1)

    # Try to load fonts
    try:
        font_icon = ImageFont.truetype("arial.ttf", 80)
        font_title = ImageFont.truetype("arialbd.ttf", 40)
        font_subtitle = ImageFont.truetype("arial.ttf", 24)
        font_elements = ImageFont.truetype("arial.ttf", 18)
    except:
        font_icon = ImageFont.load_default()
        font_title = ImageFont.load_default()
        font_subtitle = ImageFont.load_default()
        font_elements = ImageFont.load_default()

    # Layout: Icon on left, text on right
    icon_x = 60
    icon_y = height // 2 - 40

    # Draw icon
    draw.text((icon_x, icon_y), feature["icon"], fill=(255, 255, 255, 240), font=font_icon)

    # Draw title (right side)
    title_x = 200
    title_y = 50
    draw.text((title_x, title_y), feature["title"], fill=(255, 255, 255, 255), font=font_title)

    # Draw subtitle
    subtitle_y = 100
    draw.text((title_x, subtitle_y), feature["subtitle"], fill=(200, 200, 200, 220), font=font_subtitle)

    # Draw feature elements
    elements_y = 150
    for i, element in enumerate(feature["elements"]):
        draw.text((title_x, elements_y + i * 30), element,
                 fill=(180, 180, 180, 200), font=font_elements)

    # Add decorative corner elements
    # Top-left corner accent
    draw.rectangle([(0, 0), (5, 80)], fill=(255, 255, 255, 80))
    draw.rectangle([(0, 0), (80, 5)], fill=(255, 255, 255, 80))

    # Bottom-right corner accent
    draw.rectangle([(width-5, height-80), (width, height)], fill=(255, 255, 255, 80))
    draw.rectangle([(width-80, height-5), (width, height)], fill=(255, 255, 255, 80))

    # Save
    output_path = assets_dir / feature["name"]
    img.save(output_path, quality=95)
    print(f"   ✅ Saved: {output_path}\n")

print("=" * 60)
print("✅ Enhanced feature images created!")
print(f"📁 Images saved to: {assets_dir.absolute()}")
print("=" * 60)
