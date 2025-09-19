#!/usr/bin/env python3
"""
Google Colab Pro用の最適化されたファイル構造セットアップ
"""

import os
import shutil
from pathlib import Path

def setup_colab_structure():
    """Colab用の最適化されたファイル構造を作成"""
    print("🏗️ Google Colab Pro用ファイル構造セットアップ")
    print("=" * 60)
    
    # 基本ディレクトリ構造
    directories = {
        "content": "/content",
        "app": "/content/image_maker",
        "lora": "/content/image_maker/lora",
        "poses": "/content/image_maker/processed_poses", 
        "logs": "/content/image_maker/logs",
        "models": "/content/image_maker/models",
        "cache": "/content/image_maker/cache",
        "output": "/content/image_maker/output",
        "temp": "/content/image_maker/temp"
    }
    
    print("📁 ディレクトリ構造の作成:")
    for name, path in directories.items():
        print(f"  📂 {name}: {path}")
    
    return directories

def create_colab_main():
    """Colab用の最適化されたmain.pyを作成"""
    print("\n📝 Colab用main.pyの作成:")
    
    colab_main_content = '''#!/usr/bin/env python3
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
        print("\\n📦 パイプラインを初期化中...")
        from main import ImageGenerationPipeline, create_ui
        
        pipeline = ImageGenerationPipeline()
        print("✅ パイプライン初期化完了")
        
        # UI作成
        print("\\n🖥️ UIを作成中...")
        demo = create_ui(pipeline)
        print("✅ UI作成完了")
        
        # アプリケーション起動
        print("\\n🚀 アプリケーションを起動中...")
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
'''
    
    with open("colab_main_optimized.py", "w", encoding="utf-8") as f:
        f.write(colab_main_content)
    
    print("✅ colab_main_optimized.py作成完了")

def create_colab_notebook_optimized():
    """最適化されたColab用ノートブックを作成"""
    print("\n📓 最適化されたColab用ノートブックの作成:")
    
    notebook_content = '''{
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {
    "id": "header"
   },
   "source": [
    "# 🎨 キャラクター画像生成AI (Colab Pro最適化版)\\n",
    "\\n",
    "## 概要\\n",
    "- Stable Diffusion + LoRA + ControlNet\\n",
    "- ポーズ選択機能 (282枚)\\n",
    "- 4種類のLoRAスタイル\\n",
    "- GPU最適化\\n",
    "\\n",
    "## 最適化されたファイル構造\\n",
    "```\\n",
    "/content/image_maker/\\n",
    "├── main.py                    # メインアプリケーション\\n",
    "├── lora_manager.py           # LoRA管理\\n",
    "├── lora/                     # LoRAファイル\\n",
    "├── processed_poses/          # ポーズ画像\\n",
    "├── models/                   # モデルキャッシュ\\n",
    "├── logs/                     # ログファイル\\n",
    "└── output/                   # 生成画像\\n",
    "```"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {
    "id": "setup"
   },
   "outputs": [],
   "source": [
    "# 1. 環境セットアップ\\n",
    "!pip install -q -r requirements_colab.txt\\n",
    "print('✅ 依存関係インストール完了')"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {
    "id": "upload"
   },
   "outputs": [],
   "source": [
    "# 2. ファイルアップロード\\n",
    "from google.colab import files\\n",
    "import zipfile\\n",
    "import os\\n",
    "\\n",
    "print('📁 image_maker_colab.zip をアップロードしてください')\\n",
    "uploaded = files.upload()\\n",
    "\\n",
    "# ZIPファイルを展開\\n",
    "for filename in uploaded.keys():\\n",
    "    if filename.endswith('.zip'):\\n",
    "        with zipfile.ZipFile(filename, 'r') as zip_ref:\\n",
    "            zip_ref.extractall('/content/')\\n",
    "        print(f'✅ {filename} を展開しました')\\n",
    "        break"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {
    "id": "structure"
   },
   "outputs": [],
   "source": [
    "# 3. ファイル構造の最適化\\n",
    "import os\\n",
    "import shutil\\n",
    "\\n",
    "# 作業ディレクトリの設定\\n",
    "os.chdir('/content/image_maker')\\n",
    "\\n",
    "# 必要なディレクトリの作成\\n",
    "directories = ['models', 'cache', 'output', 'temp']\\n",
    "for directory in directories:\\n",
    "    os.makedirs(directory, exist_ok=True)\\n",
    "    print(f'✅ ディレクトリ作成: {directory}')\\n",
    "\\n",
    "print('\\n📁 ファイル構造確認:')\\n",
    "!ls -la"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {
    "id": "verify"
   },
   "outputs": [],
   "source": [
    "# 4. ファイル確認\\n",
    "required_files = [\\n",
    "    'main.py',\\n",
    "    'lora_manager.py',\\n",
    "    'lora/',\\n",
    "    'processed_poses/'\\n",
    "]\\n",
    "\\n",
    "print('📋 ファイル確認:')\\n",
    "for file in required_files:\\n",
    "    if os.path.exists(file):\\n",
    "        print(f'✅ {file}')\\n",
    "    else:\\n",
    "        print(f'❌ {file} が見つかりません')"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {
    "id": "gpu_check"
   },
   "outputs": [],
   "source": [
    "# 5. GPU確認\\n",
    "import torch\\n",
    "\\n",
    "if torch.cuda.is_available():\\n",
    "    print(f'✅ GPU: {torch.cuda.get_device_name(0)}')\\n",
    "    print(f'✅ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB')\\n",
    "    \\n",
    "    # GPU最適化設定\\n",
    "    torch.backends.cudnn.benchmark = True\\n",
    "    torch.backends.cuda.matmul.allow_tf32 = True\\n",
    "    print('✅ GPU最適化設定完了')\\n",
    "else:\\n",
    "    print('❌ GPUが利用できません')\\n",
    "    print('⚠️ ランタイム > ランタイムのタイプを変更 > GPU を選択してください')"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {
    "id": "run_app"
   },
   "outputs": [],
   "source": [
    "# 6. アプリケーション実行\\n",
    "!python colab_main_optimized.py"
   ]
  }
 ],
 "metadata": {
  "colab": {
   "provenance": []
  },
  "kernelspec": {
   "display_name": "Python 3",
   "name": "python3"
  },
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 0
}'''
    
    with open("image_maker_colab_optimized.ipynb", "w", encoding="utf-8") as f:
        f.write(notebook_content)
    
    print("✅ 最適化されたColab用ノートブック作成完了")

def show_file_structure_guide():
    """ファイル構造ガイドを表示"""
    print("\n📋 最適化されたファイル構造ガイド:")
    print("=" * 60)
    
    print("\n🏗️ ディレクトリ構造:")
    print("""
/content/
├── 📁 image_maker/                    # メインディレクトリ
│   ├── 📄 main.py                     # メインアプリケーション
│   ├── 📄 lora_manager.py             # LoRA管理
│   ├── 📄 background_remover.py       # 背景除去
│   ├── 📄 colab_main_optimized.py     # Colab用エントリーポイント
│   ├── 📄 requirements_colab.txt      # 依存関係
│   ├── 📁 lora/                       # LoRAファイル (4種類)
│   │   ├── vector_illustration_lora-15.safetensors
│   │   ├── ink_lineart_lora-12.safetensors
│   │   ├── pastel_illustration_lora-15.safetensors
│   │   └── clay_3d_lora-18.safetensors
│   ├── 📁 processed_poses/            # ポーズ画像 (282枚)
│   │   ├── 0001.png
│   │   ├── 0002.png
│   │   └── ... (282枚)
│   ├── 📁 models/                     # モデルキャッシュ
│   │   ├── runwayml--stable-diffusion-v1-5/
│   │   ├── lllyasviel--sd-controlnet-openpose/
│   │   └── h94--IP-Adapter/
│   ├── 📁 logs/                       # ログファイル
│   │   └── app_*.log
│   ├── 📁 cache/                      # 一時キャッシュ
│   ├── 📁 output/                     # 生成画像
│   └── 📁 temp/                       # 一時ファイル
├── 📄 image_maker_colab_optimized.ipynb  # Colabノートブック
└── 📄 image_maker_colab.zip              # アップロードパッケージ
    """)
    
    print("\n🎯 最適化のポイント:")
    print("  ✅ 階層化されたディレクトリ構造")
    print("  ✅ モデルキャッシュの分離")
    print("  ✅ ログファイルの管理")
    print("  ✅ 一時ファイルの分離")
    print("  ✅ 生成画像の保存場所")
    
    print("\n💾 ストレージ使用量:")
    print("  📦 アプリケーションファイル: ~75MB")
    print("  🤖 モデルファイル: ~15-20GB (初回ダウンロード)")
    print("  📸 生成画像: 可変")
    print("  📝 ログファイル: ~10-50MB")

def main():
    """メイン関数"""
    print("🏗️ Google Colab Pro用ファイル構造セットアップ")
    print("=" * 60)
    
    # ディレクトリ構造の設定
    setup_colab_structure()
    
    # Colab用main.pyの作成
    create_colab_main()
    
    # 最適化されたノートブックの作成
    create_colab_notebook_optimized()
    
    # ファイル構造ガイドの表示
    show_file_structure_guide()
    
    print("\n" + "=" * 60)
    print("🎉 最適化されたファイル構造セットアップ完了！")
    print("\n📦 作成されたファイル:")
    print("  📄 colab_main_optimized.py")
    print("  📓 image_maker_colab_optimized.ipynb")
    print("\n🚀 次のステップ:")
    print("  1. 最適化されたファイル構造でColab環境をセットアップ")
    print("  2. ノートブックを実行してアプリケーションを起動")
    print("  3. 最適化されたパフォーマンスを確認")

if __name__ == "__main__":
    main()
