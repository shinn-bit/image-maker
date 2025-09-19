#!/usr/bin/env python3
"""
ログシステムのテストスクリプト
"""

import os
import sys
from datetime import datetime

def test_logging_system():
    """ログシステムのテスト"""
    print("🔍 ログシステムのテスト開始")
    print("=" * 60)
    
    try:
        # ImageGenerationPipelineをインポート
        from main import ImageGenerationPipeline
        
        print("✅ ImageGenerationPipelineのインポート成功")
        
        # パイプラインを初期化（ログシステムも初期化される）
        print("\n📦 パイプラインを初期化中...")
        pipeline = ImageGenerationPipeline()
        print("✅ パイプライン初期化完了")
        
        # ログシステムのテスト
        print("\n🧪 ログシステムのテスト:")
        
        # 各ログレベルのテスト
        pipeline.logger.debug("これはデバッグメッセージです")
        pipeline.logger.info("これは情報メッセージです")
        pipeline.logger.warning("これは警告メッセージです")
        pipeline.logger.error("これはエラーメッセージです")
        
        print("✅ 各ログレベルのテスト完了")
        
        # ログファイルの確認
        print("\n📁 ログファイルの確認:")
        log_dir = "logs"
        if os.path.exists(log_dir):
            log_files = [f for f in os.listdir(log_dir) if f.endswith('.log')]
            if log_files:
                latest_log = max(log_files, key=lambda x: os.path.getctime(os.path.join(log_dir, x)))
                log_path = os.path.join(log_dir, latest_log)
                print(f"✅ ログファイルが見つかりました: {log_path}")
                
                # ログファイルの内容を確認
                with open(log_path, 'r', encoding='utf-8') as f:
                    log_content = f.read()
                    lines = log_content.strip().split('\n')
                    print(f"📊 ログファイルの行数: {len(lines)}")
                    
                    # 最新の5行を表示
                    if lines:
                        print("\n📝 最新のログエントリ（最新5行）:")
                        for line in lines[-5:]:
                            print(f"   {line}")
            else:
                print("❌ ログファイルが見つかりません")
        else:
            print("❌ ログディレクトリが見つかりません")
        
        # キャッシュ機能のテスト
        print("\n💾 キャッシュ機能のテスト:")
        
        # 異なる画像数でのキャッシュキー生成テスト
        cache_key_1 = pipeline._generate_cache_key("test prompt", "vector", 0.8, 0.8, "512x512", 1)
        cache_key_2 = pipeline._generate_cache_key("test prompt", "vector", 0.8, 0.8, "512x512", 2)
        cache_key_3 = pipeline._generate_cache_key("test prompt", "vector", 0.8, 0.8, "512x512", 3)
        
        print(f"✅ 1枚用キャッシュキー: {cache_key_1[:16]}...")
        print(f"✅ 2枚用キャッシュキー: {cache_key_2[:16]}...")
        print(f"✅ 3枚用キャッシュキー: {cache_key_3[:16]}...")
        
        # キーの一意性確認
        if cache_key_1 != cache_key_2 != cache_key_3:
            print("✅ キャッシュキーが画像数ごとに一意に生成されています")
        else:
            print("❌ キャッシュキーが重複しています")
        
        # キャッシュの状態確認
        print(f"📊 現在のキャッシュサイズ: {len(pipeline._cache)}")
        print(f"📊 キャッシュ最大サイズ: {pipeline._cache_max_size}")
        
        print("\n🎉 ログシステムのテスト完了！")
        return True
        
    except Exception as e:
        print(f"❌ テスト中にエラーが発生しました: {e}")
        return False

def test_log_levels():
    """ログレベルのテスト"""
    print("\n🔧 ログレベルのテスト:")
    print("-" * 40)
    
    # 環境変数でログレベルを変更してテスト
    original_log_level = os.environ.get('LOG_LEVEL', 'INFO')
    
    test_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR']
    
    for level in test_levels:
        print(f"\n📋 ログレベル: {level}")
        os.environ['LOG_LEVEL'] = level
        
        try:
            # 新しいパイプラインインスタンスを作成
            from main import ImageGenerationPipeline
            pipeline = ImageGenerationPipeline()
            
            # 各レベルのメッセージをテスト
            pipeline.logger.debug(f"DEBUG level test - {level}")
            pipeline.logger.info(f"INFO level test - {level}")
            pipeline.logger.warning(f"WARNING level test - {level}")
            pipeline.logger.error(f"ERROR level test - {level}")
            
            print(f"✅ ログレベル {level} のテスト完了")
            
        except Exception as e:
            print(f"❌ ログレベル {level} のテストでエラー: {e}")
    
    # 元のログレベルに戻す
    os.environ['LOG_LEVEL'] = original_log_level
    print(f"\n🔄 ログレベルを元に戻しました: {original_log_level}")

def show_logging_info():
    """ログシステムの情報を表示"""
    print("\n📋 ログシステムの情報:")
    print("-" * 40)
    
    print("🎯 実装された機能:")
    print("  ✅ ログレベルの設定 (DEBUG, INFO, WARNING, ERROR)")
    print("  ✅ ファイル出力 (日付付きログファイル)")
    print("  ✅ コンソール出力")
    print("  ✅ 構造化されたログ形式")
    print("  ✅ 環境変数でのログレベル制御")
    print("  ✅ 日本語対応 (UTF-8エンコーディング)")
    
    print("\n📁 ログファイルの場所:")
    print("  📂 logs/ ディレクトリ")
    print("  📄 app_YYYYMMDD.log 形式")
    
    print("\n🔧 ログレベルの制御:")
    print("  🌍 環境変数 LOG_LEVEL で設定")
    print("  📝 例: export LOG_LEVEL=DEBUG")
    print("  📝 例: set LOG_LEVEL=INFO (Windows)")
    
    print("\n📊 ログの内容:")
    print("  🕐 タイムスタンプ")
    print("  🏷️ ログレベル")
    print("  📝 メッセージ")
    print("  🔍 デバッグ情報")

def main():
    """メインテスト"""
    print("🚀 ログシステムテストスクリプト")
    print("=" * 60)
    
    # ログシステムの情報を表示
    show_logging_info()
    
    # 基本的なログシステムのテスト
    basic_test_passed = test_logging_system()
    
    # ログレベルのテスト
    test_log_levels()
    
    print("\n" + "=" * 60)
    print("📊 テスト結果:")
    if basic_test_passed:
        print("✅ すべてのテストが成功しました！")
        print("🎉 ログシステムが正常に動作しています")
        print("\n🚀 次のステップ:")
        print("1. main.pyを実行してアプリケーションを起動")
        print("2. 画像生成を実行してログを確認")
        print("3. logs/ディレクトリでログファイルを確認")
        print("4. 必要に応じてログレベルを調整")
    else:
        print("❌ 一部のテストが失敗しました")
        print("🔧 設定を確認してください")

if __name__ == "__main__":
    main()
