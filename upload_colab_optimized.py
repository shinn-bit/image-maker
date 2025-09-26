"""
Colab最適化版をアップロード用にパッケージ化するスクリプト
"""
import os
import shutil
import zipfile
from pathlib import Path

def create_colab_package():
    """Colab用パッケージを作成"""
    print("📦 Colab最適化版パッケージを作成中...")
    
    # パッケージディレクトリ
    package_dir = "colab_package_optimized"
    
    # 既存のパッケージを削除
    if os.path.exists(package_dir):
        try:
            shutil.rmtree(package_dir)
            print(f"✅ 既存のパッケージを削除: {package_dir}")
        except Exception as e:
            print(f"⚠️ パッケージ削除でエラー: {e}")
    
    # パッケージディレクトリを作成
    os.makedirs(package_dir, exist_ok=True)
    
    # コピーするファイルとディレクトリ
    items_to_copy = [
        ("colab_optimized/main.py", "main.py"),
        ("colab_optimized/image_pipeline.py", "image_pipeline.py"),
        ("colab_optimized/ui_components.py", "ui_components.py"),
        ("colab_optimized/lora_manager.py", "lora_manager.py"),
        ("colab_optimized/setup_colab.py", "setup_colab.py"),
        ("colab_optimized/requirements.txt", "requirements.txt"),
        ("colab_optimized/README.md", "README.md"),
        ("colab_optimized/colab_notebook.ipynb", "colab_notebook.ipynb"),
        ("colab_optimized/static", "static"),
        ("colab_optimized/templates", "templates"),
        ("lora", "lora"),
        ("processed_poses", "processed_poses"),
        ("selected_poses", "selected_poses"),
        ("pose_references", "pose_references"),
        ("logs", "logs"),
        ("lora_references", "lora_references")
    ]
    
    # ファイルとディレクトリをコピー
    for src, dst in items_to_copy:
        try:
            if os.path.exists(src):
                dst_path = os.path.join(package_dir, dst)
                if os.path.isdir(src):
                    shutil.copytree(src, dst_path)
                    print(f"✅ ディレクトリをコピー: {src} -> {dst}")
                else:
                    shutil.copy2(src, dst_path)
                    print(f"✅ ファイルをコピー: {src} -> {dst}")
            else:
                print(f"⚠️ ファイルが見つかりません: {src}")
        except Exception as e:
            print(f"❌ コピーエラー {src}: {e}")
    
    # パッケージの内容を確認
    print(f"\n📁 パッケージ内容確認:")
    for root, dirs, files in os.walk(package_dir):
        level = root.replace(package_dir, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 2 * (level + 1)
        for file in files:
            print(f"{subindent}{file}")
    
    return package_dir

def create_zip_package(package_dir):
    """ZIPパッケージを作成"""
    print(f"\n🗜️ ZIPパッケージを作成中: {package_dir}.zip")
    
    zip_filename = f"{package_dir}.zip"
    
    # 既存のZIPファイルを削除
    if os.path.exists(zip_filename):
        try:
            os.remove(zip_filename)
            print(f"✅ 既存のZIPファイルを削除: {zip_filename}")
        except Exception as e:
            print(f"⚠️ ZIPファイル削除でエラー: {e}")
    
    # ZIPファイルを作成
    try:
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(package_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, package_dir)
                    zipf.write(file_path, arcname)
                    print(f"📦 ZIPに追加: {arcname}")
        
        # ZIPファイルサイズを確認
        zip_size = os.path.getsize(zip_filename) / (1024 * 1024)  # MB
        print(f"✅ ZIPパッケージ作成完了: {zip_filename} ({zip_size:.1f}MB)")
        
        return zip_filename
        
    except Exception as e:
        print(f"❌ ZIP作成エラー: {e}")
        return None

def main():
    """メイン関数"""
    print("🚀 Colab最適化版パッケージ作成を開始...")
    
    try:
        # 1. パッケージディレクトリを作成
        package_dir = create_colab_package()
        
        # 2. ZIPパッケージを作成
        zip_filename = create_zip_package(package_dir)
        
        if zip_filename:
            print(f"\n🎉 パッケージ作成完了!")
            print(f"📁 パッケージディレクトリ: {package_dir}")
            print(f"🗜️ ZIPファイル: {zip_filename}")
            print(f"\n📝 次のステップ:")
            print(f"1. {zip_filename} をGoogle Colabにアップロード")
            print(f"2. ColabでZIPファイルを解凍")
            print(f"3. colab_notebook.ipynb を実行")
        else:
            print("❌ パッケージ作成に失敗しました")
            
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
