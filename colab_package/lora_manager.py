import gdown
import os

class LoraManager:
    def __init__(self):
        self.lora_files = {
            "vector": {
                "id": "local",
                "path": "./lora/vector_illustration_lora-15.safetensors"
            },
            "ink": {
                "id": "local",
                "path": "./lora/ink_lineart_lora-12.safetensors"
            },
            "pastel": {
                "id": "local",
                "path": "./lora/pastel_illustration_lora-15.safetensors"
            },
            "clay": {
                "id": "local",
                "path": "./lora/clay_3d_lora-18.safetensors"
            },
        }
        self._download_loras()

    def _download_lora(self, file_id, output_path):
        """Google DriveからLoRAファイルをダウンロード"""
        url = f'https://drive.google.com/uc?export=download&id={file_id}'
        gdown.download(url, output_path, quiet=False, fuzzy=True)

    def _download_loras(self):
        """必要なLoRAファイルをすべてダウンロード"""
        for name, info in self.lora_files.items():
            if not os.path.exists(info["path"]):
                if info["id"] == "local":
                    print(f"Local LoRA file not found: {info['path']}")
                else:
                    self._download_lora(info["id"], info["path"])

    def apply_loras_to_pipeline(self, pipeline, scale=0.8):
        """パイプラインにLoRAを適用"""
        for info in self.lora_files.values():
            pipeline.load_lora_weights(info["path"])
        pipeline.fuse_lora(scale=scale)

    def apply_specific_lora(self, pipeline, lora_name, scale=0.8):
        """特定のLoRAを適用"""
        if lora_name in self.lora_files:
            lora_info = self.lora_files[lora_name]
            if os.path.exists(lora_info["path"]):
                print(f"Loading LoRA: {lora_name} from {lora_info['path']}")
                pipeline.load_lora_weights(lora_info["path"])
                pipeline.fuse_lora(scale=scale)
            else:
                print(f"Warning: LoRA file not found: {lora_info['path']}")
        else:
            print(f"Warning: Unknown LoRA: {lora_name}")