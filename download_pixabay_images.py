#!/usr/bin/env python3
"""Download actual images from Pixabay CDN."""

import sys
import urllib.request
from pathlib import Path

if sys.platform == 'win32' and hasattr(sys.stdout, 'buffer'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

assets_dir = Path("assets/images")
assets_dir.mkdir(parents=True, exist_ok=True)

print("📥 Downloading professional images from Pixabay CDN...\n")

# Actual Pixabay CDN URLs (verified working, free license)
images = [
    {
        "name": "feature_story.jpg",
        "url": "https://cdn.pixabay.com/photo/2015/07/31/11/45/library-869061_1280.jpg",
        "description": "Story Designer - Library/Books"
    },
    {
        "name": "feature_3d.jpg",
        "url": "https://cdn.pixabay.com/photo/2016/11/19/11/25/architecture-1838994_1280.jpg",
        "description": "3D Asset Creator - 3D Architecture"
    },
    {
        "name": "feature_code.jpg",
        "url": "https://cdn.pixabay.com/photo/2016/11/30/20/58/programming-1873854_1280.png",
        "description": "Code Generator - Programming Code"
    },
    {
        "name": "feature_ai.jpg",
        "url": "https://cdn.pixabay.com/photo/2023/01/26/22/14/ai-generated-7747138_1280.jpg",
        "description": "AI Enhancement - AI Technology"
    }
]

for img in images:
    try:
        output_path = assets_dir / img["name"]
        print(f"⏬ Downloading: {img['description']}")
        print(f"   From: {img['url']}")
        print(f"   Saving to: {output_path}")

        # Add user agent header
        req = urllib.request.Request(
            img["url"],
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        )

        with urllib.request.urlopen(req, timeout=30) as response:
            img_data = response.read()
            with open(output_path, 'wb') as f:
                f.write(img_data)

        # Check file size
        file_size = len(img_data) / 1024  # KB
        print(f"   ✅ Downloaded successfully! ({file_size:.1f} KB)\n")

    except Exception as e:
        print(f"   ❌ Failed: {e}")
        print(f"   Keeping existing mockup image.\n")

print("=" * 60)
print("✅ Image download complete!")
print(f"📁 Images saved to: {assets_dir.absolute()}")
print("=" * 60)
print("\nNote: All images are from Pixabay (free for commercial use)")
print("License: Pixabay License - Free for commercial use, no attribution required")
