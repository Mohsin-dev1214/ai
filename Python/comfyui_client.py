"""
ComfyUI Client - Phase 2: Asset Automation Integration
Connects to ComfyUI API for automated asset generation and retrieval
"""

import os
import json
import time
import requests
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ComfyUIClient:
    """Client for interacting with ComfyUI API"""
    
    def __init__(self, api_endpoint: str = "http://localhost:8188"):
        """
        Initialize ComfyUI Client
        
        Args:
            api_endpoint: ComfyUI API endpoint URL
        """
        self.api_endpoint = api_endpoint.rstrip('/')
        self.api_base = f"{self.api_endpoint}/api/v1"
        self.client_id = str(uuid.uuid4())
        
    def _get(self, endpoint: str) -> Optional[Dict]:
        """Make GET request to ComfyUI API"""
        try:
            url = f"{self.api_base}/{endpoint}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"GET request failed: {e}")
            return None
    
    def _post(self, endpoint: str, data: Dict) -> Optional[Dict]:
        """Make POST request to ComfyUI API"""
        try:
            url = f"{self.api_base}/{endpoint}"
            response = requests.post(url, json=data, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"POST request failed: {e}")
            return None
    
    def check_connection(self) -> bool:
        """
        Check if ComfyUI server is reachable
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            result = self._get("system_stats")
            if result:
                logger.info(f"ComfyUI connected: {self.api_endpoint}")
                return True
        except Exception as e:
            logger.warning(f"ComfyUI not reachable: {e}")
        return False
    
    def get_queue_status(self) -> Optional[Dict]:
        """Get current queue status"""
        return self._get("queue")
    
    def get_history(self, max_items: int = 10) -> Optional[List[Dict]]:
        """
        Get workflow execution history
        
        Args:
            max_items: Maximum number of history items to retrieve
            
        Returns:
            List of workflow execution records
        """
        result = self._get("history")
        if result:
            # Get most recent items
            history = []
            for prompt_id, entry in list(result.items())[-max_items:]:
                history.append({
                    "prompt_id": prompt_id,
                    "status": entry.get("status"),
                    "outputs": entry.get("outputs", {})
                })
            return history
        return None
    
    def get_output_files(self, prompt_id: str) -> List[str]:
        """
        Get output file paths from a completed workflow
        
        Args:
            prompt_id: Workflow execution ID
            
        Returns:
            List of output file paths
        """
        history = self.get_history(max_items=100)
        if history:
            for entry in history:
                if entry.get("prompt_id") == prompt_id:
                    outputs = entry.get("outputs", {})
                    files = []
                    for node_id, node_outputs in outputs.items():
                        for output_key, output_data in node_outputs.items():
                            if "images" in output_data:
                                for img in output_data["images"]:
                                    files.append(img.get("filename", ""))
                    return files
        return []
    
    def queue_prompt(self, workflow: Dict) -> Optional[str]:
        """
        Queue a workflow for execution
        
        Args:
            workflow: ComfyUI workflow JSON
            
        Returns:
            Prompt ID if successful, None otherwise
        """
        data = {
            "prompt": workflow,
            "client_id": self.client_id
        }
        result = self._post("prompt", data)
        if result:
            prompt_id = result.get("prompt_id")
            logger.info(f"Workflow queued: {prompt_id}")
            return prompt_id
        return None
    
    def wait_for_completion(self, prompt_id: str, timeout: int = 300, check_interval: int = 2) -> bool:
        """
        Wait for workflow to complete
        
        Args:
            prompt_id: Workflow execution ID
            timeout: Maximum wait time in seconds
            check_interval: Check interval in seconds
            
        Returns:
            True if completed successfully, False if timeout or error
        """
        start_time = time.time()
        logger.info(f"Waiting for workflow {prompt_id} to complete...")
        
        while time.time() - start_time < timeout:
            history = self.get_history(max_items=100)
            if history:
                for entry in history:
                    if entry.get("prompt_id") == prompt_id:
                        status = entry.get("status")
                        if status == "completed":
                            logger.info(f"Workflow {prompt_id} completed")
                            return True
                        elif status == "error":
                            logger.error(f"Workflow {prompt_id} failed")
                            return False
            
            time.sleep(check_interval)
        
        logger.warning(f"Workflow {prompt_id} timeout after {timeout}s")
        return False
    
    def download_output(self, filename: str, output_dir: Path) -> Optional[Path]:
        """
        Download output file from ComfyUI
        
        Args:
            filename: Name of output file
            output_dir: Directory to save file
            
        Returns:
            Path to downloaded file if successful, None otherwise
        """
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            url = f"{self.api_endpoint}/view?filename={filename}"
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            
            output_path = output_dir / filename
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            logger.info(f"Downloaded: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Download failed: {e}")
            return None


class ComfyUIAssetPipeline:
    """Complete pipeline for ComfyUI asset generation and import"""
    
    def __init__(self, project_root: str, comfyui_endpoint: str = "http://localhost:8188"):
        """
        Initialize ComfyUI Asset Pipeline
        
        Args:
            project_root: Path to Unreal Engine project root
            comfyui_endpoint: ComfyUI API endpoint
        """
        self.project_root = Path(project_root)
        self.client = ComfyUIClient(comfyui_endpoint)
        self.output_dir = self.project_root / "Content" / "ImportedAssets" / "ComfyUI" / "Generated" / "Output"
        self.input_dir = self.project_root / "Content" / "ImportedAssets" / "ComfyUI" / "Generated" / "Input"
        
        # Create directories
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.input_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_texture(self, prompt: str, width: int = 1024, height: int = 1024) -> Optional[str]:
        """
        Generate texture using ComfyUI
        
        Args:
            prompt: Text prompt for generation
            width: Output width
            height: Output height
            
        Returns:
            Prompt ID if queued successfully
        """
        # Basic texture generation workflow
        workflow = {
            "1": {
                "inputs": {
                    "text": prompt,
                    "clip": ["CLIP", 1, 0]
                },
                "class_type": "CLIPTextEncode",
                "_meta": {"title": "CLIP Text Encode (Prompt)"}
            },
            "3": {
                "inputs": {
                    "seed": int(time.time()),
                    "steps": 20,
                    "cfg": 8.0,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "denoise": 1.0,
                    "model": ["MODEL", 2],
                    "positive": ["CLIP", 1, 0],
                    "negative": ["CLIP", 1, 1],
                    "latent_image": ["LATENT", 4, 0]
                },
                "class_type": "KSampler",
                "_meta": {"title": "KSampler"}
            },
            "4": {
                "inputs": {
                    "width": width,
                    "height": height,
                    "batch_size": 1
                },
                "class_type": "EmptyLatentImage",
                "_meta": {"title": "Empty Latent Image"}
            }
        }
        
        prompt_id = self.client.queue_prompt(workflow)
        return prompt_id
    
    def process_workflow(self, workflow: Dict) -> Optional[List[Path]]:
        """
        Process a complete ComfyUI workflow and download outputs
        
        Args:
            workflow: ComfyUI workflow JSON
            
        Returns:
            List of downloaded output file paths
        """
        prompt_id = self.client.queue_prompt(workflow)
        if not prompt_id:
            return None
        
        # Wait for completion
        if self.client.wait_for_completion(prompt_id):
            # Get output files
            files = self.client.get_output_files(prompt_id)
            downloaded = []
            for filename in files:
                if filename:
                    path = self.client.download_output(filename, self.output_dir)
                    if path:
                        downloaded.append(path)
            return downloaded
        
        return None


def main():
    """Example usage"""
    # Initialize pipeline
    pipeline = ComfyUIAssetPipeline(".")
    
    # Check connection
    if pipeline.client.check_connection():
        print("ComfyUI connected!")
        
        # Example: Generate texture
        prompt_id = pipeline.generate_texture("rusty metal texture, PBR material")
        if prompt_id:
            print(f"Texture generation queued: {prompt_id}")
    else:
        print("ComfyUI not reachable. Make sure ComfyUI is running on http://localhost:8188")


if __name__ == "__main__":
    main()

