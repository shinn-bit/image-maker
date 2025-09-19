"""
画像生成アプリケーション - メインファイル（リファクタリング版）
"""
import gradio as gr
import os
import time
from image_pipeline import ImageGenerationPipeline
from ui_components import (
    get_custom_css, get_custom_js, load_lora_gallery, load_pose_gallery,
    on_lora_select, on_pose_select
)

def create_ui(pipeline):
    """UIの作成"""
    # カスタムCSSとJavaScript
    custom_css = get_custom_css()
    custom_js = get_custom_js()
    
    with gr.Blocks(css=custom_css, title="AI画像生成アプリ") as demo:
        gr.Markdown("# 🎨 AI画像生成アプリ")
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
                with gr.Accordion("🎨 スタイル選択", open=False):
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
                    
                    # LoRA選択ギャラリー（スクロール対応）
                    lora_gallery = gr.Gallery(
                        label="LoRA選択",
                        show_label=False,
                        elem_id="lora_gallery",
                        columns=2,
                        rows=3,
                        height=300,
                        allow_preview=False,
                        object_fit="contain",
                        elem_classes=["gallery-container"]
                    )
                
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
                    
                    # ポーズ選択ギャラリー（スクロール対応）
                    pose_gallery = gr.Gallery(
                        label="ポーズ選択",
                        show_label=False,
                        elem_id="pose_gallery",
                        columns=4,
                        rows=8,
                        height=600,
                        allow_preview=False,
                        object_fit="contain",
                        elem_classes=["gallery-container"]
                    )
                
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
                gallery = gr.Gallery(label="生成された画像")
        
        # LoRAギャラリーのクリックイベント
        lora_gallery.select(
            fn=on_lora_select,
            outputs=[selected_lora, lora_info, selected_style_image]
        )
        
        # ポーズギャラリーのクリックイベント
        pose_gallery.select(
            fn=lambda evt: on_pose_select(evt, pipeline),
            outputs=[selected_pose, pose_info, selected_pose_image]
        )
        
        # 画像生成ボタンのクリックイベント
        btn.click(
            fn=pipeline.generate_images,
            inputs=[user_prompt, num_images, user_negative_prompt, selected_lora, lora_scale, controlnet_scale, selected_pose],
            outputs=[gallery]
        )
        
        # LoRAギャラリーの初期化
        def load_lora_gallery():
            """LoRAギャラリーを初期化"""
            return load_lora_gallery()
        
        # ポーズギャラリーの初期化
        def load_pose_gallery():
            """ポーズギャラリーを初期化"""
            return load_pose_gallery(pipeline)
        
        # ページ読み込み時にギャラリーを初期化
        demo.load(
            fn=lambda: (load_lora_gallery(), load_pose_gallery(), "none", "スタイルを選択してください", None),
            outputs=[lora_gallery, pose_gallery, selected_lora, lora_info, selected_style_image]
        )
        
        # カスタムJavaScriptの注入
        gr.HTML(f"<script>{custom_js}</script>")
    
    return demo

def main():
    """メイン関数"""
    try:
        # パイプラインの初期化
        pipeline = ImageGenerationPipeline()
        
        # LoRAマネージャーの設定
        from lora_manager import LoRAManager
        pipeline.lora_manager = LoRAManager()
        
        # UIの作成
        demo = create_ui(pipeline)
        
        # アプリの起動
        demo.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=True,
            debug=True
        )
        
    except Exception as e:
        print(f"アプリケーションの起動でエラーが発生しました: {e}")
        raise

if __name__ == "__main__":
    main()
