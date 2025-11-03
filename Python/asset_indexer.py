"""
Asset Indexer - Phase 1 Completion
Creates JSON index of all assets for automation layer integration
"""

import os
import json
import hashlib
import logging
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AssetIndexer:
    """Creates and maintains asset index for automation integration"""
    
    def __init__(self, project_root: str):
        """
        Initialize Asset Indexer
        
        Args:
            project_root: Path to Unreal Engine project root
        """
        self.project_root = Path(project_root)
        self.content_dir = self.project_root / "Content"
        self.index_file = self.project_root / "Config" / "AssetIndex.json"
        
        # Asset categories to index
        self.asset_categories = {
            "models": ["fbx", "obj", "gltf", "glb", "usd", "usda"],
            "textures": ["png", "jpg", "jpeg", "exr", "hdr", "tga", "dds"],
            "materials": ["uasset", "umap"],
            "blueprints": ["uasset"],
            "animations": ["fbx", "usd"],
            "audio": ["wav", "mp3", "ogg"],
            "maps": ["umap"],
            "hdri": ["hdr", "exr"]
        }
    
    def get_file_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of file"""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            logger.warning(f"Could not hash {file_path}: {e}")
            return ""
    
    def get_file_info(self, file_path: Path, category: str) -> Dict:
        """Get information about a file"""
        stat = file_path.stat()
        
        return {
            "name": file_path.name,
            "path": str(file_path.relative_to(self.project_root)),
            "category": category,
            "size_bytes": stat.st_size,
            "size_mb": round(stat.st_size / (1024 * 1024), 2),
            "extension": file_path.suffix.lower(),
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "hash": self.get_file_hash(file_path),
            "comfyui_ready": category in ["models", "textures", "hdri"]
        }
    
    def scan_content_directory(self) -> Dict:
        """Scan Content directory and index all assets"""
        index = {
            "project_root": str(self.project_root),
            "generated": datetime.now().isoformat(),
            "version": "1.0",
            "assets": {
                "models": [],
                "textures": [],
                "materials": [],
                "blueprints": [],
                "animations": [],
                "audio": [],
                "maps": [],
                "hdri": []
            },
            "statistics": {
                "total_assets": 0,
                "total_size_mb": 0,
                "by_category": {}
            }
        }
        
        # Scan Content directory recursively
        if not self.content_dir.exists():
            logger.warning(f"Content directory not found: {self.content_dir}")
            return index
        
        total_size = 0
        category_counts = {}
        
        for root, dirs, files in os.walk(self.content_dir):
            # Skip intermediate directories
            if any(skip in root for skip in ["Intermediate", "Binaries", "Saved"]):
                continue
            
            for file in files:
                file_path = Path(root) / file
                ext = file_path.suffix.lower().lstrip('.')
                
                # Determine category
                category = None
                for cat, exts in self.asset_categories.items():
                    if ext in exts:
                        category = cat
                        break
                
                if category:
                    file_info = self.get_file_info(file_path, category)
                    index["assets"][category].append(file_info)
                    
                    total_size += file_info["size_bytes"]
                    category_counts[category] = category_counts.get(category, 0) + 1
                    logger.debug(f"Indexed: {file_path.relative_to(self.project_root)}")
        
        # Update statistics
        index["statistics"]["total_assets"] = sum(category_counts.values())
        index["statistics"]["total_size_mb"] = round(total_size / (1024 * 1024), 2)
        index["statistics"]["by_category"] = category_counts
        
        logger.info(f"Indexed {index['statistics']['total_assets']} assets")
        return index
    
    def export_index(self, output_path: Optional[Path] = None) -> Path:
        """
        Export asset index to JSON file
        
        Args:
            output_path: Optional custom output path
            
        Returns:
            Path to exported index file
        """
        index = self.scan_content_directory()
        
        if output_path is None:
            output_path = self.index_file
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(index, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Asset index exported to: {output_path}")
        return output_path
    
    def get_comfyui_assets(self) -> Dict:
        """Get assets ready for ComfyUI integration"""
        index = self.scan_content_directory()
        
        comfyui_ready = {
            "models": index["assets"]["models"],
            "textures": index["assets"]["textures"],
            "hdri": index["assets"]["hdri"]
        }
        
        return {
            "comfyui_ready": comfyui_ready,
            "count": sum(len(comfyui_ready[k]) for k in comfyui_ready),
            "exported": datetime.now().isoformat()
        }


def main():
    """Example usage"""
    indexer = AssetIndexer(".")
    
    # Export full index
    index_path = indexer.export_index()
    print(f"Asset index exported to: {index_path}")
    
    # Get ComfyUI ready assets
    comfyui = indexer.get_comfyui_assets()
    print(f"\nComfyUI ready assets: {comfyui['count']}")
    
    # Save ComfyUI index
    comfyui_path = Path(".") / "Config" / "ComfyUIAssetIndex.json"
    with open(comfyui_path, 'w') as f:
        json.dump(comfyui, f, indent=2)
    print(f"ComfyUI asset index saved to: {comfyui_path}")


if __name__ == "__main__":
    main()

