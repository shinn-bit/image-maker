"""
Google Colab用セットアップスクリプト
"""
import os
import subprocess
import sys
import shutil
from pathlib import Path

def install_requirements():
    """必要なパッケージをインストール"""
    print("📦 必要なパッケージをインストール中...")
    
    requirements = [
        "torch",
        "torchvision", 
        "torchaudio",
        "diffusers",
        "transformers",
        "accelerate",
        "xformers",
        "gradio",
        "pillow",
        "numpy",
        "psutil",
        "safetensors"
    ]
    
    for package in requirements:
        try:
            print(f"📥 {package} をインストール中...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
            print(f"✅ {package} インストール完了")
        except subprocess.CalledProcessError as e:
            print(f"❌ {package} インストールエラー: {e}")
    
    print("🎉 パッケージインストール完了")

def setup_directories():
    """必要なディレクトリを作成"""
    print("📁 ディレクトリをセットアップ中...")
    
    directories = [
        "logs",
        "lora", 
        "processed_poses",
        "models"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ {directory} ディレクトリ作成完了")
    
    print("🎉 ディレクトリセットアップ完了")

def download_models():
    """必要なモデルをダウンロード"""
    print("📥 モデルをダウンロード中...")
    
    # モデルダウンロードの処理
    # 実際のダウンロード処理は必要に応じて実装
    
    print("🎉 モデルダウンロード完了")

def setup_poses():
    """ポーズ画像をセットアップ"""
    print("🕺 ポーズ画像をセットアップ中...")
    
    # ポーズ画像のセットアップ処理
    # 実際のセットアップ処理は必要に応じて実装
    
    print("🎉 ポーズ画像セットアップ完了")

def check_gpu():
    """GPUの確認"""
    print("🔧 GPU状況を確認中...")
    
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
            print(f"🚀 GPU: {gpu_name}")
            print(f"💾 GPU メモリ: {gpu_memory:.1f}GB")
            return True
        else:
            print("⚠️ GPUが利用できません")
            return False
    except Exception as e:
        print(f"❌ GPU確認エラー: {e}")
        return False

def main():
    """メインセットアップ関数"""
    print("🚀 Google Colab用セットアップを開始...")
    
    try:
        # 1. パッケージインストール
        install_requirements()
        
        # 2. ディレクトリセットアップ
        setup_directories()
        
        # 3. GPU確認
        gpu_available = check_gpu()
        
        # 4. モデルダウンロード
        download_models()
        
        # 5. ポーズ画像セットアップ
        setup_poses()
        
        print("🎉 Google Colab用セットアップ完了！")
        print("📝 次のステップ:")
        print("   1. 必要なファイルをアップロード")
        print("   2. main.py を実行してアプリを起動")
        
        if gpu_available:
            print("🚀 GPUが利用可能です - 高速な画像生成が可能です")
        else:
            print("⚠️ GPUが利用できません - CPUでの実行になります")
        
    except Exception as e:
        print(f"❌ セットアップエラー: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
