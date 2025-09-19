"""
画像生成アプリケーション - Colab最適化版
"""
import gradio as gr
import os
import time
import sys
from image_pipeline import ImageGenerationPipeline
from ui_components import (
    get_custom_css, get_custom_js, load_lora_gallery, load_pose_gallery,
    on_lora_select, on_pose_select, on_lora_select_from_radio, on_pose_select_from_radio
)

# カスタムHTMLギャラリーは使用しない（Gradioの制限のため）

def create_ui(pipeline):
    """UIの作成（Colab最適化版）"""
    # カスタムCSSとJavaScript
    custom_css = get_custom_css()
    custom_js = get_custom_js()
    
    with gr.Blocks(css=custom_css, title="AI画像生成アプリ - Colab版") as demo:
        gr.Markdown("# 🎨 AI画像生成アプリ (Colab版)")
        gr.Markdown("プロンプトを入力して、AIがイラストを生成します。")
        
        with gr.Row():
            with gr.Column(scale=1):
                # プロンプト入力
                user_prompt = gr.Textbox(
                    label="プロンプト",
                    placeholder="例：beautiful anime girl, red hair, blue eyes",
                    lines=2
                )
                
                # スタイル選択
                with gr.Accordion("🎨 スタイル選択", open=True):
                    selected_lora = gr.State(value="none")
                    lora_info = gr.Textbox(
                        label="選択されたスタイル",
                        value="スタイルを選択してください",
                        interactive=False
                    )
                    
                    # 選択されたスタイルの画像表示
                    selected_style_image = gr.Image(
                        label="選択されたスタイル",
                        interactive=False,
                        show_label=True
                    )
                    
                    # 標準的なLoRA選択（Gradioの制限を回避）
                    print("🎨 LoRA選択コンポーネント作成中...")
                    lora_radio = gr.Radio(
                        choices=[
                            ("none", "None - デフォルトスタイル"),
                            ("vector", "Vector - フラットベクターイラスト"),
                            ("ink", "Ink - モノクロ線画"),
                            ("pastel", "Pastel - パステルイラスト")
                        ],
                        value="none",
                        label="LoRAスタイル選択",
                        info="スタイルを選択してください"
                    )
                    print("✅ LoRA選択コンポーネント作成完了")
                
                # ポーズ選択
                with gr.Accordion("🕺 ポーズ選択", open=False):
                    selected_pose = gr.State(value=None)
                    pose_info = gr.Textbox(
                        label="選択されたポーズ",
                        value="ポーズを選択してください",
                        interactive=False
                    )
                    
                    # 選択されたポーズの画像表示
                    selected_pose_image = gr.Image(
                        label="選択されたポーズ",
                        interactive=False,
                        show_label=True
                    )
                    
                    # 標準的なポーズ選択（Gradioの制限を回避）
                    print("🕺 ポーズ選択コンポーネント作成中...")
                    pose_radio = gr.Radio(
                        choices=[("none", "なし - ポーズなし")] + [(f"pose_{i:03d}", f"ポーズ {i:03d}") for i in range(1, 11)],
                        value="none",
                        label="ポーズ選択",
                        info="ポーズを選択してください（厳選10種類）"
                    )
                    print("✅ ポーズ選択コンポーネント作成完了")
                
                # 詳細設定
                with gr.Accordion("🔧 詳細設定", open=False):
                    # 生成する画像の数
                    num_images = gr.Slider(
                        minimum=1, 
                        maximum=4, 
                        value=1, 
                        step=1, 
                        label="生成する画像の数"
                    )
                    
                    # ネガティブプロンプト
                    user_negative_prompt = gr.Textbox(
                        label="ネガティブプロンプト（任意）",
                        placeholder="例：blurry, low quality, bad anatomy",
                        lines=2
                    )
                    
                    # LoRA強度
                    lora_scale = gr.Slider(
                        minimum=0.1, 
                        maximum=1.0, 
                        value=0.8, 
                        step=0.1, 
                        label="LoRA強度"
                    )
                    
                    # ControlNet強度
                    controlnet_scale = gr.Slider(
                        minimum=0.1, 
                        maximum=1.5, 
                        value=1.2, 
                        step=0.1, 
                        label="ControlNet強度（ポーズ制御）"
                    )
                
                btn = gr.Button("🚀 画像生成", variant="primary", size="lg")
                
            with gr.Column():
                # 生成された画像
                gr.Markdown("## 🖼️ 生成された画像")
                gallery = gr.Gallery()
        
        # LoRA選択の変更イベント
        def on_lora_radio_change(selected_lora_name):
            print(f"🔍 LoRA選択変更: {selected_lora_name}")
            print(f"🔍 LoRA選択変更の型: {type(selected_lora_name)}")
            
            # 表示名から実際のLoRA名に変換
            lora_mapping = {
                "None - デフォルトスタイル": "none",
                "Vector - フラットベクターイラスト": "vector",
                "Ink - モノクロ線画": "ink",
                "Pastel - パステルイラスト": "pastel"
            }
            
            actual_lora_name = lora_mapping.get(selected_lora_name, selected_lora_name)
            print(f"🔧 変換後のLoRA名: {actual_lora_name}")
            
            result = on_lora_select_from_radio(actual_lora_name)
            print(f"🔍 LoRA選択変更結果: {result}")
            return result
        
        # LoRA選択の変更イベントを設定
        print("🔧 LoRA選択イベントハンドラー設定中...")
        lora_radio.change(
            fn=on_lora_radio_change,
            inputs=[lora_radio],
            outputs=[selected_lora, lora_info, selected_style_image]
        )
        print("✅ LoRA選択イベントハンドラー設定完了")
        
        # ポーズ選択の変更イベント
        def on_pose_radio_change(selected_pose_name):
            print(f"🔍 ポーズ選択変更: {selected_pose_name}")
            print(f"🔍 ポーズ選択変更の型: {type(selected_pose_name)}")
            
            # 表示名から実際のポーズ名に変換
            if selected_pose_name == "なし - ポーズなし":
                actual_pose_name = "none"
            elif selected_pose_name.startswith("ポーズ "):
                # "ポーズ 001" -> "pose_001"
                pose_number = selected_pose_name.replace("ポーズ ", "").zfill(3)
                actual_pose_name = f"pose_{pose_number}"
            else:
                actual_pose_name = selected_pose_name
            
            print(f"🔧 変換後のポーズ名: {actual_pose_name}")
            
            result = on_pose_select_from_radio(actual_pose_name, pipeline)
            print(f"🔍 ポーズ選択変更結果: {result}")
            return result
        
        # ポーズ選択の変更イベントを設定
        print("🔧 ポーズ選択イベントハンドラー設定中...")
        pose_radio.change(
            fn=on_pose_radio_change,
            inputs=[pose_radio],
            outputs=[selected_pose, pose_info, selected_pose_image]
        )
        print("✅ ポーズ選択イベントハンドラー設定完了")
        
        # 画像生成ボタンのクリックイベント
        def generate_images_wrapper(user_prompt, num_images, user_negative_prompt, selected_lora_display, lora_scale, controlnet_scale, selected_pose_display):
            # LoRA名の変換
            lora_mapping = {
                "None - デフォルトスタイル": "none",
                "Vector - フラットベクターイラスト": "vector",
                "Ink - モノクロ線画": "ink",
                "Pastel - パステルイラスト": "pastel"
            }
            actual_lora_name = lora_mapping.get(selected_lora_display, selected_lora_display)
            
            # ポーズ名の変換
            if selected_pose_display == "なし - ポーズなし":
                actual_pose_name = "none"
            elif selected_pose_display.startswith("ポーズ "):
                pose_number = selected_pose_display.replace("ポーズ ", "").zfill(3)
                actual_pose_name = f"pose_{pose_number}"
            else:
                actual_pose_name = selected_pose_display
            
            print(f"🔧 画像生成: LoRA={actual_lora_name}, ポーズ={actual_pose_name}")
            
            return pipeline.generate_images(
                user_prompt, num_images, user_negative_prompt, 
                actual_lora_name, lora_scale, controlnet_scale, actual_pose_name
            )
        
        btn.click(
            fn=generate_images_wrapper,
            inputs=[user_prompt, num_images, user_negative_prompt, lora_radio, lora_scale, controlnet_scale, pose_radio],
            outputs=[gallery]
        )
        
        # ギャラリーの初期化は不要（Radioコンポーネントを使用）
    
    return demo

def main():
    """メイン関数（Colab最適化版）"""
    try:
        print("🚀 Colab版画像生成アプリを起動中...")
        
        # パイプラインの初期化（モデルも事前読み込み）
        print("📦 パイプラインを初期化中...")
        pipeline = ImageGenerationPipeline()
        print("✅ パイプライン初期化完了（モデルも事前読み込み済み）")
        
        # LoRAマネージャーの設定
        print("🎨 LoRAマネージャーを設定中...")
        from lora_manager import LoraManager
        pipeline.lora_manager = LoraManager()
        # パイプラインは既に読み込み済みなので設定
        pipeline.lora_manager.set_pipeline(pipeline.pipe)
        
        # UIの作成
        print("🖥️ UIを作成中...")
        demo = create_ui(pipeline)
        
        # アプリの起動（Colab用設定）
        print("🌐 アプリを起動中...")
        demo.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=True,
            debug=False,  # Colabではデバッグを無効化
            show_error=True
        )
        
    except Exception as e:
        print(f"❌ アプリケーションの起動でエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        raise

if __name__ == "__main__":
    main()
