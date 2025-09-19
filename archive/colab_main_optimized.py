#!/usr/bin/env python3
"""
Google Colab Pro用の最適化されたメインアプリケーション
"""

import os
import sys
import torch
import gradio as gr
from pathlib import Path

# Colab環境の設定
def setup_colab_environment():
    """Colab環境の最適化設定"""
    print("🚀 Colab環境セットアップ中...")
    
    # 作業ディレクトリの設定
    os.chdir('/content/image_maker')
    
    # GPU確認
    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"✅ GPU: {gpu_name}")
        print(f"✅ GPU Memory: {gpu_memory:.1f} GB")
        
        # GPU最適化設定
        torch.backends.cudnn.benchmark = True
        torch.backends.cuda.matmul.allow_tf32 = True
        
        # メモリ効率化
        torch.cuda.empty_cache()
        
    else:
        print("❌ GPUが利用できません")
        return False
    
    # 環境変数設定
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:512'
    os.environ['HF_HOME'] = '/content/image_maker/models'
    os.environ['TRANSFORMERS_CACHE'] = '/content/image_maker/models'
    
    return True

def main():
    """メイン関数"""
    print("🎨 キャラクター画像生成AI (Colab Pro最適化版)")
    print("=" * 50)
    
    # Colab環境セットアップ
    if not setup_colab_environment():
        print("❌ Colab環境セットアップに失敗しました")
        return
    
    try:
        # パイプラインの初期化
        print("\n📦 パイプラインを初期化中...")
        from main import ImageGenerationPipeline, create_ui
        
        pipeline = ImageGenerationPipeline()
        print("✅ パイプライン初期化完了")
        
        # UI作成
        print("\n🖥️ UIを作成中...")
        demo = create_ui(pipeline)
        print("✅ UI作成完了")
        
        # アプリケーション起動
        print("\n🚀 アプリケーションを起動中...")
        print("📱 外部アクセス用URLが表示されます")
        
        # Colab用の最適化設定
        demo.launch(
            share=True,  # 外部アクセス可能
            server_name="0.0.0.0",
            server_port=7860,
            show_error=True,
            quiet=False,
            inbrowser=False,  # Colabでは不要
            favicon_path=None
        )
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        import traceback
        print(f"詳細: {traceback.format_exc()}")

if __name__ == "__main__":
    main()
