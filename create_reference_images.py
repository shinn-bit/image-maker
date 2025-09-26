"""
LoRA参考画像のサンプルを作成するスクリプト
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_lora_reference_image(lora_name, color, description, size=(300, 300)):
    """LoRA参考画像を作成"""
    # 画像を作成
    img = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(img)
    
    # フォントを設定
    try:
        font_large = ImageFont.truetype("arial.ttf", 32)
        font_small = ImageFont.truetype("arial.ttf", 16)
    except:
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # タイトルを描画
    title = lora_name.upper()
    bbox = draw.textbbox((0, 0), title, font=font_large)
    text_width = bbox[2] - bbox[0]
    x = (size[0] - text_width) // 2
    y = size[1] // 3
    draw.text((x, y), title, fill='white', font=font_large)
    
    # 説明文を描画
    lines = description.split('\n')
    y_offset = size[1] // 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font_small)
        text_width = bbox[2] - bbox[0]
        x = (size[0] - text_width) // 2
        draw.text((x, y_offset), line, fill='white', font=font_small)
        y_offset += 20
    
    return img

def main():
    """メイン関数"""
    # 参考画像ディレクトリを作成
    os.makedirs("lora_references", exist_ok=True)
    
    # LoRA参考画像の定義
    lora_configs = [
        {
            "name": "none",
            "color": "#FF6B6B",
            "description": "デフォルトスタイル\n（LoRAなし）"
        },
        {
            "name": "vector",
            "color": "#4ECDC4",
            "description": "フラットベクターイラスト\nミニマル・太い色・影なし"
        },
        {
            "name": "ink",
            "color": "#45B7D1",
            "description": "モノクロ線画\nインク画風・輪郭線・影なし"
        },
        {
            "name": "pastel",
            "color": "#96CEB4",
            "description": "パステルイラスト\n太い黒線・柔らかい色・軽い影"
        },
        {
            "name": "clay",
            "color": "#FFEAA7",
            "description": "3Dクレイ風\nプラスチシン質感・丸み・明るい色"
        }
    ]
    
    # 参考画像を作成
    for config in lora_configs:
        img = create_lora_reference_image(
            config["name"],
            config["color"],
            config["description"]
        )
        
        # ファイルに保存
        output_path = os.path.join("lora_references", f"{config['name']}.png")
        img.save(output_path)
        print(f"✅ 参考画像作成完了: {output_path}")
    
    print(f"\n🎉 LoRA参考画像の作成が完了しました！")
    print(f"📁 保存先: lora_references/")
    print(f"📝 使用方法:")
    print(f"   1. これらの画像をGoogle Colabにアップロード")
    print(f"   2. lora_references/ ディレクトリに配置")
    print(f"   3. アプリで画像をクリックしてLoRAを選択")

if __name__ == "__main__":
    main()


