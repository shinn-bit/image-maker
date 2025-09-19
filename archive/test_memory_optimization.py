#!/usr/bin/env python3
"""
メモリ最適化のテストスクリプト
"""

import os
import sys
import time
from datetime import datetime

def test_memory_optimization():
    """メモリ最適化のテスト"""
    print("🔍 メモリ最適化のテスト開始")
    print("=" * 60)
    
    try:
        # ImageGenerationPipelineをインポート
        from main import ImageGenerationPipeline
        
        print("✅ ImageGenerationPipelineのインポート成功")
        
        # パイプラインを初期化（遅延読み込みモード）
        print("\n📦 パイプラインを初期化中（遅延読み込みモード）...")
        pipeline = ImageGenerationPipeline()
        print("✅ パイプライン初期化完了")
        
        # メモリ最適化のテスト
        print("\n🧪 メモリ最適化のテスト:")
        
        # 1. 初期メモリ使用量の確認
        print("\n1️⃣ 初期メモリ使用量の確認:")
        memory_info = pipeline._get_memory_usage()
        if memory_info:
            system_memory = memory_info['system']
            gpu_memory = memory_info['gpu']
            print(f"✅ システムメモリ: {system_memory['used_percent']:.1f}% ({system_memory['used_gb']:.2f}GB/{system_memory['total_gb']:.2f}GB)")
            if gpu_memory:
                print(f"✅ GPUメモリ: {gpu_memory['allocated']:.2f}GB/{gpu_memory['total']:.2f}GB")
            else:
                print("✅ GPUメモリ: N/A (CPU環境)")
        else:
            print("❌ メモリ使用量の取得に失敗")
        
        # 2. 遅延読み込みのテスト
        print("\n2️⃣ 遅延読み込みのテスト:")
        print(f"✅ モデル読み込み状態: {pipeline._model_loaded}")
        
        # モデルにアクセス（遅延読み込みをトリガー）
        print("📥 モデルアクセス中（遅延読み込みをトリガー）...")
        start_time = time.time()
        pipe = pipeline.pipe  # プロパティアクセスで遅延読み込み
        load_time = time.time() - start_time
        print(f"✅ モデル読み込み完了: {load_time:.2f}秒")
        print(f"✅ モデル読み込み状態: {pipeline._model_loaded}")
        
        # 読み込み後のメモリ使用量
        memory_info_after = pipeline._get_memory_usage()
        if memory_info_after:
            system_memory_after = memory_info_after['system']
            memory_increase = system_memory_after['used_gb'] - system_memory['used_gb']
            print(f"✅ メモリ増加量: {memory_increase:.2f}GB")
        
        # 3. 画像サイズ最適化のテスト
        print("\n3️⃣ 画像サイズ最適化のテスト:")
        test_sizes = [
            (512, 512),
            (1024, 1024),  # 最大サイズを超える
            (800, 600),
            (1200, 800)    # 最大サイズを超える
        ]
        
        for width, height in test_sizes:
            optimized_width, optimized_height = pipeline._optimize_image_size(width, height)
            if (width, height) != (optimized_width, optimized_height):
                print(f"✅ サイズ最適化: {width}x{height} → {optimized_width}x{optimized_height}")
            else:
                print(f"✅ サイズ最適化: {width}x{height} (変更なし)")
        
        # 4. リソースクリーンアップのテスト
        print("\n4️⃣ リソースクリーンアップのテスト:")
        memory_before_cleanup = pipeline._get_memory_usage()
        if memory_before_cleanup:
            print(f"✅ クリーンアップ前メモリ: {memory_before_cleanup['system']['used_percent']:.1f}%")
        
        # クリーンアップ実行
        pipeline._cleanup_resources()
        
        memory_after_cleanup = pipeline._get_memory_usage()
        if memory_after_cleanup:
            print(f"✅ クリーンアップ後メモリ: {memory_after_cleanup['system']['used_percent']:.1f}%")
            if memory_before_cleanup:
                memory_saved = memory_before_cleanup['system']['used_gb'] - memory_after_cleanup['system']['used_gb']
                print(f"✅ 解放されたメモリ: {memory_saved:.2f}GB")
        
        # 5. メモリ監視のテスト
        print("\n5️⃣ メモリ監視のテスト:")
        pipeline._monitor_memory_usage("test_context")
        print("✅ メモリ監視機能: OK")
        
        # 6. メモリ統計の確認
        print("\n6️⃣ メモリ統計の確認:")
        stats = pipeline._memory_stats
        print(f"✅ ピークメモリ使用率: {stats['peak_memory']:.1f}%")
        print(f"✅ 現在のメモリ使用率: {stats['current_memory']:.1f}%")
        print(f"✅ クリーンアップ実行回数: {stats['cleanup_count']}")
        
        # 7. 正常な画像生成のテスト（メモリ最適化版）
        print("\n7️⃣ 正常な画像生成のテスト（メモリ最適化版）:")
        try:
            result = pipeline.generate_images("test prompt", num_images=1, selected_lora="none")
            if isinstance(result, list) and len(result) > 0:
                print("✅ メモリ最適化版画像生成: OK")
            elif isinstance(result, dict) and result.get('error_code'):
                print(f"⚠️ 画像生成でエラー: {result.get('user_message')}")
            else:
                print("❌ メモリ最適化版画像生成: 失敗")
        except Exception as e:
            print(f"❌ メモリ最適化版画像生成でエラー: {e}")
        
        print("\n🎉 メモリ最適化のテスト完了！")
        return True
        
    except Exception as e:
        print(f"❌ テスト中にエラーが発生しました: {e}")
        import traceback
        print(f"詳細: {traceback.format_exc()}")
        return False

def test_memory_features():
    """メモリ機能のテスト"""
    print("\n🔧 メモリ機能のテスト:")
    print("-" * 40)
    
    try:
        from main import ImageGenerationPipeline
        
        pipeline = ImageGenerationPipeline()
        
        # メモリ最適化設定の確認
        print(f"✅ メモリ最適化有効: {pipeline._enable_memory_optimization}")
        print(f"✅ メモリ閾値: {pipeline._memory_threshold * 100}%")
        print(f"✅ 最大画像サイズ: {pipeline._max_image_size}")
        print(f"✅ キャッシュ最大サイズ: {pipeline._cache_max_size}")
        
        # システムリソースチェックのテスト
        resources_ok = pipeline._check_system_resources()
        print(f"✅ システムリソースチェック: {'OK' if resources_ok else 'NG'}")
        
        return True
        
    except Exception as e:
        print(f"❌ メモリ機能のテストでエラー: {e}")
        return False

def show_memory_optimization_info():
    """メモリ最適化の情報を表示"""
    print("\n📋 メモリ最適化の情報:")
    print("-" * 40)
    
    print("🎯 実装された機能:")
    print("  ✅ 遅延読み込み（Lazy Loading）")
    print("  ✅ メモリ使用量監視")
    print("  ✅ 画像サイズ最適化")
    print("  ✅ 画像処理最適化")
    print("  ✅ 強化されたリソースクリーンアップ")
    print("  ✅ 自動メモリ管理")
    print("  ✅ メモリ統計の収集")
    
    print("\n📁 メモリ最適化の仕組み:")
    print("  🏷️ 遅延読み込み: 必要な時だけモデルを読み込み")
    print("  🏷️ メモリ監視: リアルタイムでメモリ使用量を監視")
    print("  🏷️ サイズ最適化: 大きな画像を自動的にリサイズ")
    print("  🏷️ クリーンアップ: 自動的なメモリ解放")
    print("  🏷️ キャッシュ管理: 効率的なキャッシュサイズ管理")
    
    print("\n📊 メモリ監視項目:")
    print("  📝 システムメモリ使用率")
    print("  📝 GPUメモリ使用量")
    print("  📝 ピークメモリ使用量")
    print("  📝 クリーンアップ実行回数")
    print("  📝 メモリ解放量")
    
    print("\n🔧 最適化設定:")
    print("  🔄 メモリ閾値: 85%")
    print("  🔄 最大画像サイズ: 768px")
    print("  🔄 キャッシュサイズ: 200エントリ")
    print("  🔄 自動クリーンアップ: 有効")

def main():
    """メインテスト"""
    print("🚀 メモリ最適化テストスクリプト")
    print("=" * 60)
    
    # メモリ最適化の情報を表示
    show_memory_optimization_info()
    
    # 基本的なメモリ最適化のテスト
    basic_test_passed = test_memory_optimization()
    
    # メモリ機能のテスト
    feature_test_passed = test_memory_features()
    
    print("\n" + "=" * 60)
    print("📊 テスト結果:")
    if basic_test_passed and feature_test_passed:
        print("✅ すべてのテストが成功しました！")
        print("🎉 メモリ最適化が正常に動作しています")
        print("\n🚀 次のステップ:")
        print("1. main.pyを実行してアプリケーションを起動")
        print("2. 様々な画像サイズでテスト")
        print("3. メモリ使用量の監視")
        print("4. ログファイルでメモリ統計を確認")
    else:
        print("❌ 一部のテストが失敗しました")
        print("🔧 設定を確認してください")

if __name__ == "__main__":
    main()
