#!/usr/bin/env python3
"""Download feature card images from Unsplash."""

import sys
import urllib.request
from pathlib import Path

# Fix Unicode output on Windows
if sys.platform == 'win32' and hasattr(sys.stdout, 'buffer'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Create assets directory
assets_dir = Path("assets/images")
assets_dir.mkdir(parents=True, exist_ok=True)

print("📥 Downloading feature card images from Unsplash...\n")

# Feature card images (800x300 for better aspect ratio)
images = [
    {
        "name": "feature_story.jpg",
        "url": "https://source.unsplash.com/800x300/?writing,book,story,typewriter",
        "description": "Story Designer"
    },
    {
        "name": "feature_3d.jpg",
        "url": "https://source.unsplash.com/800x300/?3d,modeling,render,digital",
        "description": "3D Asset Creator"
    },
    {
        "name": "feature_code.jpg",
        "url": "https://source.unsplash.com/800x300/?programming,code,developer,computer",
        "description": "Code Generator"
    },
    {
        "name": "feature_ai.jpg",
        "url": "https://source.unsplash.com/800x300/?ai,technology,neural,brain",
        "description": "AI Enhancement"
    }
]

for img in images:
    try:
        output_path = assets_dir / img["name"]
        print(f"⏬ Downloading: {img['description']}")
        print(f"   URL: {img['url']}")
        print(f"   Saving to: {output_path}")

        # Download image
        urllib.request.urlretrieve(img["url"], output_path)

        print(f"   ✅ Downloaded successfully!\n")

    except Exception as e:
        print(f"   ❌ Failed: {e}\n")

print("=" * 60)
print("✅ Image download complete!")
print(f"📁 Images saved to: {assets_dir.absolute()}")
print("=" * 60)
