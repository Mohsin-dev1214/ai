"""
Integration Service - Phase 2: Asset Automation Integration
Main service that coordinates ComfyUI, file watching, and Unreal import
"""

import os
import sys
import time
import json
import logging
import threading
from pathlib import Path
from typing import Optional

# Add Python directory to path
sys.path.insert(0, str(Path(__file__).parent))

from comfyui_client import ComfyUIClient, ComfyUIAssetPipeline
from asset_watcher import AssetWatcher
from asset_manager import AssetManager
from asset_indexer import AssetIndexer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IntegrationService:
    """Main service coordinating all Phase 2 integrations"""
    
    def __init__(self, project_root: str):
        """
        Initialize Integration Service
        
        Args:
            project_root: Path to Unreal Engine project root
        """
        self.project_root = Path(project_root)
        self.asset_manager = AssetManager(str(self.project_root))
        self.config = self.asset_manager.config
        
        # Initialize components
        self.comfyui_client = None
        self.comfyui_pipeline = None
        self.asset_watcher = None
        
        # Service state
        self.running = False
        self.threads = []
        
    def initialize_comfyui(self):
        """Initialize ComfyUI connection"""
        comfyui_config = self.config.get("asset_sources", {}).get("comfyui", {})
        
        if comfyui_config.get("enabled"):
            api_endpoint = comfyui_config.get("api_endpoint", "http://localhost:8188")
            self.comfyui_client = ComfyUIClient(api_endpoint)
            self.comfyui_pipeline = ComfyUIAssetPipeline(str(self.project_root), api_endpoint)
            
            # Check connection
            if self.comfyui_client.check_connection():
                logger.info("ComfyUI initialized and connected")
                return True
            else:
                logger.warning("ComfyUI not reachable - will retry on use")
                return False
        else:
            logger.info("ComfyUI disabled in config")
            return False
    
    def initialize_asset_watcher(self):
        """Initialize asset file watcher"""
        watch_dirs = []
        
        # Get watch directories from config
        for source_name, source_config in self.config.get("asset_sources", {}).items():
            if source_config.get("enabled"):
                output_path = source_config.get("output_path")
                if output_path:
                    watch_dirs.append(str(self.project_root / output_path))
        
        # Default watch directories
        if not watch_dirs:
            watch_dirs = [
                str(self.project_root / "Content" / "ImportedAssets" / "ComfyUI" / "Generated" / "Output"),
                str(self.project_root / "Content" / "ImportedAssets" / "ComfyUI" / "Generated" / "Input")
            ]
        
        # Get import formats
        import_formats = self.config.get("import_formats", [".fbx", ".obj", ".gltf", ".usd", ".usda"])
        texture_formats = self.config.get("texture_formats", [".png", ".jpg", ".exr", ".hdr"])
        all_formats = import_formats + texture_formats
        
        self.asset_watcher = AssetWatcher(
            str(self.project_root),
            watch_dirs,
            all_formats
        )
        
        logger.info(f"Asset watcher initialized for {len(watch_dirs)} directories")
    
    def start_watcher(self):
        """Start asset watcher in background thread"""
        if self.asset_watcher:
            def run_watcher():
                self.asset_watcher.start()
                while self.running:
                    time.sleep(1)
                self.asset_watcher.stop()
            
            thread = threading.Thread(target=run_watcher, daemon=True)
            thread.start()
            self.threads.append(thread)
            logger.info("Asset watcher started")
    
    def generate_asset(self, prompt: str, asset_type: str = "texture", **kwargs) -> Optional[str]:
        """
        Generate asset using ComfyUI
        
        Args:
            prompt: Generation prompt
            asset_type: Type of asset (texture, model, etc.)
            **kwargs: Additional generation parameters
            
        Returns:
            Prompt ID if queued successfully
        """
        if not self.comfyui_pipeline:
            if not self.initialize_comfyui():
                logger.error("ComfyUI not available")
                return None
        
        if asset_type == "texture":
            width = kwargs.get("width", 1024)
            height = kwargs.get("height", 1024)
            prompt_id = self.comfyui_pipeline.generate_texture(prompt, width, height)
            return prompt_id
        else:
            logger.warning(f"Unsupported asset type: {asset_type}")
            return None
    
    def wait_for_generation(self, prompt_id: str, timeout: int = 300) -> bool:
        """Wait for asset generation to complete"""
        if not self.comfyui_client:
            return False
        
        return self.comfyui_client.wait_for_completion(prompt_id, timeout)
    
    def update_asset_index(self):
        """Update asset index after new imports"""
        indexer = AssetIndexer(str(self.project_root))
        index_path = indexer.export_index()
        logger.info(f"Asset index updated: {index_path}")
    
    def start(self):
        """Start the integration service"""
        logger.info("Starting Phase 2 Integration Service...")
        
        # Initialize components
        self.initialize_comfyui()
        self.initialize_asset_watcher()
        
        # Start watcher
        self.running = True
        self.start_watcher()
        
        logger.info("Integration Service started")
    
    def stop(self):
        """Stop the integration service"""
        logger.info("Stopping Integration Service...")
        self.running = False
        
        if self.asset_watcher:
            self.asset_watcher.stop()
        
        logger.info("Integration Service stopped")
    
    def run_forever(self):
        """Run service continuously"""
        try:
            self.start()
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            self.stop()


def main():
    """Main entry point"""
    service = IntegrationService(".")
    service.run_forever()


if __name__ == "__main__":
    main()

