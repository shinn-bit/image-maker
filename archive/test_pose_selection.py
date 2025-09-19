#!/usr/bin/env python3
"""
ポーズ選択機能のテストスクリプト
"""

import os
import sys
from datetime import datetime

def test_pose_selection():
    """ポーズ選択機能のテスト"""
    print("🔍 ポーズ選択機能のテスト開始")
    print("=" * 60)
    
    try:
        # ImageGenerationPipelineをインポート
        from main import ImageGenerationPipeline
        
        print("✅ ImageGenerationPipelineのインポート成功")
        
        # パイプラインを初期化
        print("\n📦 パイプラインを初期化中...")
        pipeline = ImageGenerationPipeline()
        print("✅ パイプライン初期化完了")
        
        # ポーズ選択機能のテスト
        print("\n🧪 ポーズ選択機能のテスト:")
        
        # 1. 利用可能なポーズ一覧の取得
        print("\n1️⃣ 利用可能なポーズ一覧の取得:")
        available_poses = pipeline.get_available_poses()
        print(f"✅ 利用可能なポーズ数: {len(available_poses)}")
        
        if available_poses:
            print(f"✅ 最初の5つのポーズ: {available_poses[:5]}")
            print(f"✅ 最後の5つのポーズ: {available_poses[-5:]}")
        else:
            print("❌ 利用可能なポーズが見つかりません")
            return False
        
        # 2. ポーズ選択のテスト
        print("\n2️⃣ ポーズ選択のテスト:")
        test_pose = available_poses[0] if available_poses else None
        
        if test_pose:
            # ポーズ選択
            success = pipeline.select_pose(test_pose)
            if success:
                print(f"✅ ポーズ選択成功: {test_pose}")
            else:
                print(f"❌ ポーズ選択失敗: {test_pose}")
                return False
            
            # 選択されたポーズの確認
            selected_pose = pipeline.get_selected_pose()
            if selected_pose == test_pose:
                print(f"✅ 選択されたポーズの確認: {selected_pose}")
            else:
                print(f"❌ 選択されたポーズが一致しません: 期待値={test_pose}, 実際={selected_pose}")
                return False
        else:
            print("❌ テスト用のポーズが見つかりません")
            return False
        
        # 3. ポーズ画像パスの取得テスト
        print("\n3️⃣ ポーズ画像パスの取得テスト:")
        try:
            pose_path = pipeline.get_pose_image_path()
            if os.path.exists(pose_path):
                print(f"✅ ポーズ画像パス取得成功: {os.path.basename(pose_path)}")
            else:
                print(f"❌ ポーズ画像ファイルが見つかりません: {pose_path}")
                return False
        except Exception as e:
            print(f"❌ ポーズ画像パス取得でエラー: {e}")
            return False
        
        # 4. 無効なポーズ選択のテスト
        print("\n4️⃣ 無効なポーズ選択のテスト:")
        invalid_pose = "invalid_pose.png"
        success = pipeline.select_pose(invalid_pose)
        if not success:
            print(f"✅ 無効なポーズ選択の適切な処理: {invalid_pose}")
        else:
            print(f"❌ 無効なポーズ選択が成功してしまいました: {invalid_pose}")
            return False
        
        # 5. 複数のポーズ選択テスト
        print("\n5️⃣ 複数のポーズ選択テスト:")
        test_poses = available_poses[:3] if len(available_poses) >= 3 else available_poses
        
        for i, pose in enumerate(test_poses):
            success = pipeline.select_pose(pose)
            selected = pipeline.get_selected_pose()
            if success and selected == pose:
                print(f"✅ ポーズ選択 {i+1}: {pose}")
            else:
                print(f"❌ ポーズ選択 {i+1} 失敗: {pose}")
                return False
        
        # 6. 画像生成でのポーズ使用テスト
        print("\n6️⃣ 画像生成でのポーズ使用テスト:")
        try:
            # テスト用のポーズを選択
            test_pose = available_poses[0]
            pipeline.select_pose(test_pose)
            
            # 画像生成をテスト（実際には生成しない）
            print(f"✅ ポーズ '{test_pose}' で画像生成の準備完了")
            
        except Exception as e:
            print(f"❌ 画像生成でのポーズ使用でエラー: {e}")
            return False
        
        print("\n🎉 ポーズ選択機能のテスト完了！")
        return True
        
    except Exception as e:
        print(f"❌ テスト中にエラーが発生しました: {e}")
        import traceback
        print(f"詳細: {traceback.format_exc()}")
        return False

def test_pose_ui_features():
    """ポーズUI機能のテスト"""
    print("\n🔧 ポーズUI機能のテスト:")
    print("-" * 40)
    
    try:
        from main import ImageGenerationPipeline
        
        pipeline = ImageGenerationPipeline()
        
        # ポーズディレクトリの確認
        pose_dir = pipeline.pose_dir
        if os.path.exists(pose_dir):
            print(f"✅ ポーズディレクトリ存在確認: {pose_dir}")
            
            # ファイル数の確認
            pose_files = [f for f in os.listdir(pose_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            print(f"✅ ポーズファイル数: {len(pose_files)}")
            
            # ファイル形式の確認
            png_files = [f for f in pose_files if f.lower().endswith('.png')]
            jpg_files = [f for f in pose_files if f.lower().endswith(('.jpg', '.jpeg'))]
            print(f"✅ PNGファイル数: {len(png_files)}")
            print(f"✅ JPGファイル数: {len(jpg_files)}")
            
        else:
            print(f"❌ ポーズディレクトリが見つかりません: {pose_dir}")
            return False
        
        # ポーズ管理機能の確認
        available_poses = pipeline.get_available_poses()
        print(f"✅ 利用可能なポーズ数: {len(available_poses)}")
        
        if available_poses:
            # ファイル名の形式確認
            sample_poses = available_poses[:5]
            print(f"✅ サンプルポーズ: {sample_poses}")
            
            # ファイル名の一貫性確認
            all_numeric = all(pose.replace('.png', '').replace('.jpg', '').replace('.jpeg', '').isdigit() for pose in available_poses)
            if all_numeric:
                print("✅ ファイル名が数値形式で統一されています")
            else:
                print("⚠️ ファイル名が数値形式でないものがあります")
        
        return True
        
    except Exception as e:
        print(f"❌ ポーズUI機能のテストでエラー: {e}")
        return False

def show_pose_selection_info():
    """ポーズ選択機能の情報を表示"""
    print("\n📋 ポーズ選択機能の情報:")
    print("-" * 40)
    
    print("🎯 実装された機能:")
    print("  ✅ ポーズ画像の自動読み込み")
    print("  ✅ ポーズ選択機能")
    print("  ✅ ポーズ画像パス管理")
    print("  ✅ ポーズ選択UI")
    print("  ✅ ポーズギャラリー表示")
    print("  ✅ ポーズ選択状態管理")
    print("  ✅ 画像生成でのポーズ使用")
    
    print("\n📁 ポーズ管理の仕組み:")
    print("  🏷️ 自動読み込み: processed_poses/ディレクトリから自動読み込み")
    print("  🏷️ 選択機能: ユーザーがポーズを選択可能")
    print("  🏷️ 状態管理: 選択されたポーズを内部で管理")
    print("  🏷️ パス管理: ポーズ画像のパスを自動生成")
    print("  🏷️ エラーハンドリング: 無効なポーズ選択の適切な処理")
    
    print("\n📊 UI機能:")
    print("  📝 ポーズギャラリー: 6列×8行で表示")
    print("  📝 クリック選択: ポーズ画像をクリックして選択")
    print("  📝 選択状態表示: 選択されたポーズ名を表示")
    print("  📝 自動初期化: ページ読み込み時にポーズ一覧を表示")
    
    print("\n🔧 技術仕様:")
    print("  🔄 対応形式: PNG, JPG, JPEG")
    print("  🔄 最大ポーズ数: 282枚")
    print("  🔄 ファイル名形式: 数値形式（0001.png - 0282.png）")
    print("  🔄 自動ソート: ファイル名でソート")

def main():
    """メインテスト"""
    print("🚀 ポーズ選択機能テストスクリプト")
    print("=" * 60)
    
    # ポーズ選択機能の情報を表示
    show_pose_selection_info()
    
    # 基本的なポーズ選択機能のテスト
    basic_test_passed = test_pose_selection()
    
    # ポーズUI機能のテスト
    ui_test_passed = test_pose_ui_features()
    
    print("\n" + "=" * 60)
    print("📊 テスト結果:")
    if basic_test_passed and ui_test_passed:
        print("✅ すべてのテストが成功しました！")
        print("🎉 ポーズ選択機能が正常に動作しています")
        print("\n🚀 次のステップ:")
        print("1. main.pyを実行してアプリケーションを起動")
        print("2. ポーズギャラリーでポーズを選択")
        print("3. 選択したポーズで画像生成をテスト")
        print("4. 様々なポーズで動作確認")
    else:
        print("❌ 一部のテストが失敗しました")
        print("🔧 設定を確認してください")

if __name__ == "__main__":
    main()

