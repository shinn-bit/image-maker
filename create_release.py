#!/usr/bin/env python3
"""
GitHubリリース用のパッケージ作成スクリプト
"""
import os
import sys
import subprocess
import zipfile
from pathlib import Path

def create_release_package():
    """リリース用パッケージを作成"""
    print("🚀 GitHubリリース用パッケージを作成中...")
    
    # 1. Colabパッケージを作成
    print("📦 Colabパッケージを作成中...")
    result = subprocess.run([sys.executable, "upload_colab_optimized.py"], 
                          capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ パッケージ作成エラー: {result.stderr}")
        return False
    
    print("✅ Colabパッケージ作成完了")
    
    # 2. リリース用ディレクトリを作成
    release_dir = "release"
    if os.path.exists(release_dir):
        import shutil
        shutil.rmtree(release_dir)
    
    os.makedirs(release_dir, exist_ok=True)
    
    # 3. 必要なファイルをコピー
    files_to_copy = [
        "README.md",
        "SETUP_GUIDE.md",
        "LICENSE",
        "CONTRIBUTING.md",
        "colab_package_optimized.zip",
        "AI_Image_Generator_Colab.ipynb"
    ]
    
    for file in files_to_copy:
        if os.path.exists(file):
            import shutil
            shutil.copy2(file, release_dir)
            print(f"✅ コピー完了: {file}")
        else:
            print(f"⚠️ ファイルが見つかりません: {file}")
    
    # 4. リリース用ZIPを作成
    release_zip = "ai-image-generator-release.zip"
    if os.path.exists(release_zip):
        os.remove(release_zip)
    
    print(f"🗜️ リリース用ZIPを作成中: {release_zip}")
    
    with zipfile.ZipFile(release_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(release_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, release_dir)
                zipf.write(file_path, arcname)
                print(f"📦 ZIPに追加: {arcname}")
    
    # 5. ファイルサイズを確認
    zip_size = os.path.getsize(release_zip) / (1024 * 1024)  # MB
    print(f"✅ リリース用ZIP作成完了: {release_zip} ({zip_size:.1f}MB)")
    
    return True

def main():
    """メイン関数"""
    print("🎨 AI画像生成アプリ - GitHubリリース準備")
    print("=" * 50)
    
    try:
        success = create_release_package()
        
        if success:
            print("\n🎉 リリース準備完了!")
            print("\n📝 次のステップ:")
            print("1. GitHubでリポジトリを作成")
            print("2. ファイルをプッシュ")
            print("3. リリースを作成")
            print("4. ai-image-generator-release.zip をアップロード")
        else:
            print("\n❌ リリース準備に失敗しました")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
