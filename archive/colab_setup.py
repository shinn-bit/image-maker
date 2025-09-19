#!/usr/bin/env python3
"""
Google Colab Pro環境でのセットアップスクリプト
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def setup_colab_environment():
    """Colab環境のセットアップ"""
    print("🚀 Google Colab Pro環境セットアップ開始")
    print("=" * 60)
    
    # 1. GPU確認
    print("\n1️⃣ GPU環境の確認:")
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
            print(f"✅ GPU: {gpu_name}")
            print(f"✅ GPU Memory: {gpu_memory:.1f} GB")
        else:
            print("❌ GPUが利用できません")
            return False
    except ImportError:
        print("⚠️ PyTorchがインストールされていません")
    
    # 2. 必要なディレクトリの作成
    print("\n2️⃣ ディレクトリ構造の作成:")
    directories = [
        "lora",
        "processed_poses", 
        "logs",
        "models",
        "ip_adapter",
        "dataset_cache"
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ ディレクトリ作成: {directory}")
        else:
            print(f"✅ ディレクトリ存在: {directory}")
    
    # 3. 環境変数の設定
    print("\n3️⃣ 環境変数の設定:")
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:512'
    print("✅ CUDA環境変数設定完了")
    
    # 4. メモリ最適化設定
    print("\n4️⃣ メモリ最適化設定:")
    try:
        import torch
        torch.cuda.empty_cache()
        print("✅ GPUメモリクリア完了")
    except:
        pass
    
    print("\n🎉 Colab環境セットアップ完了！")
    return True

def install_dependencies():
    """依存関係のインストール"""
    print("\n📦 依存関係のインストール:")
    print("-" * 40)
    
    # Colab用のrequirements.txt
    requirements = [
        "torch>=2.0.0",
        "torchvision>=0.15.0", 
        "diffusers>=0.21.0",
        "transformers>=4.30.0",
        "accelerate>=0.20.0",
        "gradio>=3.40.0",
        "Pillow>=9.5.0",
        "numpy>=1.24.0",
        "scikit-learn>=1.3.0",
        "opencv-python>=4.8.0",
        "xformers>=0.0.20",  # メモリ効率化
        "bitsandbytes>=0.41.0",  # 量子化
        "gdown>=4.7.0",  # Google Driveダウンロード
    ]
    
    for package in requirements:
        try:
            print(f"📦 インストール中: {package}")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
            print(f"✅ インストール完了: {package}")
        except subprocess.CalledProcessError as e:
            print(f"❌ インストール失敗: {package} - {e}")
    
    print("\n✅ 依存関係のインストール完了！")

def setup_models():
    """モデルのセットアップ"""
    print("\n🤖 モデルのセットアップ:")
    print("-" * 40)
    
    # モデルダウンロード用の設定
    model_configs = {
        "base_model": "runwayml/stable-diffusion-v1-5",
        "controlnet_model": "lllyasviel/sd-controlnet-openpose",
        "ip_adapter_model": "h94/IP-Adapter"
    }
    
    print("📋 必要なモデル:")
    for name, model_id in model_configs.items():
        print(f"  🏷️ {name}: {model_id}")
    
    print("\n⚠️ 注意: モデルは初回実行時に自動ダウンロードされます")
    print("💾 ダウンロードサイズ: 約15-20GB")
    print("⏱️ ダウンロード時間: 約10-30分（回線速度による）")

def create_colab_main():
    """Colab用のmain.pyを作成"""
    print("\n📝 Colab用main.pyの作成:")
    print("-" * 40)
    
    colab_main_content = '''#!/usr/bin/env python3
"""
Google Colab Pro用のメインアプリケーション
"""

import os
import sys
import gradio as gr
from main import ImageGenerationPipeline, create_ui

def setup_colab():
    """Colab環境のセットアップ"""
    print("🚀 Colab環境セットアップ中...")
    
    # GPU確認
    import torch
    if torch.cuda.is_available():
        print(f"✅ GPU: {torch.cuda.get_device_name(0)}")
        print(f"✅ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    else:
        print("❌ GPUが利用できません")
        return False
    
    # 環境変数設定
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:512'
    
    return True

def main():
    """メイン関数"""
    print("🎨 キャラクター画像生成AI (Colab Pro版)")
    print("=" * 50)
    
    # Colab環境セットアップ
    if not setup_colab():
        print("❌ Colab環境セットアップに失敗しました")
        return
    
    try:
        # パイプラインの初期化
        print("\\n📦 パイプラインを初期化中...")
        pipeline = ImageGenerationPipeline()
        print("✅ パイプライン初期化完了")
        
        # UI作成
        print("\\n🖥️ UIを作成中...")
        demo = create_ui(pipeline)
        print("✅ UI作成完了")
        
        # アプリケーション起動
        print("\\n🚀 アプリケーションを起動中...")
        print("📱 外部アクセス用URLが表示されます")
        
        # Colab用の設定
        demo.launch(
            share=True,  # 外部アクセス可能
            server_name="0.0.0.0",
            server_port=7860,
            show_error=True,
            quiet=False
        )
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        import traceback
        print(f"詳細: {traceback.format_exc()}")

if __name__ == "__main__":
    main()
'''
    
    with open("colab_main.py", "w", encoding="utf-8") as f:
        f.write(colab_main_content)
    
    print("✅ colab_main.py作成完了")

def main():
    """メイン関数"""
    print("🔧 Google Colab Pro環境セットアップ")
    print("=" * 60)
    
    # 環境セットアップ
    if not setup_colab_environment():
        print("❌ 環境セットアップに失敗しました")
        return
    
    # 依存関係インストール
    install_dependencies()
    
    # モデルセットアップ
    setup_models()
    
    # Colab用main.py作成
    create_colab_main()
    
    print("\n" + "=" * 60)
    print("🎉 Google Colab Pro環境セットアップ完了！")
    print("\n📋 次のステップ:")
    print("1. 必要なファイルをColabにアップロード")
    print("2. colab_main.pyを実行")
    print("3. 外部アクセスURLでアプリケーションを確認")

if __name__ == "__main__":
    main()
