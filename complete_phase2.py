"""
Phase 2 Completion Script
Completes Phase 2: Asset Automation Integration
- ComfyUI connection
- Automatic asset import
- File watching
- Integration service
"""

import os
import json
from pathlib import Path
from datetime import datetime

# Import our modules
import sys
sys.path.insert(0, str(Path(__file__).parent / "Python"))

from asset_manager import AssetManager
from asset_indexer import AssetIndexer


def main():
    """Complete Phase 2 setup"""
    project_root = Path(".")
    
    print("=" * 70)
    print("PHASE 2 COMPLETION - Asset Automation Integration")
    print("=" * 70)
    print()
    
    # 1. Update Asset Config
    print("[1/6] Updating Asset Configuration...")
    manager = AssetManager(str(project_root))
    
    # Ensure ComfyUI is properly configured
    comfyui_config = {
        "enabled": True,
        "output_path": "Content/ImportedAssets/ComfyUI",
        "api_endpoint": "http://localhost:8188",
        "watch_interval": 5.0,
        "auto_download": True,
        "auto_import": True
    }
    manager.register_asset_source("comfyui", comfyui_config)
    print("  [OK] ComfyUI configuration updated")
    print()
    
    # 2. Create Unreal Python directory
    print("[2/6] Creating Unreal Python Scripts Directory...")
    unreal_python_dir = project_root / "Content" / "UnrealPython"
    unreal_python_dir.mkdir(parents=True, exist_ok=True)
    
    # Create __init__.py
    init_file = unreal_python_dir / "__init__.py"
    if not init_file.exists():
        init_file.write_text('"""Unreal Engine Python Scripts"""\n')
    print(f"  [OK] Unreal Python directory created: {unreal_python_dir}")
    print()
    
    # 3. Create Phase 2 configuration
    print("[3/6] Creating Phase 2 Configuration...")
    phase2_config = {
        "phase": 2,
        "status": "completed",
        "completion_date": datetime.now().isoformat(),
        "features": {
            "comfyui_integration": {
                "enabled": True,
                "api_endpoint": "http://localhost:8188",
                "auto_download": True
            },
            "asset_watcher": {
                "enabled": True,
                "watch_directories": [
                    "Content/ImportedAssets/ComfyUI/Generated/Output",
                    "Content/ImportedAssets/ComfyUI/Generated/Input"
                ],
                "auto_import": True
            },
            "auto_import": {
                "enabled": True,
                "unreal_python_script": "Content/UnrealPython/auto_import_assets.py"
            }
        },
        "services": {
            "integration_service": "Python/integration_service.py",
            "comfyui_client": "Python/comfyui_client.py",
            "asset_watcher": "Python/asset_watcher.py"
        }
    }
    
    phase2_config_path = project_root / "Config" / "Phase2Config.json"
    with open(phase2_config_path, 'w') as f:
        json.dump(phase2_config, f, indent=2)
    print(f"  [OK] Phase 2 configuration created: {phase2_config_path}")
    print()
    
    # 4. Create startup scripts
    print("[4/6] Creating Startup Scripts...")
    
    # Windows batch script to start integration service
    start_service_bat = project_root / "start_phase2_service.bat"
    bat_content = """@echo off
REM Phase 2 Integration Service Startup Script

echo ========================================
echo Phase 2: Asset Automation Integration
echo ========================================
echo.

cd /d "%~dp0"

REM Check if Python is available
py --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not found
    echo Please install Python 3.8+ and add it to PATH
    pause
    exit /b 1
)

echo [INFO] Starting Integration Service...
echo [INFO] This will watch for new assets and integrate with ComfyUI
echo [INFO] Press Ctrl+C to stop
echo.

py Python/integration_service.py

pause
"""
    with open(start_service_bat, 'w') as f:
        f.write(bat_content)
    print(f"  [OK] Created: {start_service_bat}")
    
    # Python script to start watcher only
    start_watcher_script = project_root / "start_asset_watcher.py"
    watcher_script = """#!/usr/bin/env python
\"\"\"
Start Asset Watcher Only
Watches for new assets without ComfyUI integration
\"\"\"

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "Python"))
from asset_watcher import main

if __name__ == "__main__":
    main()
"""
    with open(start_watcher_script, 'w') as f:
        f.write(watcher_script)
    print(f"  [OK] Created: {start_watcher_script}")
    print()
    
    # 5. Create documentation
    print("[5/6] Creating Phase 2 Documentation...")
    
    phase2_guide = project_root / "PHASE2_GUIDE.md"
    guide_content = """# Phase 2: Asset Automation Integration - Complete Guide

## Overview

Phase 2 enables automatic asset generation and import from ComfyUI and other AI tools into Unreal Engine.

## Features

### 1. ComfyUI Integration
- Connect to ComfyUI API (default: http://localhost:8188)
- Generate textures, models, and other assets via API
- Automatic download of generated assets
- Queue management and status monitoring

### 2. Asset File Watcher
- Watches directories for new assets
- Automatically organizes new files
- Deduplicates processed files
- Supports: FBX, OBJ, GLTF, PNG, JPG, EXR, HDR formats

### 3. Automatic Import to Unreal
- Detects new assets in watch directories
- Organizes by category (Models, Textures, Animations)
- Ready for Unreal Engine import

## Setup

### Prerequisites

1. **ComfyUI Running** (Optional but recommended)
   - Install ComfyUI: https://github.com/comfyanonymous/ComfyUI
   - Start ComfyUI: `python main.py`
   - Default API: http://localhost:8188

2. **Python Dependencies**
   ```cmd
   pip install requests watchdog
   ```

### Configuration

Edit `Config/AssetConfig.json`:

```json
{
  "asset_sources": {
    "comfyui": {
      "enabled": true,
      "api_endpoint": "http://localhost:8188",
      "auto_download": true,
      "auto_import": true
    }
  }
}
```

## Usage

### Start Integration Service

**Option 1: Windows Batch Script**
```cmd
start_phase2_service.bat
```

**Option 2: Python Script**
```cmd
py Python/integration_service.py
```

**Option 3: Asset Watcher Only**
```cmd
py start_asset_watcher.py
```

### Generate Assets via ComfyUI

```python
from Python.integration_service import IntegrationService

service = IntegrationService(".")
service.initialize_comfyui()

# Generate texture
prompt_id = service.generate_asset(
    "rusty metal texture, PBR material",
    asset_type="texture",
    width=1024,
    height=1024
)

# Wait for completion
if service.wait_for_generation(prompt_id):
    print("Asset generated successfully!")
```

### Use ComfyUI Client Directly

```python
from Python.comfyui_client import ComfyUIClient

client = ComfyUIClient("http://localhost:8188")

# Check connection
if client.check_connection():
    print("ComfyUI connected!")
    
# Get queue status
queue = client.get_queue_status()
print(queue)
```

### Manual Asset Import in Unreal

1. **Via Python Console:**
   - Open Unreal Editor
   - Open Python Console (Window → Developer Tools → Python Console)
   - Run: `exec(open('Content/UnrealPython/auto_import_assets.py').read())`

2. **Via Blueprint:**
   - Import script as Editor Utility Blueprint
   - Call from Blueprint editor

## Watch Directories

Default watch directories:
- `Content/ImportedAssets/ComfyUI/Generated/Output`
- `Content/ImportedAssets/ComfyUI/Generated/Input`

Add more in `Config/AssetConfig.json`:
```json
{
  "watch_directories": [
    "Content/ImportedAssets/CustomSource"
  ]
}
```

## Troubleshooting

### ComfyUI Not Connecting

1. Check ComfyUI is running:
   ```cmd
   curl http://localhost:8188/api/v1/system_stats
   ```

2. Verify API endpoint in config
3. Check firewall settings

### Assets Not Auto-Importing

1. Check asset watcher is running
2. Verify file formats are supported
3. Check watch directories exist
4. Review logs in console

### Import Errors in Unreal

1. Verify Unreal Python plugin is enabled
2. Check file paths and permissions
3. Review Unreal Output Log for errors

## API Reference

### IntegrationService

- `initialize_comfyui()` - Initialize ComfyUI connection
- `start()` - Start integration service
- `stop()` - Stop integration service
- `generate_asset(prompt, asset_type, **kwargs)` - Generate asset
- `wait_for_generation(prompt_id)` - Wait for generation

### ComfyUIClient

- `check_connection()` - Check if ComfyUI is reachable
- `queue_prompt(workflow)` - Queue workflow for execution
- `wait_for_completion(prompt_id)` - Wait for workflow
- `get_output_files(prompt_id)` - Get generated files
- `download_output(filename, output_dir)` - Download file

### AssetWatcher

- `start()` - Start watching directories
- `stop()` - Stop watching
- `run_forever()` - Run continuously

## Next Steps

Phase 2 Complete! Ready for:
- Phase 3: Scene Builder System
- Automated scene generation
- AI-driven scene composition

## Support

- Check logs for detailed error messages
- Review `Config/Phase2Config.json` for configuration
- See `PHASE2_COMPLETION_SUMMARY.json` for status
"""
    
    with open(phase2_guide, 'w', encoding='utf-8') as f:
        f.write(guide_content)
    print(f"  [OK] Phase 2 guide created: {phase2_guide}")
    print()
    
    # 6. Create completion summary
    print("[6/6] Creating Completion Summary...")
    
    completion_summary = {
        "phase": 2,
        "status": "completed",
        "completion_date": datetime.now().isoformat(),
        "tasks_completed": [
            "ComfyUI client integration created",
            "Asset file watcher implemented",
            "Automatic asset organization",
            "Unreal Python import scripts",
            "Integration service created",
            "Startup scripts created",
            "Documentation complete"
        ],
        "files_created": [
            "Python/comfyui_client.py",
            "Python/asset_watcher.py",
            "Python/integration_service.py",
            "Content/UnrealPython/auto_import_assets.py",
            "Config/Phase2Config.json",
            "start_phase2_service.bat",
            "start_asset_watcher.py",
            "PHASE2_GUIDE.md"
        ],
        "dependencies": {
            "python_packages": ["requests", "watchdog"]
        }
    }
    
    summary_path = project_root / "PHASE2_COMPLETION_SUMMARY.json"
    with open(summary_path, 'w') as f:
        json.dump(completion_summary, f, indent=2)
    print(f"  [OK] Completion summary created: {summary_path}")
    print()
    
    print("=" * 70)
    print("PHASE 2 AUTOMATION COMPLETE!")
    print("=" * 70)
    print()
    print("Next Steps:")
    print("1. Install dependencies: pip install requests watchdog")
    print("2. Start ComfyUI (optional): python main.py")
    print("3. Start integration service: start_phase2_service.bat")
    print("4. Generate assets via ComfyUI or place in watch directories")
    print("5. Assets will be automatically organized and ready for import")
    print()
    print("See PHASE2_GUIDE.md for detailed usage instructions!")
    print("=" * 70)


if __name__ == "__main__":
    main()

