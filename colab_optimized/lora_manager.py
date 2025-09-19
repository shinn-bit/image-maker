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
            }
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

    def apply_specific_lora(self, lora_name, scale=0.8):
        """特定のLoRAを適用"""
        print(f"🔧 LoRAマネージャー: apply_specific_lora呼び出し")
        print(f"  lora_name: {lora_name} (型: {type(lora_name)})")
        print(f"  scale: {scale}")
        print(f"  available_lora_files: {list(self.lora_files.keys())}")
        print(f"  pipeline設定済み: {hasattr(self, 'pipeline') and self.pipeline is not None}")
        
        # "none"の場合は何もしない
        if lora_name == "none":
            print(f"✅ LoRA: {lora_name} - デフォルトスタイルを使用")
            return
        
        if lora_name in self.lora_files:
            lora_info = self.lora_files[lora_name]
            print(f"🔍 LoRA情報: {lora_info}")
            if os.path.exists(lora_info["path"]):
                print(f"📁 LoRAファイル存在確認: {lora_info['path']}")
                print(f"Loading LoRA: {lora_name} from {lora_info['path']}")
                # パイプラインは外部から設定される
                if hasattr(self, 'pipeline') and self.pipeline is not None:
                    try:
                        print(f"🔧 LoRA重み読み込み開始...")
                        self.pipeline.load_lora_weights(lora_info["path"])
                        print(f"🔧 LoRA融合開始...")
                        self.pipeline.fuse_lora(scale=scale)
                        print(f"✅ LoRA {lora_name} 適用完了 (強度: {scale})")
                    except Exception as e:
                        print(f"❌ LoRA適用エラー: {e}")
                        import traceback
                        traceback.print_exc()
                else:
                    print(f"❌ Warning: Pipeline not set for LoRA application")
                    print(f"  hasattr(self, 'pipeline'): {hasattr(self, 'pipeline')}")
                    if hasattr(self, 'pipeline'):
                        print(f"  self.pipeline: {self.pipeline}")
            else:
                print(f"❌ Warning: LoRA file not found: {lora_info['path']}")
        else:
            print(f"❌ Warning: Unknown LoRA: {lora_name}")
            print(f"  Available LoRAs: {list(self.lora_files.keys())}")
    
    def set_pipeline(self, pipeline):
        """パイプラインを設定"""
        self.pipeline = pipeline