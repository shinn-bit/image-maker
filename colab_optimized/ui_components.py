"""
UI関連のコンポーネントとスタイル定義 - Colab最適化版
"""
import gradio as gr
import os
from PIL import Image, ImageDraw, ImageFont
import tempfile

def create_placeholder_image(color, text, size=(200, 200)):
    """カラフルなプレースホルダー画像を生成（Colab最適化版）"""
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
    """カスタムCSSスタイルを取得（Colab最適化版）"""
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
    
    /* Colab用の追加スタイル */
    .gradio-container {
        max-width: 1200px !important;
    }
    
    /* ボタンのスタイル */
    .btn-primary {
        background: linear-gradient(45deg, #667eea 0%, #764ba2 100%) !important;
        border: none !important;
        color: white !important;
        font-weight: bold !important;
    }
    
    .btn-primary:hover {
        background: linear-gradient(45deg, #5a6fd8 0%, #6a4190 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2) !important;
    }
    """

def get_custom_js():
    """カスタムJavaScriptを取得（Colab最適化版）"""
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
        
        // Colab用の追加機能
        console.log('Colab版UI初期化完了');
    }
    
    // DOM読み込み完了後に実行
    document.addEventListener('DOMContentLoaded', function() {
        setTimeout(initGalleryScroll, 1000);
        setTimeout(initGalleryScroll, 3000);
    });
    
    // Colab用の追加イベントリスナー
    window.addEventListener('load', function() {
        console.log('Colab版アプリケーション読み込み完了');
    });
    """

def load_lora_gallery():
    """LoRAギャラリーを初期化（参考画像対応版）"""
    print("🎨 LoRAギャラリーを初期化中...")
    
    # 参考画像ディレクトリの確認
    reference_dir = "lora_references"
    if os.path.exists(reference_dir):
        print(f"📁 参考画像ディレクトリが見つかりました: {reference_dir}")
        # 参考画像を読み込み
        lora_images = []
        lora_names = ["none", "vector", "ink", "pastel", "clay"]
        
        for lora_name in lora_names:
            ref_path = os.path.join(reference_dir, f"{lora_name}.png")
            if os.path.exists(ref_path):
                lora_images.append(ref_path)
                print(f"✅ 参考画像読み込み: {lora_name}")
            else:
                # 参考画像がない場合はプレースホルダーを生成
                placeholder = create_placeholder_image('#FF6B6B', lora_name.title())
                lora_images.append(placeholder)
                print(f"⚠️ 参考画像が見つからないためプレースホルダーを生成: {lora_name}")
    else:
        print("⚠️ 参考画像ディレクトリが見つかりません。プレースホルダー画像を生成します。")
        # 参考画像ディレクトリがない場合はプレースホルダーを生成
        lora_images = [
            create_placeholder_image('#FF6B6B', 'None'),    # 1行目1列目
            create_placeholder_image('#4ECDC4', 'Vector'),  # 1行目2列目
            create_placeholder_image('#45B7D1', 'Ink'),     # 2行目1列目
            create_placeholder_image('#96CEB4', 'Pastel'),  # 2行目2列目
            create_placeholder_image('#FFEAA7', 'Clay')     # 3行目1列目
        ]
    
    print(f"✅ LoRAギャラリー初期化完了: {len(lora_images)}枚")
    return lora_images

def load_pose_gallery(pipeline):
    """ポーズギャラリーを初期化（Colab最適化版）"""
    print("🕺 ポーズギャラリーを初期化中...")
    pose_files = pipeline.get_available_poses()
    pose_images = []
    for pose_file in pose_files:
        pose_path = os.path.join(pipeline.pose_dir, pose_file)
        if os.path.exists(pose_path):
            pose_images.append(pose_path)
    print(f"✅ ポーズギャラリー初期化完了: {len(pose_images)}枚")
    return pose_images

def on_lora_select_from_radio(selected_lora_name):
    """LoRA選択時の処理（Radioコンポーネント版）"""
    print(f"🔍 LoRA選択変更: {selected_lora_name}")
    
    lora_descriptions = {
        "none": "スタイルを選択してください",
        "vector": "vector - フラットベクターイラスト（ミニマル、太い色、影なし）",
        "ink": "ink - モノクロ線画（インク画風、輪郭線、影なし）",
        "pastel": "pastel - パステルイラスト（太い黒線、柔らかい色、軽い影）",
        "clay": "clay - 3Dクレイ風（プラスチシン質感、丸みのある形状、明るい色）"
    }
    
    if selected_lora_name in lora_descriptions:
        description = lora_descriptions[selected_lora_name]
        
        # 実際の画像ファイルを使用
        lora_references_dir = "lora_references"
        image_path = os.path.join(lora_references_dir, f"{selected_lora_name}.png")
        
        if os.path.exists(image_path):
            print(f"🎨 LoRA選択: {selected_lora_name} - 実際の画像を使用: {image_path}")
            return selected_lora_name, description, image_path
        else:
            print(f"⚠️ LoRA画像が見つかりません: {image_path} - プレースホルダーを使用")
            selected_image = create_placeholder_image('#FF6B6B', selected_lora_name.title())
            return selected_lora_name, description, selected_image
    else:
        print(f"⚠️ LoRA選択エラー: 不明なLoRA名: {selected_lora_name}")
        return "none", "スタイルを選択してください", None

def on_lora_select(evt):
    """LoRA選択時の処理（Colab最適化版）"""
    print(f"🔍 LoRA選択イベント受信: {type(evt)}, {evt}")
    
    # evtがNoneの場合はデフォルト値を返す
    if evt is None:
        print("⚠️ LoRA選択イベントがNoneです")
        return "none", "スタイルを選択してください", None
    
    # evtがgr.SelectDataオブジェクトでない場合も処理
    if not hasattr(evt, 'index'):
        print(f"⚠️ LoRA選択イベントがSelectDataオブジェクトではありません: {type(evt)}")
        return "none", "スタイルを選択してください", None
    
    lora_names = ["none", "vector", "ink", "pastel", "clay"]
    lora_descriptions = {
        "none": "スタイルを選択してください",
        "vector": "vector - フラットベクターイラスト（ミニマル、太い色、影なし）",
        "ink": "ink - モノクロ線画（インク画風、輪郭線、影なし）",
        "pastel": "pastel - パステルイラスト（太い黒線、柔らかい色、軽い影）",
        "clay": "clay - 3Dクレイ風（プラスチシン質感、丸みのある形状、明るい色）"
    }
    
    # evtの属性を安全にアクセス
    if hasattr(evt, 'index') and evt.index is not None and evt.index < len(lora_names):
        selected_lora_name = lora_names[evt.index]
        description = lora_descriptions.get(selected_lora_name, "スタイルを選択してください")
        
        # 参考画像を取得
        reference_dir = "lora_references"
        ref_path = os.path.join(reference_dir, f"{selected_lora_name}.png")
        
        if os.path.exists(ref_path):
            selected_image = ref_path
            print(f"🎨 LoRA選択（参考画像）: {selected_lora_name}")
        else:
            # 参考画像がない場合はプレースホルダーを生成
            selected_image = create_placeholder_image('#FF6B6B', selected_lora_name.title())
            print(f"🎨 LoRA選択（プレースホルダー）: {selected_lora_name}")
        
        return selected_lora_name, description, selected_image
    else:
        print(f"⚠️ LoRA選択エラー: evt={evt}, hasattr_index={hasattr(evt, 'index') if evt else False}")
        return "none", "スタイルを選択してください", None

def on_pose_select_from_radio(selected_pose_name, pipeline):
    """ポーズ選択時の処理（Radioコンポーネント版）"""
    print(f"🔍 ポーズ選択変更: {selected_pose_name}")
    
    if selected_pose_name == "none":
        print("🕺 ポーズ選択: なし")
        return None, "ポーズを選択してください", None
    
    # pose_XXXX形式からファイル名を生成
    if selected_pose_name.startswith("pose_"):
        pose_number = selected_pose_name.replace("pose_", "")
        pose_file = f"pose_{pose_number}.png"
        pose_path = os.path.join(pipeline.pose_dir, pose_file)
        
        if os.path.exists(pose_path):
            print(f"🕺 ポーズ選択: {pose_file}")
            # 参照画像のパスも生成
            reference_path = os.path.join("pose_references", pose_file)
            if os.path.exists(reference_path):
                print(f"🖼️ ポーズ参照画像を使用: {reference_path}")
                return pose_file, "選択されたポーズ", reference_path
            else:
                print(f"⚠️ ポーズ参照画像が見つかりません: {reference_path} - 元画像を使用")
                return pose_file, "選択されたポーズ", pose_path
        else:
            print(f"⚠️ ポーズファイルが見つかりません: {pose_path}")
            return None, "ポーズを選択してください", None
    else:
        print(f"⚠️ ポーズ選択エラー: 不明なポーズ名: {selected_pose_name}")
        return None, "ポーズを選択してください", None

def on_pose_select(evt, pipeline):
    """ポーズ選択時の処理（Colab最適化版）"""
    print(f"🔍 ポーズ選択イベント受信: {type(evt)}, {evt}")
    
    # evtがNoneの場合はデフォルト値を返す
    if evt is None:
        print("⚠️ ポーズ選択イベントがNoneです")
        return None, "ポーズを選択してください", None
    
    # evtがgr.SelectDataオブジェクトでない場合も処理
    if not hasattr(evt, 'index'):
        print(f"⚠️ ポーズ選択イベントがSelectDataオブジェクトではありません: {type(evt)}")
        return None, "ポーズを選択してください", None
    
    pose_files = pipeline.get_available_poses()
    # evtの属性を安全にアクセス
    if hasattr(evt, 'index') and evt.index is not None and evt.index < len(pose_files):
        selected_pose_file = pose_files[evt.index]
        pose_path = os.path.join(pipeline.pose_dir, selected_pose_file)
        print(f"🕺 ポーズ選択: {selected_pose_file}")
        return selected_pose_file, "選択されたポーズ", pose_path
    else:
        print(f"⚠️ ポーズ選択エラー: evt={evt}, hasattr_index={hasattr(evt, 'index') if evt else False}")
        return None, "ポーズを選択してください", None
