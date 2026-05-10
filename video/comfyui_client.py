import requests
import json
import time
import os
from typing import Optional, Dict
from utils.logger import get_logger
from config import Config

logger = get_logger(__name__)

class ComfyUIClient:
    def __init__(self):
        self.host = Config.COMFYUI_HOST
        self.timeout = 300
    
    def check_connection(self) -> bool:
        """Check if ComfyUI is running"""
        try:
            response = requests.get(f"{self.host}/system_stats", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def queue_prompt(self, workflow: Dict) -> str:
        """Queue a prompt for generation"""
        logger.info("Queuing prompt to ComfyUI")
        
        response = requests.post(
            f"{self.host}/prompt",
            json={"prompt": workflow},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get("prompt_id", "")
        raise Exception(f"Failed to queue prompt: {response.text}")
    
    def get_history(self, prompt_id: str) -> Dict:
        """Get generation history"""
        response = requests.get(f"{self.host}/history/{prompt_id}", timeout=10)
        return response.json()
    
    def wait_for_completion(self, prompt_id: str, max_wait: int = 300) -> Optional[str]:
        """Wait for video generation to complete"""
        logger.info(f"Waiting for completion: {prompt_id}")
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            history = self.get_history(prompt_id)
            if prompt_id in history:
                status = history[prompt_id].get("status", {})
                if status.get("completed", False):
                    outputs = history[prompt_id].get("outputs", {})
                    for node_id, output in outputs.items():
                        if "images" in output:
                            return output["images"][0].get("filename")
            time.sleep(2)
        
        return None
    
    def download_output(self, filename: str) -> str:
        """Download generated video/image"""
        response = requests.get(f"{self.host}/view?filename={filename}", timeout=60)
        
        output_dir = "./output/videos"
        os.makedirs(output_dir, exist_ok=True)
        
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "wb") as f:
            f.write(response.content)
        
        logger.info(f"Video saved to: {filepath}")
        return filepath
    
    def generate_video(self, prompt: str, workflow_type: str = "animediff") -> Optional[str]:
        """Generate video using ComfyUI workflow"""
        if not self.check_connection():
            logger.error("ComfyUI not connected! Make sure it's running.")
            return None
        
        logger.info(f"Generating video with prompt: {prompt}")
        
        workflow = self._get_workflow(prompt, workflow_type)
        prompt_id = self.queue_prompt(workflow)
        
        filename = self.wait_for_completion(prompt_id)
        if filename:
            return self.download_output(filename)
        
        return None
    
    def _get_workflow(self, prompt: str, workflow_type: str) -> Dict:
        """Get the workflow JSON for the generation"""
        if workflow_type == "animediff":
            return {
                "1": {"inputs": {"text": prompt}, "class_type": "Text Prompt"},
                "2": {"inputs": {"model": "animatediff_model"}, "class_type": "AnimatedDiffLoader"},
                "3": {"inputs": {"width": 512, "height": 512, "steps": 20}, "class_type": "KSampler"},
                "4": {"inputs": {"images": "result"}, "class_type": "SaveImage"}
            }
        return {}
    
    def get_queue_status(self) -> Dict:
        """Get current queue status"""
        try:
            response = requests.get(f"{self.host}/queue", timeout=10)
            return response.json()
        except:
            return {"error": "Failed to get queue status"}