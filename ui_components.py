"""
UI関連のコンポーネントとスタイル定義
"""
import gradio as gr
import os
from PIL import Image, ImageDraw, ImageFont
import tempfile

def create_placeholder_image(color, text, size=(200, 200)):
    """カラフルなプレースホルダー画像を生成"""
    # 画像を作成
    img = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(img)
    
    # フォントを設定（Colab環境対応）
    try:
        # Colab環境でのフォントパス
        font_paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/System/Library/Fonts/Arial.ttf",  # macOS
            "C:/Windows/Fonts/arial.ttf"  # Windows
        ]
        font = None
        for font_path in font_paths:
            try:
                font = ImageFont.truetype(font_path, 24)
                break
            except:
                continue
        if font is None:
            font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()
    
    # テキストを中央に配置
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size[0] - text_width) // 2
    y = (size[1] - text_height) // 2
    
    # テキストを描画
    draw.text((x, y), text, fill='white', font=font)
    
    # 一時ファイルに保存（Colab環境対応）
    temp_dir = tempfile.gettempdir()
    temp_path = os.path.join(temp_dir, f"lora_{text.lower()}.png")
    img.save(temp_path)
    return temp_path

def get_custom_css():
    """カスタムCSSスタイルを取得"""
    return """
    /* ギャラリーのスクロール対応 */
    .gallery-container {
        max-height: 600px !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
    }
    
    /* カスタムスクロールバー */
    .gallery-container::-webkit-scrollbar {
        width: 8px;
    }
    
    .gallery-container::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 4px;
    }
    
    .gallery-container::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 4px;
    }
    
    .gallery-container::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
    
    /* アコーディオンのコンテンツ */
    .accordion-content {
        max-height: 500px !important;
        overflow-y: auto !important;
    }
    
    /* Gradioギャラリーの直接制御 */
    #lora_gallery, #pose_gallery {
        max-height: 600px !important;
        overflow-y: auto !important;
    }
    """

def get_custom_js():
    """カスタムJavaScriptを取得"""
    return """
    function initGalleryScroll() {
        // ギャラリーコンテナのスクロール設定
        const galleryContainers = document.querySelectorAll('.gallery-container');
        galleryContainers.forEach(container => {
            container.style.overflowY = 'auto';
            container.style.maxHeight = '600px';
        });
        
        // アコーディオンのコンテンツ設定
        const accordionContents = document.querySelectorAll('.accordion-content');
        accordionContents.forEach(content => {
            content.style.maxHeight = '500px';
            content.style.overflowY = 'auto';
        });
        
        // 特定のギャラリーIDを直接制御
        const loraGallery = document.getElementById('lora_gallery');
        const poseGallery = document.getElementById('pose_gallery');
        
        if (loraGallery) {
            loraGallery.style.overflowY = 'auto';
            loraGallery.style.maxHeight = '600px';
        }
        
        if (poseGallery) {
            poseGallery.style.overflowY = 'auto';
            poseGallery.style.maxHeight = '600px';
        }
    }
    
    // DOM読み込み完了後に実行
    document.addEventListener('DOMContentLoaded', function() {
        setTimeout(initGalleryScroll, 1000);
        setTimeout(initGalleryScroll, 3000);
    });
    """

def load_lora_gallery():
    """LoRAギャラリーを初期化"""
    # ローカルでプレースホルダー画像を生成
    lora_images = [
        create_placeholder_image('#FF6B6B', 'None'),    # 1行目1列目
        create_placeholder_image('#4ECDC4', 'Vector'),  # 1行目2列目
        create_placeholder_image('#45B7D1', 'Ink'),     # 2行目1列目
        create_placeholder_image('#96CEB4', 'Pastel'),  # 2行目2列目
        create_placeholder_image('#FFEAA7', 'Clay')     # 3行目1列目
    ]
    return lora_images

def load_pose_gallery(pipeline):
    """ポーズギャラリーを初期化"""
    pose_files = pipeline.get_available_poses()
    pose_images = []
    for pose_file in pose_files:
        pose_path = os.path.join(pipeline.pose_dir, pose_file)
        if os.path.exists(pose_path):
            pose_images.append(pose_path)
    return pose_images

def on_lora_select(evt: gr.SelectData):
    """LoRA選択時の処理"""
    lora_names = ["none", "vector", "ink", "pastel", "clay"]
    lora_descriptions = {
        "none": "スタイルを選択してください",
        "vector": "vector - フラットベクターイラスト（ミニマル、太い色、影なし）",
        "ink": "ink - モノクロ線画（インク画風、輪郭線、影なし）",
        "pastel": "pastel - パステルイラスト（太い黒線、柔らかい色、軽い影）",
        "clay": "clay - 3Dクレイ風（プラスチシン質感、丸みのある形状、明るい色）"
    }
    
    if evt.index < len(lora_names):
        selected_lora_name = lora_names[evt.index]
        description = lora_descriptions.get(selected_lora_name, "スタイルを選択してください")
        
        # 選択されたスタイルの画像を生成
        selected_image = create_placeholder_image('#FF6B6B', selected_lora_name.title())
        
        return selected_lora_name, description, selected_image
    else:
        return "none", "スタイルを選択してください", None

def on_pose_select(evt: gr.SelectData, pipeline):
    """ポーズ選択時の処理"""
    pose_files = pipeline.get_available_poses()
    if evt.index < len(pose_files):
        selected_pose_file = pose_files[evt.index]
        pose_path = os.path.join(pipeline.pose_dir, selected_pose_file)
        return selected_pose_file, "選択されたポーズ", pose_path
    else:
        return None, "ポーズを選択してください", None
