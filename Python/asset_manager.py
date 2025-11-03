"""
Asset Manager - Phase 1 Base Setup
Handles asset automation and integration workflows
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AssetManager:
    """Manages asset automation and integration with external sources"""
    
    def __init__(self, project_root: str):
        """
        Initialize Asset Manager
        
        Args:
            project_root: Path to Unreal Engine project root
        """
        self.project_root = Path(project_root)
        self.content_dir = self.project_root / "Content"
        self.assets_dir = self.content_dir / "ImportedAssets"
        self.config_file = self.project_root / "Config" / "AssetConfig.json"
        
        # Create directories if they don't exist
        self.assets_dir.mkdir(parents=True, exist_ok=True)
        
        # Load or create config
        self.config = self._load_config()
        
    def _load_config(self) -> Dict:
        """Load asset configuration from JSON file"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            default_config = {
                "asset_sources": {
                    "comfyui": {
                        "enabled": True,
                        "output_path": "Content/ImportedAssets/ComfyUI",
                        "api_endpoint": "http://localhost:8188"
                    }
                },
                "auto_import": True,
                "import_formats": [".fbx", ".obj", ".gltf", ".usd", ".usda"],
                "texture_formats": [".png", ".jpg", ".exr", ".hdr"],
                "watch_directories": []
            }
            self._save_config(default_config)
            return default_config
    
    def _save_config(self, config: Dict):
        """Save asset configuration to JSON file"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=4)
    
    def get_content_path(self) -> str:
        """Get the Content directory path for Unreal imports"""
        return str(self.content_dir.absolute())
    
    def get_asset_path(self, category: str) -> str:
        """
        Get path for specific asset category
        
        Args:
            category: Asset category (e.g., "Models", "Textures", "Animations")
        
        Returns:
            Path string for the category
        """
        category_path = self.assets_dir / category
        category_path.mkdir(parents=True, exist_ok=True)
        return str(category_path)
    
    def register_asset_source(self, source_name: str, config: Dict):
        """
        Register a new asset source (e.g., ComfyUI, Stable Diffusion)
        
        Args:
            source_name: Name of the asset source
            config: Configuration dictionary for the source
        """
        if "asset_sources" not in self.config:
            self.config["asset_sources"] = {}
        
        self.config["asset_sources"][source_name] = config
        self._save_config(self.config)
        logger.info(f"Registered asset source: {source_name}")
    
    def get_project_info(self) -> Dict:
        """Get project information for external integrations"""
        return {
            "project_root": str(self.project_root.absolute()),
            "content_path": str(self.content_dir.absolute()),
            "assets_path": str(self.assets_dir.absolute()),
            "config": self.config
        }


def main():
    """Example usage"""
    # Initialize asset manager
    manager = AssetManager(".")
    
    # Get project info
    info = manager.get_project_info()
    print(json.dumps(info, indent=2))
    
    # Example: Register ComfyUI source
    comfyui_config = {
        "enabled": True,
        "output_path": "Content/ImportedAssets/ComfyUI",
        "api_endpoint": "http://localhost:8188",
        "watch_interval": 5.0
    }
    manager.register_asset_source("comfyui", comfyui_config)


if __name__ == "__main__":
    main()

