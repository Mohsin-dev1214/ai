"""
GPU Configuration Manager - Phase 1 Base Setup
Handles GPU-specific configurations and optimizations
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Optional, List

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GPUConfigManager:
    """Manages GPU configuration and optimization settings"""
    
    def __init__(self, project_root: str):
        """
        Initialize GPU Config Manager
        
        Args:
            project_root: Path to Unreal Engine project root
        """
        self.project_root = Path(project_root)
        self.config_dir = self.project_root / "Config"
        self.engine_ini = self.config_dir / "DefaultEngine.ini"
        self.scalability_ini = self.config_dir / "DefaultScalability.ini"
        
    def detect_gpu(self) -> Dict:
        """
        Detect GPU information using system commands
        
        Returns:
            Dictionary with GPU information
        """
        try:
            import subprocess
            
            # Try to get GPU info using nvidia-smi or dxdiag
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                gpu_info = result.stdout.strip().split(',')
                return {
                    "vendor": "NVIDIA",
                    "name": gpu_info[0].strip(),
                    "memory_gb": gpu_info[1].strip(),
                    "driver_version": gpu_info[2].strip(),
                    "detected": True
                }
            else:
                # Fallback to basic detection
                return {
                    "vendor": "Unknown",
                    "name": "Unknown",
                    "detected": False
                }
        except Exception as e:
            logger.warning(f"Could not detect GPU: {e}")
            return {
                "vendor": "Unknown",
                "name": "Unknown",
                "detected": False
            }
    
    def get_recommended_settings(self, gpu_info: Optional[Dict] = None) -> Dict:
        """
        Get recommended render settings based on GPU
        
        Args:
            gpu_info: Optional GPU information dictionary
        
        Returns:
            Dictionary with recommended settings
        """
        if not gpu_info:
            gpu_info = self.detect_gpu()
        
        # Default high-performance settings
        settings = {
            "r.RayTracing": False,
            "r.PathTracing": False,
            "r.VirtualTextures": False,
            "r.Streaming.PoolSize": 2000,
            "r.Streaming.UseFixedPoolSize": True,
            "r.Streaming.Boost": 1.0,
            "r.AllowOcclusionQueries": True,
            "r.EarlyZPass": 3,
            "r.MaterialQualityLevel": 0,
            "r.ViewDistanceScale": 1.0,
            "r.ShadowQuality": 2,
            "r.PostProcessQuality": 2,
            "r.EffectsQuality": 2,
            "r.TextureQuality": 0,
            "r.GPUCrashDebugging": False,
            "r.GPUTimeout": False
        }
        
        # Adjust based on GPU if detected
        if gpu_info.get("detected"):
            gpu_name = gpu_info.get("name", "").upper()
            
            # High-end GPU settings (RTX 3070, 3080, 3090, 4080, 4090, etc.)
            if any(term in gpu_name for term in ["RTX 30", "RTX 40", "RTX 50", "A6000", "A100"]):
                settings.update({
                    "r.RayTracing": True,
                    "r.PathTracing": True,
                    "r.Streaming.PoolSize": 4000,
                    "r.ShadowQuality": 3,
                    "r.PostProcessQuality": 3
                })
                logger.info("High-end GPU detected - enabling advanced features")
            
            # Mid-range GPU settings
            elif any(term in gpu_name for term in ["RTX 20", "GTX 16", "RTX 3060"]):
                settings.update({
                    "r.RayTracing": True,
                    "r.PathTracing": False,
                    "r.Streaming.PoolSize": 3000
                })
                logger.info("Mid-range GPU detected - enabling ray tracing")
        
        return settings
    
    def update_engine_ini(self, settings: Dict):
        """
        Update DefaultEngine.ini with GPU settings
        
        Args:
            settings: Dictionary of settings to apply
        """
        if not self.engine_ini.exists():
            logger.error(f"DefaultEngine.ini not found at: {self.engine_ini}")
            return
        
        # Read existing config
        with open(self.engine_ini, 'r') as f:
            content = f.read()
        
        # Check if SystemSettings section exists
        if "[SystemSettings]" not in content:
            content += "\n[SystemSettings]\n"
        
        # Append GPU settings
        gpu_settings_section = "\n; GPU Configuration (Auto-generated)\n"
        for key, value in settings.items():
            gpu_settings_section += f"{key}={value}\n"
        
        content += gpu_settings_section
        
        # Write back
        with open(self.engine_ini, 'w') as f:
            f.write(content)
        
        logger.info("Updated DefaultEngine.ini with GPU settings")
    
    def create_scalability_config(self, preset: str = "High"):
        """
        Create scalability configuration file
        
        Args:
            preset: Scalability preset (Low, Medium, High, Epic, Cinematic)
        """
        presets = {
            "Low": {
                "sg.ViewDistanceQuality": 0,
                "sg.AntiAliasingQuality": 0,
                "sg.ShadowQuality": 0,
                "sg.PostProcessQuality": 0,
                "sg.TextureQuality": 0,
                "sg.EffectsQuality": 0,
                "sg.FoliageQuality": 0,
                "sg.ShadingQuality": 0
            },
            "Medium": {
                "sg.ViewDistanceQuality": 1,
                "sg.AntiAliasingQuality": 1,
                "sg.ShadowQuality": 1,
                "sg.PostProcessQuality": 1,
                "sg.TextureQuality": 1,
                "sg.EffectsQuality": 1,
                "sg.FoliageQuality": 1,
                "sg.ShadingQuality": 1
            },
            "High": {
                "sg.ViewDistanceQuality": 2,
                "sg.AntiAliasingQuality": 2,
                "sg.ShadowQuality": 2,
                "sg.PostProcessQuality": 2,
                "sg.TextureQuality": 2,
                "sg.EffectsQuality": 2,
                "sg.FoliageQuality": 2,
                "sg.ShadingQuality": 2
            },
            "Epic": {
                "sg.ViewDistanceQuality": 3,
                "sg.AntiAliasingQuality": 3,
                "sg.ShadowQuality": 3,
                "sg.PostProcessQuality": 3,
                "sg.TextureQuality": 3,
                "sg.EffectsQuality": 3,
                "sg.FoliageQuality": 3,
                "sg.ShadingQuality": 3
            },
            "Cinematic": {
                "sg.ViewDistanceQuality": 4,
                "sg.AntiAliasingQuality": 4,
                "sg.ShadowQuality": 4,
                "sg.PostProcessQuality": 4,
                "sg.TextureQuality": 4,
                "sg.EffectsQuality": 4,
                "sg.FoliageQuality": 4,
                "sg.ShadingQuality": 4
            }
        }
        
        if preset not in presets:
            logger.warning(f"Unknown preset '{preset}', using 'High'")
            preset = "High"
        
        config_content = "[ScalabilityGroups]\n"
        for key, value in presets[preset].items():
            config_content += f"{key}={value}\n"
        
        config_content += "\n[/Script/Engine.ScalabilitySettings]\n"
        config_content += "PerPlatformSettings=(PerPlatform=DefaultScalability.ini)\n"
        
        with open(self.scalability_ini, 'w') as f:
            f.write(config_content)
        
        logger.info(f"Created scalability config with '{preset}' preset")


def main():
    """Example usage"""
    manager = GPUConfigManager(".")
    
    # Detect GPU
    gpu_info = manager.detect_gpu()
    print(f"GPU Info: {gpu_info}")
    
    # Get recommended settings
    settings = manager.get_recommended_settings(gpu_info)
    print(f"\nRecommended Settings: {settings}")
    
    # Update engine config (uncomment to apply)
    # manager.update_engine_ini(settings)
    
    # Create scalability config
    manager.create_scalability_config("High")


if __name__ == "__main__":
    main()






