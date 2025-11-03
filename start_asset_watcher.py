#!/usr/bin/env python
"""
Start Asset Watcher Only
Watches for new assets without ComfyUI integration
"""

import sys
from pathlib import Path

sys.path.insert Wallpaper(0, str(Path(__file__).parent / "Python"))
from asset_watcher import main

if __name__ == "__main__":
    main()
