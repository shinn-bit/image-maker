import subprocess
import time
import sys
import os

def start_services():
    """キャラクター生成APIとポーズ変形APIを起動"""
    
    print("🚀 サービスを起動しています...")
    
    # プロセスを格納するリスト
    processes = []
    
    try:
        # キャラクター生成APIを起動
        print("📡 キャラクター生成APIを起動中... (ポート8000)")
        char_process = subprocess.Popen([
            sys.executable, "character_api.py"
        ], cwd=os.path.dirname(__file__))
        processes.append(char_process)
        
        # 少し待機
        time.sleep(3)
        
        # ポーズ変形APIを起動
        print("🔄 ポーズ変形APIを起動中... (ポート8001)")
        pose_process = subprocess.Popen([
            sys.executable, "pose_variation_api.py"
        ], cwd=os.path.dirname(__file__))
        processes.append(pose_process)
        
        # 少し待機
        time.sleep(3)
        
        # UIを起動
        print("🎨 統合UIを起動中... (ポート7860)")
        ui_process = subprocess.Popen([
            sys.executable, "integrated_ui.py"
        ], cwd=os.path.dirname(__file__))
        processes.append(ui_process)
        
        print("\n✅ すべてのサービスが起動しました！")
        print("🌐 UI: http://localhost:7860")
        print("📡 キャラクターAPI: http://localhost:8000")
        print("🔄 ポーズ変形API: http://localhost:8001")
        print("\nCtrl+Cで終了")
        
        # プロセスが終了するまで待機
        for process in processes:
            process.wait()
            
    except KeyboardInterrupt:
        print("\n🛑 サービスを停止しています...")
        for process in processes:
            process.terminate()
        print("✅ すべてのサービスが停止しました")
    except Exception as e:
        print(f"❌ エラー: {e}")
        for process in processes:
            process.terminate()

if __name__ == "__main__":
    start_services() 