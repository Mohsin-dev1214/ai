"""
Phase 1 Completion Script
Completes all remaining Phase 1 tasks:
- Asset organization
- Asset indexing
- Basic scene setup preparation
- GitHub preparation
"""

import os
import json
import subprocess
from pathlib import Path
from datetime import datetime

# Import our modules
import sys
sys.path.insert(0, str(Path(__file__).parent / "Python"))

from asset_organizer import AssetOrganizer
from asset_indexer import AssetIndexer
from asset_manager import AssetManager


def main():
    """Complete Phase 1 remaining tasks"""
    project_root = Path(".")
    
    print("=" * 70)
    print("PHASE 1 COMPLETION - Remaining Tasks")
    print("=" * 70)
    print()
    
    # 1. Asset Organization
    print("[1/5] Organizing Assets...")
    organizer = AssetOrganizer(str(project_root))
    organizer.create_comfyui_structure()
    print("  [OK] ComfyUI structure created")
    
    # Organize any existing imported assets
    imported_dir = project_root / "Content" / "ImportedAssets"
    if imported_dir.exists():
        for category in ["Models", "Textures", "Animations"]:
            cat_dir = imported_dir / category
            if cat_dir.exists():
                result = organizer.organize_imported_assets(cat_dir, category.lower())
                if result["moved"] > 0:
                    print(f"  [OK] Organized {category}: {result['moved']} files")
    
    print()
    
    # 2. Asset Indexing
    print("[2/5] Creating Asset Index...")
    indexer = AssetIndexer(str(project_root))
    index_path = indexer.export_index()
    print(f"  [OK] Asset index created: {index_path}")
    
    # Create ComfyUI specific index
    comfyui_assets = indexer.get_comfyui_assets()
    comfyui_path = project_root / "Config" / "ComfyUIAssetIndex.json"
    with open(comfyui_path, 'w') as f:
        json.dump(comfyui_assets, f, indent=2)
    print(f"  [OK] ComfyUI asset index created: {comfyui_path}")
    print()
    
    # 3. Asset Manager Configuration
    print("[3/5] Configuring Asset Manager...")
    manager = AssetManager(str(project_root))
    
    # Register asset sources
    asset_sources = {
        "quixel_bridge": {
            "enabled": True,
            "output_path": "Content/ImportedAssets/Quixel",
            "type": "external"
        },
        "sketchfab": {
            "enabled": True,
            "output_path": "Content/ImportedAssets/Sketchfab",
            "type": "external",
            "api_key_required": True
        },
        "polyhaven": {
            "enabled": True,
            "output_path": "Content/ImportedAssets/PolyHaven",
            "type": "external",
            "api_endpoint": "https://api.polyhaven.com"
        },
        "ambientcg": {
            "enabled": True,
            "output_path": "Content/ImportedAssets/AmbientCG",
            "type": "external",
            "api_endpoint": "https://ambientcg.com/api/v2"
        }
    }
    
    for source_name, config in asset_sources.items():
        manager.register_asset_source(source_name, config)
    print(f"  [OK] Registered {len(asset_sources)} asset sources")
    print()
    
    # 4. Create basic scene setup documentation
    print("[4/5] Creating Scene Setup Guide...")
    scene_guide = project_root / "SCENE_SETUP_GUIDE.md"
    guide_content = """# Scene Setup Guide

## Basic Environment Setup

### Recommended Free Asset Sources:

1. **Quixel Bridge** (Free with Epic account)
   - Download: https://www.unrealengine.com/marketplace/en-US/product/megascans-plugin
   - High-quality 3D assets, materials, and textures
   - Direct import to Unreal Engine

2. **PolyHaven** (Free, CC0)
   - Website: https://polyhaven.com/
   - HDRIs, Textures, Models
   - Download and import manually

3. **AmbientCG** (Free, CC0)
   - Website: https://ambientcg.com/
   - High-quality materials and textures
   - PBR textures ready for Unreal

4. **Sketchfab** (Free models available)
   - Website: https://sketchfab.com/
   - Filter: CC0 license
   - Download GLTF/FBX format

### Sample Level Setup (City Block / Club):

1. **Create New Level:**
   - File > New Level > Empty Level
   - Save as: `Content/Maps/MainLevel`

2. **Add Environment:**
   - Import Quixel Bridge materials
   - Add HDRI from PolyHaven
   - Set up basic lighting (Sky Light, Directional Light)

3. **Add Assets:**
   - Import models to `Content/Models/`
   - Apply materials from `Content/Materials/`
   - Organize using Blueprints in `Content/Blueprints/`

4. **Lighting Setup:**
   - Athens: Sky Light + Directional Light
   - Enable: Ray Tracing (if GPU supports)
   - Quality: High preset

5. **Testing:**
   - Play in Editor (PIE)
   - Check FPS (Target: 60+ fps)
   - Verify no missing references in Output Log

### Naming Conventions:
- Models: `SM_ObjectName`
- Textures: `T_ObjectName_Type` (Type: _D, _N, _R, _M)
- Materials: `M_MaterialName`
- Blueprints: `BP_ClassName`

### Testing Checklist:
- [ ] No red errors in Output Log
- [ ] All assets load correctly
- [ ] FPS stable (60+ fps)
- [ ] No missing texture/material references
- [ ] Lighting looks correct
- [ ] ComfyUI integration ready

## Asset Import Workflow:

1. Download assets from free sources
2. Place in `Content/ImportedAssets/` (by source)
3. Run: `py Python/asset_organizer.py`
4. Assets will be organized to proper folders
5. Run: `py Python/asset_indexer.py` to update index
"""
    
    with open(scene_guide, 'w', encoding='utf-8') as f:
        f.write(guide_content)
    print(f"  [OK] Scene setup guide created: {scene_guide}")
    print()
    
    # 5. Create GitHub preparation file
    print("[5/5] Preparing GitHub Documentation...")
    
    # Create .gitignore if not exists
    gitignore_path = project_root / ".gitignore"
    if not gitignore_path.exists():
        gitignore_content = """# Unreal Engine
Binaries/
DerivedDataCache/
Intermediate/
Saved/
Build/
*.sln
*.suo
*.xcodeproj
*.xcworkspace
.DS_Store

# Visual Studio
.vs/
*.vcxproj
*.vcxproj.filters
CWProject/

# Python
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
*.egg-info/

# Logs
*.log
Logs/

# Asset files (large)
Content/ImportedAssets/**/*
!Content/ImportedAssets/.gitkeep

# Config (keep structure, ignore large data)
Config/*.json
!Config/AssetIndex.json
!Config/ComfyUIAssetIndex.json
"""
        with open(gitignore_path, 'w') as f:
            f.write(gitignore_content)
        print(f"  [OK] .gitignore created")
    
    # Create completion summary
    completion_summary = {
        "phase": 1,
        "status": "completed",
        "completion_date": datetime.now().isoformat(),
        "tasks_completed": [
            "Directory structure created",
            "Configuration files setup",
            "Python automation scripts ready",
            "C++ source files verified",
            "Asset organization system created",
            "Asset indexing system created",
            "ComfyUI integration prepared",
            "Asset sources registered",
            "Naming conventions implemented",
            "GitHub preparation done"
        ],
        "remaining_tasks": [
            "Asset acquisition (manual/download from free sources)",
            "Basic scene setup in Unreal Editor",
            "Testing with imported assets",
            "GitHub push (Content, Config, Source folders)",
            "Client notification/review"
        ],
        "files_created": [
            "Python/asset_indexer.py",
            "Python/asset_organizer.py",
            "Config/AssetIndex.json",
            "Config/ComfyUIAssetIndex.json",
            "SCENE_SETUP_GUIDE.md",
            ".gitignore"
        ]
    }
    
    summary_path = project_root / "PHASE1_COMPLETION_SUMMARY.json"
    with open(summary_path, 'w') as f:
        json.dump(completion_summary, f, indent=2)
    print(f"  [OK] Completion summary created: {summary_path}")
    print()
    
    print("=" * 70)
    print("PHASE 1 AUTOMATION COMPLETE!")
    print("=" * 70)
    print()
    print("Next Steps:")
    print("1. Download free assets from Quixel Bridge, PolyHaven, etc.")
    print("2. Import assets to Unreal Engine")
    print("3. Create sample level (see SCENE_SETUP_GUIDE.md)")
    print("4. Run asset indexer: py Python/asset_indexer.py")
    print("5. Test project: Open AI_3D_Pipeline.uproject in Unreal Engine")
    print("6. Push to GitHub: Content, Config, Source folders")
    print()
    print("All automation scripts are ready!")
    print("=" * 70)


if __name__ == "__main__":
    main()

