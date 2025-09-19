import subprocess
import sys
import os

def install_dependencies():
    """必要な依存関係をインストール"""
    
    # 基本依存関係
    basic_deps = [
        "torch",
        "diffusers", 
        "transformers",
        "accelerate",
        "gradio",
        "Pillow",
        "requests",
        "fastapi",
        "uvicorn",
        "pydantic"
    ]
    
    print("📦 依存関係をインストールしています...")
    
    for dep in basic_deps:
        try:
            print(f"インストール中: {dep}")
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
        except subprocess.CalledProcessError as e:
            print(f"❌ {dep}のインストールに失敗: {e}")
    
    print("✅ 依存関係のインストールが完了しました！")

if __name__ == "__main__":
    install_dependencies() 