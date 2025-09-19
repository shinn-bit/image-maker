#!/usr/bin/env python3
"""
Google Colab用ファイルアップロードスクリプト
"""

import os
import zipfile
import shutil
from pathlib import Path

def create_upload_package():
    """Colab用のアップロードパッケージを作成"""
    print("📦 Colab用アップロードパッケージを作成中...")
    print("=" * 60)
    
    # アップロード対象ファイル
    essential_files = [
        "main.py",
        "lora_manager.py", 
        "background_remover.py",
        "requirements_colab.txt",
        "colab_setup.py"
    ]
    
    # アップロード対象ディレクトリ
    essential_dirs = [
        "lora/",
        "processed_poses/",
        "logs/"
    ]
    
    # 除外ファイル
    exclude_files = [
        "__pycache__/",
        "*.pyc",
        "*.log",
        "test_*.py",
        "debug_*.png",
        "test_*.png",
        "dataset_cache/",
        "data_set/",
        "input_images/",
        "models/",
        "ip_adapter/",
        "posesBundleAIOCollection_v10/",
        "multi_env_start.bat",
        "start_services.py",
        "install_dependencies.py"
    ]
    
    # パッケージディレクトリを作成
    package_dir = "colab_package"
    if os.path.exists(package_dir):
        # Windows対応の強制削除
        import time
        try:
            shutil.rmtree(package_dir)
        except (PermissionError, OSError):
            # 権限エラーの場合は手動削除を指示
            print(f"⚠️ 既存のパッケージディレクトリを手動で削除してください: {package_dir}")
            print("手動削除後、再度実行してください")
            return None
    os.makedirs(package_dir)
    
    print("📁 パッケージディレクトリ作成完了")
    
    # ファイルをコピー
    print("\n📋 ファイルをコピー中...")
    for file in essential_files:
        if os.path.exists(file):
            shutil.copy2(file, package_dir)
            print(f"✅ コピー完了: {file}")
        else:
            print(f"⚠️ ファイルが見つかりません: {file}")
    
    # ディレクトリをコピー
    print("\n📁 ディレクトリをコピー中...")
    for dir_name in essential_dirs:
        if os.path.exists(dir_name):
            dest_dir = os.path.join(package_dir, dir_name.rstrip('/'))
            shutil.copytree(dir_name, dest_dir)
            print(f"✅ ディレクトリコピー完了: {dir_name}")
        else:
            print(f"⚠️ ディレクトリが見つかりません: {dir_name}")
    
    # ZIPファイルを作成
    print("\n🗜️ ZIPファイルを作成中...")
    zip_filename = "image_maker_colab.zip"
    if os.path.exists(zip_filename):
        os.remove(zip_filename)
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(package_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arc_path = os.path.relpath(file_path, package_dir)
                zipf.write(file_path, arc_path)
    
    # パッケージディレクトリを削除（Windows対応）
    try:
        shutil.rmtree(package_dir)
    except PermissionError:
        # Windowsで権限エラーが発生した場合の対処
        import time
        time.sleep(1)
        try:
            shutil.rmtree(package_dir)
        except:
            print(f"⚠️ パッケージディレクトリの削除に失敗しました: {package_dir}")
            print("手動で削除してください")
    
    # ファイルサイズを確認
    file_size = os.path.getsize(zip_filename) / (1024 * 1024)  # MB
    print(f"✅ ZIPファイル作成完了: {zip_filename}")
    print(f"📊 ファイルサイズ: {file_size:.1f} MB")
    
    return zip_filename

def create_colab_notebook():
    """Colab用のノートブックを作成"""
    print("\n📓 Colab用ノートブックを作成中...")
    
    notebook_content = '''{
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {
    "id": "header"
   },
   "source": [
    "# 🎨 キャラクター画像生成AI (Colab Pro版)\\n",
    "\\n",
    "## 概要\\n",
    "- Stable Diffusion + LoRA + ControlNet\\n",
    "- ポーズ選択機能\\n",
    "- 4種類のLoRAスタイル\\n",
    "- GPU最適化\\n",
    "\\n",
    "## 必要なファイル\\n",
    "1. `image_maker_colab.zip` をアップロード\\n",
    "2. 以下のセルを順番に実行"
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
    "            zip_ref.extractall('.')\\n",
    "        print(f'✅ {filename} を展開しました')\\n",
    "        break"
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
    "# 3. ファイル確認\\n",
    "import os\\n",
    "\\n",
    "required_files = [\\n",
    "    'main.py',\\n",
    "    'lora_manager.py',\\n",
    "    'colab_main.py',\\n",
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
    "# 4. GPU確認\\n",
    "import torch\\n",
    "\\n",
    "if torch.cuda.is_available():\\n",
    "    print(f'✅ GPU: {torch.cuda.get_device_name(0)}')\\n",
    "    print(f'✅ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB')\\n",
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
    "# 5. アプリケーション実行\\n",
    "!python colab_main.py"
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
    
    with open("image_maker_colab.ipynb", "w", encoding="utf-8") as f:
        f.write(notebook_content)
    
    print("✅ Colab用ノートブック作成完了: image_maker_colab.ipynb")

def show_upload_instructions():
    """アップロード手順を表示"""
    print("\n📋 アップロード手順:")
    print("=" * 60)
    
    print("\n1️⃣ ファイル準備:")
    print("  📦 image_maker_colab.zip")
    print("  📓 image_maker_colab.ipynb")
    
    print("\n2️⃣ Google Colabでの手順:")
    print("  🌐 https://colab.research.google.com/ にアクセス")
    print("  📁 ノートブックをアップロード: image_maker_colab.ipynb")
    print("  ⚙️ ランタイム > ランタイムのタイプを変更 > GPU を選択")
    print("  ▶️ セルを順番に実行")
    
    print("\n3️⃣ アップロードファイル:")
    print("  📤 image_maker_colab.zip をアップロード")
    print("  📁 自動的に展開されます")
    
    print("\n4️⃣ 実行確認:")
    print("  ✅ 依存関係のインストール")
    print("  ✅ ファイルの展開")
    print("  ✅ GPU環境の確認")
    print("  ✅ アプリケーションの起動")
    
    print("\n5️⃣ アクセス:")
    print("  🔗 外部アクセスURLが表示されます")
    print("  📱 スマートフォンからもアクセス可能")

def main():
    """メイン関数"""
    print("🚀 Google Colab用ファイル準備")
    print("=" * 60)
    
    # アップロードパッケージ作成
    zip_filename = create_upload_package()
    
    # Colab用ノートブック作成
    create_colab_notebook()
    
    # アップロード手順表示
    show_upload_instructions()
    
    print("\n" + "=" * 60)
    print("🎉 ファイル準備完了！")
    print(f"\n📦 作成されたファイル:")
    print(f"  📁 {zip_filename}")
    print(f"  📓 image_maker_colab.ipynb")
    print(f"\n🚀 次のステップ:")
    print(f"  1. {zip_filename} と image_maker_colab.ipynb をGoogle Colabにアップロード")
    print(f"  2. ノートブックを開いてセルを順番に実行")
    print(f"  3. GPU環境でアプリケーションを起動")

if __name__ == "__main__":
    main()
