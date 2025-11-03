"""
Asset Organizer - Phase 1 Completion
Organizes assets with proper naming conventions and ComfyUI readiness
"""

import os
import re
import shutil
import logging
from pathlib import Path
from typing import Dict, List, Tuple

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AssetOrganizer:
    """Organizes assets with proper naming conventions"""
    
    def __init__(self, project_root: str):
        """
        Initialize Asset Organizer
        
        Args:
            project_root: Path to Unreal Engine project root
        """
        self.project_root = Path(project_root)
        self.content_dir = self.project_root / "Content"
        
        # Naming conventions
        self.naming_rules = {
            "models": {
                "prefix": "SM_",  # Static Mesh prefix
                "pattern": r"^SM_[A-Z][a-zA-Z0-9_]+$",
                "description": "Static Mesh: SM_ObjectName"
            },
            "textures": {
                "prefix": "T_",
                "suffixes": {
                    "diffuse": "_D",
                    "normal": "_N",
                    "roughness": "_R",
                    "metallic": "_M",
                    "ao": "_AO",
                    "emissive": "_E"
                },
                "pattern": r"^T_[A-Z][a-zA-Z0-9_]+(_[DNRAOME])?$",
                "description": "Texture: T_ObjectName_Type"
            },
            "materials": {
                "prefix": "M_",
                "pattern": r"^M_[A-Z][a-zA-Z0-9_]+$",
                "description": "Material: M_MaterialName"
            },
            "blueprints": {
                "prefix": "BP_",
                "pattern": r"^BP_[A-Z][a-zA-Z0-9_]+$",
                "description": "Blueprint: BP_ClassName"
            }
        }
        
        # ComfyUI naming standards
        self.comfyui_naming = {
            "models": "ComfyUI_Model_",
            "textures": "ComfyUI_Texture_",
            "hdri": "ComfyUI_HDRI_"
        }
    
    def sanitize_name(self, name: str, category: str = "generic") -> str:
        """
        Sanitize asset name according to Unreal Engine conventions
        
        Args:
            name: Original name
            category: Asset category
            
        Returns:
            Sanitized name
        """
        # Remove special characters except underscore and hyphen
        name = re.sub(r'[^a-zA-Z0-9_-]', '_', name)
        
        # Remove multiple underscores
        name = re.sub(r'_+', '_', name)
        
        # Remove leading/trailing underscores
        name = name.strip('_')
        
        # Capitalize first letter
        if name:
            name = name[0].upper() + name[1:] if len(name) > 1 else name.upper()
        
        # Apply category-specific prefix if rules exist
        if category in self.naming_rules:
            prefix = self.naming_rules[category]["prefix"]
            if not name.startswith(prefix):
                name = prefix + name
        
        return name
    
    def organize_imported_assets(self, source_dir: Path, category: str) -> Dict:
        """
        Organize imported assets into proper structure
        
        Args:
            source_dir: Source directory with assets
            category: Asset category (models, textures, etc.)
            
        Returns:
            Organization report
        """
        if not source_dir.exists():
            logger.warning(f"Source directory not found: {source_dir}")
            return {"moved": 0, "errors": []}
        
        target_dir = self.content_dir / category
        target_dir.mkdir(parents=True, exist_ok=True)
        
        moved = 0
        errors = []
        
        for file_path in source_dir.rglob("*"):
            if file_path.is_file():
                try:
                    # Sanitize name
                    sanitized_name = self.sanitize_name(file_path.stem, category)
                    new_name = sanitized_name + file_path.suffix
                    
                    # Create target path
                    target_path = target_dir / new_name
                    
                    # Handle duplicates
                    counter = 1
                    while target_path.exists():
                        new_name = f"{sanitized_name}_{counter}{file_path.suffix}"
                        target_path = target_dir / new_name
                        counter += 1
                    
                    # Move file
                    shutil.move(str(file_path), str(target_path))
                    logger.info(f"Moved: {file_path.name} -> {target_path.name}")
                    moved += 1
                    
                except Exception as e:
                    error_msg = f"Error organizing {file_path}: {e}"
                    logger.error(error_msg)
                    errors.append(error_msg)
        
        return {"moved": moved, "errors": errors}
    
    def create_comfyui_structure(self):
        """Create ComfyUI-compatible asset structure"""
        comfyui_base = self.content_dir / "ImportedAssets" / "ComfyUI"
        
        comfyui_structure = {
            "Models": ["3D_Models", "GLTF", "OBJ"],
            "Textures": ["Diffuse", "Normal", "Roughness", "Metallic", "AO", "Emissive"],
            "HDRI": ["Environments"],
            "Generated": ["Output", "Input"]
        }
        
        for category, subdirs in comfyui_structure.items():
            category_dir = comfyui_base / category
            category_dir.mkdir(parents=True, exist_ok=True)
            
            for subdir in subdirs:
                (category_dir / subdir).mkdir(exist_ok=True)
                logger.info(f"Created ComfyUI directory: {category_dir / subdir}")
    
    def apply_naming_conventions(self, directory: Path, category: str) -> Dict:
        """
        Apply naming conventions to existing assets
        
        Args:
            directory: Directory to process
            category: Asset category
            
        Returns:
            Renaming report
        """
        if not directory.exists():
            return {"renamed": 0, "errors": []}
        
        renamed = 0
        errors = []
        
        for file_path in directory.rglob("*"):
            if file_path.is_file() and not file_path.name.startswith('.'):
                try:
                    sanitized_name = self.sanitize_name(file_path.stem, category)
                    new_name = sanitized_name + file_path.suffix
                    
                    if new_name != file_path.name:
                        new_path = file_path.parent / new_name
                        
                        # Handle duplicates
                        counter = 1
                        while new_path.exists() and new_path != file_path:
                            new_name = f"{sanitized_name}_{counter}{file_path.suffix}"
                            new_path = file_path.parent / new_name
                            counter += 1
                        
                        file_path.rename(new_path)
                        logger.info(f"Renamed: {file_path.name} -> {new_name}")
                        renamed += 1
                        
                except Exception as e:
                    error_msg = f"Error renaming {file_path}: {e}"
                    logger.error(error_msg)
                    errors.append(error_msg)
        
        return {"renamed": renamed, "errors": errors}


def main():
    """Example usage"""
    organizer = AssetOrganizer(".")
    
    # Create ComfyUI structure
    organizer.create_comfyui_structure()
    print("ComfyUI asset structure created")
    
    # Organize imported assets
    imported_dir = Path(".") / "Content" / "ImportedAssets"
    if imported_dir.exists():
        for category in ["Models", "Textures", "Animations"]:
            category_dir = imported_dir / category
            if category_dir.exists():
                result = organizer.organize_imported_assets(
                    category_dir,
                    category.lower()
                )
                print(f"Organized {category}: {result['moved']} files moved")


if __name__ == "__main__":
    main()

