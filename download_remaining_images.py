#!/usr/bin/env python3
"""Download remaining images."""

import sys
import urllib.request
from pathlib import Path

if sys.platform == 'win32' and hasattr(sys.stdout, 'buffer'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

assets_dir = Path("assets/images")

print("📥 Downloading remaining 2 images...\n")

images = [
    {
        "name": "feature_3d.jpg",
        "url": "https://cdn.pixabay.com/photo/2017/08/10/08/47/laptop-2620118_1280.jpg",
        "description": "3D/Digital Art Workspace"
    },
    {
        "name": "feature_ai.jpg",
        "url": "https://cdn.pixabay.com/photo/2018/05/08/08/44/artificial-intelligence-3382507_1280.jpg",
        "description": "AI Technology Brain"
    }
]

for img in images:
    try:
        output_path = assets_dir / img["name"]
        print(f"⏬ Downloading: {img['description']}")
        print(f"   From: {img['url']}")

        req = urllib.request.Request(
            img["url"],
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        )

        with urllib.request.urlopen(req, timeout=30) as response:
            img_data = response.read()
            with open(output_path, 'wb') as f:
                f.write(img_data)

        file_size = len(img_data) / 1024
        print(f"   ✅ Downloaded! ({file_size:.1f} KB)\n")

    except Exception as e:
        print(f"   ❌ Failed: {e}\n")

print("✅ Done!")
