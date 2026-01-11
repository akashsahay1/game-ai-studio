#!/usr/bin/env python3
"""Create professional gradient images for feature cards."""

import sys
from pathlib import Path

# Fix Unicode output on Windows
if sys.platform == 'win32' and hasattr(sys.stdout, 'buffer'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from PIL import Image, ImageDraw, ImageFont

# Create assets directory
assets_dir = Path("assets/images")
assets_dir.mkdir(parents=True, exist_ok=True)

print("🎨 Creating professional feature card images...\n")

# Image dimensions
width, height = 800, 300

# Feature cards with gradients
features = [
    {
        "name": "feature_story.jpg",
        "title": "Story Designer",
        "gradient": [(30, 58, 95), (45, 85, 140)],  # Deep blue gradient
        "icon": "📖"
    },
    {
        "name": "feature_3d.jpg",
        "title": "3D Asset Creator",
        "gradient": [(45, 30, 63), (70, 50, 100)],  # Purple gradient
        "icon": "🎨"
    },
    {
        "name": "feature_code.jpg",
        "title": "Code Generator",
        "gradient": [(30, 63, 45), (50, 100, 70)],  # Green gradient
        "icon": "💻"
    },
    {
        "name": "feature_ai.jpg",
        "title": "AI Enhancement",
        "gradient": [(63, 45, 30), (100, 70, 50)],  # Brown/Orange gradient
        "icon": "⚡"
    }
]

for feature in features:
    print(f"🖼️  Creating: {feature['title']}")

    # Create image
    img = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(img)

    # Draw gradient
    color1 = feature["gradient"][0]
    color2 = feature["gradient"][1]

    for y in range(height):
        # Linear interpolation
        ratio = y / height
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)

        draw.rectangle([(0, y), (width, y + 1)], fill=(r, g, b))

    # Add subtle pattern (diagonal lines for texture)
    for i in range(0, width + height, 40):
        draw.line([(i, 0), (i - height, height)], fill=(255, 255, 255, 10), width=1)

    # Try to add text (use default font if custom not available)
    try:
        # Try to use a nice font
        font_large = ImageFont.truetype("arial.ttf", 60)
        font_small = ImageFont.truetype("arial.ttf", 28)
    except:
        # Fallback to default
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Draw icon emoji (centered)
    icon_text = feature["icon"]
    draw.text((width // 2 - 30, height // 2 - 60), icon_text,
              fill=(255, 255, 255, 200), font=font_large)

    # Draw title (centered below icon)
    title_text = feature["title"]
    # Calculate text position for centering
    bbox = draw.textbbox((0, 0), title_text, font=font_small)
    text_width = bbox[2] - bbox[0]
    draw.text((width // 2 - text_width // 2, height // 2 + 20), title_text,
              fill=(255, 255, 255, 230), font=font_small)

    # Save
    output_path = assets_dir / feature["name"]
    img.save(output_path, quality=95)
    print(f"   ✅ Saved: {output_path}\n")

print("=" * 60)
print("✅ All feature images created successfully!")
print(f"📁 Images saved to: {assets_dir.absolute()}")
print("=" * 60)
