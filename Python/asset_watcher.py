"""
Asset Watcher - Phase 2: Asset Automation Integration
Watches directories for new assets and automatically imports them to Unreal
"""

import os
import time
import json
import shutil
import logging
from pathlib import Path
from typing import Dict, List, Optional, Callable
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileModifiedEvent
import hashlib

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AssetWatcherHandler(FileSystemEventHandler):
    """Handler for file system events"""
    
    def __init__(self, callback: Callable, watch_formats: List[str], processed_files: set):
        """
        Initialize handler
        
        Args:
            callback: Function to call when new asset detected
            watch_formats: List of file extensions to watch
            processed_files: Set of already processed files (by hash)
        """
        self.callback = callback
        self.watch_formats = [ext.lower() for ext in watch_formats]
        self.processed_files = processed_files
    
    def on_created(self, event):
        """Handle file creation event"""
        if not event.is_directory:
            self._process_file(event.src_path)
    
    def on_modified(self, event):
        """Handle file modification event"""
        if not event.is_directory:
            # Small delay to ensure file is fully written
            time.sleep(0.5)
            self._process_file(event.src_path)
    
    def _process_file(self, file_path: str):
        """Process file if it matches watched formats"""
        path = Path(file_path)
        if path.suffix.lower() in self.watch_formats:
            # Check if already processed
            file_hash = self._get_file_hash(path)
            if file_hash not in self.processed_files:
                self.processed_files.add(file_hash)
                logger.info(f"New asset detected: {path.name}")
                self.callback(path)
    
    def _get_file_hash(self, file_path: Path) -> str:
        """Get MD5 hash of file (for deduplication)"""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception:
            return ""


class AssetWatcher:
    """Watches directories for new assets and triggers import"""
    
    def __init__(self, project_root: str, watch_directories: List[str], import_formats: List[str]):
        """
        Initialize Asset Watcher
        
        Args:
            project_root: Path to Unreal Engine project root
            watch_directories: List of directories to watch
            import_formats: List of file extensions to watch
        """
        self.project_root = Path(project_root)
        self.watch_directories = [Path(d) for d in watch_directories]
        self.import_formats = import_formats
        self.observer = Observer()
        self.processed_files = set()
        self.handlers = []
        
        # Create processed files tracking file
        self.processed_file_path = self.project_root / "Config" / "ProcessedAssets.json"
        self._load_processed_files()
    
    def _load_processed_files(self):
        """Load list of already processed files"""
        if self.processed_file_path.exists():
            try:
                with open(self.processed_file_path, 'r') as f:
                    data = json.load(f)
                    self.processed_files = set(data.get("processed_files", []))
            except Exception as e:
                logger.warning(f"Could not load processed files: {e}")
    
    def _save_processed_files(self):
        """Save list of processed files"""
        try:
            self.processed_file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.processed_file_path, 'w') as f:
                json.dump({"processed_files": list(self.processed_files)}, f, indent=2)
        except Exception as e:
            logger.error(f"Could not save processed files: {e}")
    
    def _on_new_asset(self, asset_path: Path):
        """
        Called when new asset is detected
        
        Args:
            asset_path: Path to new asset file
        """
        logger.info(f"Processing new asset: {asset_path}")
        
        # Determine asset category
        category = self._categorize_asset(asset_path)
        
        # Move/organize asset
        target_path = self._organize_asset(asset_path, category)
        
        if target_path:
            logger.info(f"Asset organized: {asset_path.name} -> {target_path}")
            # Trigger import callback would go here
            # (Actual Unreal import happens via separate script)
    
    def _categorize_asset(self, asset_path: Path) -> str:
        """Determine asset category based on file extension"""
        ext = asset_path.suffix.lower()
        
        model_formats = [".fbx", ".obj", ".gltf", ".glb", ".usd", ".usda"]
        texture_formats = [".png", ".jpg", ".jpeg", ".exr", ".hdr", ".tga", ".dds"]
        animation_formats = [".fbx"]
        
        if ext in model_formats:
            return "Models"
        elif ext in texture_formats:
            return "Textures"
        elif ext in animation_formats:
            return "Animations"
        else:
            return "Misc"
    
    def _organize_asset(self, asset_path: Path, category: str) -> Optional[Path]:
        """Organize asset into proper directory"""
        try:
            target_dir = self.project_root / "Content" / category
            target_dir.mkdir(parents=True, exist_ok=True)
            
            target_path = target_dir / asset_path.name
            
            # Handle duplicates
            counter = 1
            while target_path.exists():
                stem = asset_path.stem
                target_path = target_dir / f"{stem}_{counter}{asset_path.suffix}"
                counter += 1
            
            # Move file
            shutil.move(str(asset_path), str(target_path))
            return target_path
        except Exception as e:
            logger.error(f"Failed to organize asset: {e}")
            return None
    
    def start(self):
        """Start watching directories"""
        for watch_dir in self.watch_directories:
            if watch_dir.exists():
                handler = AssetWatcherHandler(
                    self._on_new_asset,
                    self.import_formats,
                    self.processed_files
                )
                self.handlers.append(handler)
                self.observer.schedule(handler, str(watch_dir), recursive=True)
                logger.info(f"Watching: {watch_dir}")
            else:
                logger.warning(f"Watch directory does not exist: {watch_dir}")
        
        if self.handlers:
            self.observer.start()
            logger.info("Asset watcher started")
        else:
            logger.warning("No valid directories to watch")
    
    def stop(self):
        """Stop watching directories"""
        self.observer.stop()
        self.observer.join()
        self._save_processed_files()
        logger.info("Asset watcher stopped")
    
    def run_forever(self):
        """Run watcher continuously"""
        try:
            self.start()
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Stopping asset watcher...")
            self.stop()


def main():
    """Example usage"""
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from Python.asset_manager import AssetManager
    
    # Load config
    manager = AssetManager(".")
    config = manager.config
    
    # Get watch directories
    watch_dirs = []
    for source_name, source_config in config.get("asset_sources", {}).items():
        if source_config.get("enabled"):
            output_path = source_config.get("output_path")
            if output_path:
                watch_dirs.append(str(Path(".") / output_path))
    
    # Default watch directories
    if not watch_dirs:
        watch_dirs = [
            "Content/ImportedAssets/ComfyUI/Generated/Output",
            "Content/ImportedAssets/ComfyUI/Generated/Input"
        ]
    
    # Get import formats
    import_formats = config.get("import_formats", [".fbx", ".obj", ".gltf", ".png", ".jpg"])
    texture_formats = config.get("texture_formats", [".png", ".jpg", ".exr", ".hdr"])
    all_formats = import_formats + texture_formats
    
    # Start watcher
    watcher = AssetWatcher(".", watch_dirs, all_formats)
    watcher.run_forever()


if __name__ == "__main__":
    main()


