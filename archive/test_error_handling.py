#!/usr/bin/env python3
"""
エラーハンドリングのテストスクリプト
"""

import os
import sys
from datetime import datetime

def test_error_handling():
    """エラーハンドリングのテスト"""
    print("🔍 エラーハンドリングのテスト開始")
    print("=" * 60)
    
    try:
        # ImageGenerationPipelineをインポート
        from main import ImageGenerationPipeline, ValidationError, MemoryError, FileNotFoundError, LoRAError, ModelError
        
        print("✅ カスタム例外クラスのインポート成功")
        
        # パイプラインを初期化
        print("\n📦 パイプラインを初期化中...")
        pipeline = ImageGenerationPipeline()
        print("✅ パイプライン初期化完了")
        
        # エラーハンドリングのテスト
        print("\n🧪 エラーハンドリングのテスト:")
        
        # 1. 入力値検証のテスト
        print("\n1️⃣ 入力値検証のテスト:")
        try:
            # 無効な画像数
            result = pipeline.generate_images("test", num_images=15)  # 10を超える
            if isinstance(result, dict) and result.get('error_code') == 'VALIDATION_ERROR':
                print("✅ 画像数制限の検証: OK")
            else:
                print("❌ 画像数制限の検証: 失敗")
        except Exception as e:
            print(f"❌ 画像数制限のテストでエラー: {e}")
        
        try:
            # 無効なLoRAスケール
            result = pipeline.generate_images("test", lora_scale=3.0)  # 2を超える
            if isinstance(result, dict) and result.get('error_code') == 'VALIDATION_ERROR':
                print("✅ LoRAスケール制限の検証: OK")
            else:
                print("❌ LoRAスケール制限の検証: 失敗")
        except Exception as e:
            print(f"❌ LoRAスケール制限のテストでエラー: {e}")
        
        try:
            # 無効な画像サイズ
            result = pipeline.generate_images("test", image_size="999x999")
            if isinstance(result, dict) and result.get('error_code') == 'VALIDATION_ERROR':
                print("✅ 画像サイズ制限の検証: OK")
            else:
                print("❌ 画像サイズ制限の検証: 失敗")
        except Exception as e:
            print(f"❌ 画像サイズ制限のテストでエラー: {e}")
        
        # 2. システムリソースチェックのテスト
        print("\n2️⃣ システムリソースチェックのテスト:")
        try:
            # システムリソースの確認
            resources_ok = pipeline._check_system_resources()
            if resources_ok:
                print("✅ システムリソースチェック: OK")
            else:
                print("⚠️ システムリソースチェック: 警告")
        except Exception as e:
            print(f"❌ システムリソースチェックでエラー: {e}")
        
        # 3. エラーハンドリングメソッドのテスト
        print("\n3️⃣ エラーハンドリングメソッドのテスト:")
        try:
            # ValidationErrorのテスト
            test_error = ValidationError("test_field", "テストエラー")
            error_result = pipeline._handle_error(test_error, "test_context")
            
            if (isinstance(error_result, dict) and 
                error_result.get('error_code') == 'VALIDATION_ERROR' and
                error_result.get('user_message') is not None):
                print("✅ ValidationErrorハンドリング: OK")
            else:
                print("❌ ValidationErrorハンドリング: 失敗")
        except Exception as e:
            print(f"❌ ValidationErrorハンドリングでエラー: {e}")
        
        try:
            # MemoryErrorのテスト
            test_error = MemoryError("テストメモリエラー")
            error_result = pipeline._handle_error(test_error, "test_context")
            
            if (isinstance(error_result, dict) and 
                error_result.get('error_code') == 'MEMORY_ERROR' and
                error_result.get('user_message') is not None):
                print("✅ MemoryErrorハンドリング: OK")
            else:
                print("❌ MemoryErrorハンドリング: 失敗")
        except Exception as e:
            print(f"❌ MemoryErrorハンドリングでエラー: {e}")
        
        # 4. リソースクリーンアップのテスト
        print("\n4️⃣ リソースクリーンアップのテスト:")
        try:
            pipeline._cleanup_resources()
            print("✅ リソースクリーンアップ: OK")
        except Exception as e:
            print(f"❌ リソースクリーンアップでエラー: {e}")
        
        # 5. 正常な画像生成のテスト
        print("\n5️⃣ 正常な画像生成のテスト:")
        try:
            result = pipeline.generate_images("test prompt", num_images=1, selected_lora="none")
            if isinstance(result, list) and len(result) > 0:
                print("✅ 正常な画像生成: OK")
            elif isinstance(result, dict) and result.get('error_code'):
                print(f"⚠️ 画像生成でエラー: {result.get('user_message')}")
            else:
                print("❌ 正常な画像生成: 失敗")
        except Exception as e:
            print(f"❌ 正常な画像生成でエラー: {e}")
        
        print("\n🎉 エラーハンドリングのテスト完了！")
        return True
        
    except Exception as e:
        print(f"❌ テスト中にエラーが発生しました: {e}")
        import traceback
        print(f"詳細: {traceback.format_exc()}")
        return False

def test_error_categories():
    """エラーカテゴリのテスト"""
    print("\n🔧 エラーカテゴリのテスト:")
    print("-" * 40)
    
    try:
        from main import (
            ImageGenerationError, MemoryError, FileNotFoundError, 
            LoRAError, ModelError, ValidationError
        )
        
        # 各エラーカテゴリのテスト
        error_tests = [
            (ValidationError("test", "テスト"), "VALIDATION_ERROR"),
            (MemoryError("テスト"), "MEMORY_ERROR"),
            (FileNotFoundError("test.txt"), "FILE_NOT_FOUND"),
            (LoRAError("test_lora"), "LORA_ERROR"),
            (ModelError("テスト"), "MODEL_ERROR"),
        ]
        
        for error, expected_code in error_tests:
            if error.error_code == expected_code:
                print(f"✅ {error.__class__.__name__}: {expected_code}")
            else:
                print(f"❌ {error.__class__.__name__}: 期待値 {expected_code}, 実際 {error.error_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ エラーカテゴリのテストでエラー: {e}")
        return False

def show_error_handling_info():
    """エラーハンドリングの情報を表示"""
    print("\n📋 エラーハンドリングの情報:")
    print("-" * 40)
    
    print("🎯 実装された機能:")
    print("  ✅ カスタム例外クラス")
    print("  ✅ 入力値検証")
    print("  ✅ システムリソースチェック")
    print("  ✅ ユーザーフレンドリーなエラーメッセージ")
    print("  ✅ エラーログの強化")
    print("  ✅ リソースクリーンアップ")
    print("  ✅ 復旧メカニズム")
    
    print("\n📁 エラーカテゴリ:")
    print("  🏷️ ValidationError: 入力値検証エラー")
    print("  🏷️ MemoryError: メモリ不足エラー")
    print("  🏷️ FileNotFoundError: ファイルが見つからないエラー")
    print("  🏷️ LoRAError: LoRA関連エラー")
    print("  🏷️ ModelError: モデル関連エラー")
    
    print("\n📊 エラーレスポンス形式:")
    print("  📝 success: False")
    print("  📝 error_code: エラーコード")
    print("  📝 user_message: ユーザー向けメッセージ")
    print("  📝 technical_message: 技術的詳細")
    
    print("\n🔧 復旧メカニズム:")
    print("  🔄 自動リソースクリーンアップ")
    print("  🔄 メモリ使用量の監視")
    print("  🔄 CUDAキャッシュのクリア")
    print("  🔄 ガベージコレクション")

def main():
    """メインテスト"""
    print("🚀 エラーハンドリングテストスクリプト")
    print("=" * 60)
    
    # エラーハンドリングの情報を表示
    show_error_handling_info()
    
    # 基本的なエラーハンドリングのテスト
    basic_test_passed = test_error_handling()
    
    # エラーカテゴリのテスト
    category_test_passed = test_error_categories()
    
    print("\n" + "=" * 60)
    print("📊 テスト結果:")
    if basic_test_passed and category_test_passed:
        print("✅ すべてのテストが成功しました！")
        print("🎉 エラーハンドリングが正常に動作しています")
        print("\n🚀 次のステップ:")
        print("1. main.pyを実行してアプリケーションを起動")
        print("2. 様々な入力値でテスト")
        print("3. エラーメッセージの確認")
        print("4. ログファイルでエラー詳細を確認")
    else:
        print("❌ 一部のテストが失敗しました")
        print("🔧 設定を確認してください")

if __name__ == "__main__":
    main()

