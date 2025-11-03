"""
Unreal Engine Python Script - Auto Import Assets
Automatically imports assets when they appear in watch directories
Run this from Unreal Engine Python console or as Editor utility
"""

import unreal
import json
import os
from pathlib import Path

# Configuration
WATCH_DIRECTORIES = [
    "Content/ImportedAssets/ComfyUI/Generated/Output",
    "Content/ImportedAssets/ComfyUI",
    "Content/ImportedAssets"
]

IMPORT_FORMATS = {
    "models": [".fbx", ".obj", ".gltf", ".glb", ".usd", ".usda"],
    "textures": [".png", ".jpg", ".jpeg", ".exr", ".hdr", ".tga", ".dds"],
    "animations": [".fbx"]
}


def get_content_directory():
    """Get Unreal Engine Content directory path"""
    return unreal.Paths.project_content_dir()


def categorize_file(file_path):
    """Determine asset category from file extension"""
    ext = Path(file_path).suffix.lower()
    
    if ext in IMPORT_FORMATS["models"]:
        return "Models"
    elif ext in IMPORT_FORMATS["textures"]:
        return "Textures"
    elif ext in IMPORT_FORMATS["animations"]:
        return "Animations"
    return "Misc"


def get_import_options(file_path):
    """Get import options based on file type"""
    ext = Path(file_path).suffix.lower()
    
    if ext in [".fbx", ".obj", ".gltf", ".glb"]:
        # Static mesh import options
        options = unreal.FbxImportUI()
        options.set_editor_property('automated_import_should_detect_type', True)
        options.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)
        options.set_editor_property('import_mesh', True)
        options.set_editor_property('import_materials', True)
        options.set_editor_property('import_textures', True)
        return options
    
    elif ext in [".png", ".jpg", ".jpeg", ".exr", ".hdr", ".tga", ".dds"]:
        # Texture import options
        options = unreal.TextureImportSettings()
        options.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_DEFAULT)
        
        # Auto-detect texture type
        if "normal" in Path(file_path).stem.lower():
            options.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif "roughness" in Path(file_path).stem.lower() or "rough" in Path(file_path).stem.lower():
            options.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
        
        return options
    
    return None


def import_asset(file_path, destination_path=None):
    """
    Import asset into Unreal Engine
    
    Args:
        file_path: Full path to asset file
        destination_path: Destination path in Content Browser (optional)
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        unreal.log_error(f"File not found: {file_path}")
        return None
    
            # Determine category
    category = categorize_file(str(file_path))
    
    # Set default destination
    if not destination_path:
        destination_path = f"/Game/{category}"
    
    try:
        ext = file_path.suffix.lower()
        
        if ext in IMPORT_FORMATS["models"]:
            # Import static mesh
            task = unreal.AssetImportTask()
            task.set_editor_property('filename', str(file_path))
            task.set_editor_property('destination_path', destination_path)
            task.set_editor_property('destination_name', file_path.stem)
            task.set_editor_property('replace_existing', True)
            task.set_editor_property('automated', True)
            task.set_editor_property('save', True)
            
            # Set import options
            import_options = get_import_options(str(file_path))
            if import_options:
                task.set_editor_property('options', import_options)
            
            # Execute import
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            
            if task.imported_object_paths:
                unreal.log(f"Imported: {task.imported_object_paths[0]}")
                return task.imported_object_paths[0]
        
        elif ext in IMPORT_FORMATS["textures"]:
            # Import texture
            task = unreal.AssetImportTask()
            task.set_editor_property('filename', str(file_path))
            task.set_editor_property('destination_path', destination_path)
            task.set_editor_property('destination_name', file_path.stem)
            task.set_editor_property('replace_existing', True)
            task.set_editor_property('automated', True)
            task.set_editor_property('save', True)
            
            # Execute import
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            
            if task.imported_object_paths:
                unreal.log(f"Imported: {task.imported_object_paths[0]}")
                return task.imported_object_paths[0]
        
        unreal.log_warning(f"Unsupported file format: {ext}")
        return None
        
    except Exception as e:
        unreal.log_error(f"Import failed: {str(e)}")
        return None


def scan_and_import_new_assets():
    """Scan watch directories and import new assets"""
    content_dir = Path(get_content_directory())
    imported_count = 0
    
    for watch_dir in WATCH_DIRECTORIES:
        watch_path = content_dir.parent.parent / watch_dir
        
        if not watch_path.exists():
            continue
        
        # Scan for new files
        for file_path in watch_path.rglob("*"):
            if file_path.is_file():
                ext = file_path.suffix.lower()
                all_formats = sum(IMPORT_FORMATS.values(), [])
                
                if ext in all_formats:
                    category = categorize_file(str(file_path))
                    destination = f"/Game/{category}"
                    
                    # Import asset
                    imported_path = import_asset(str(file_path), destination)
                    if imported_path:
                        imported_count += 1
    
    unreal.log(f"Imported {imported_count} new assets")
    return imported_count


# Register function for use in Unreal Editor
if __name__ == "__main__":
    scan_and_import_new_assets()

