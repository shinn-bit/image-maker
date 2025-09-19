import json
import os
from pathlib import Path

class CaptionGenerator:
    def __init__(self, template_path="ink_caption_template.json"):
        """キャプション生成クラス"""
        self.template_path = template_path
        self.template = self.load_template()
    
    def load_template(self):
        """テンプレートを読み込み"""
        try:
            with open(self.template_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"テンプレートファイル {self.template_path} が見つかりません")
            return None
    
    def generate_caption(self, image_features):
        """画像の特徴からキャプションを生成"""
        if not self.template:
            return None
        
        # 基本キャプションの構築
        caption_parts = []
        
        # 必須要素
        if image_features.get('subject'):
            caption_parts.append(f"illustration of {image_features['subject']}")
        
        # インクスタイル（必須）
        ink_style = image_features.get('ink_style', 'ink-style')
        caption_parts.append(ink_style)
        
        # 品質・スタイル（必須）
        quality = image_features.get('quality', 'black and white sketch, line art')
        caption_parts.append(quality)
        
        # オプション要素
        if image_features.get('pose'):
            caption_parts.append(image_features['pose'])
        
        if image_features.get('expression'):
            caption_parts.append(image_features['expression'])
        
        if image_features.get('clothing'):
            caption_parts.append(image_features['clothing'])
        
        if image_features.get('accessories'):
            caption_parts.append(image_features['accessories'])
        
        if image_features.get('composition'):
            caption_parts.append(image_features['composition'])
        
        # 背景（必須）
        background = image_features.get('background', 'white background')
        caption_parts.append(background)
        
        return ", ".join(caption_parts)
    
    def update_caption_file(self, image_number, caption):
        """キャプションファイルを更新"""
        caption_file = f"train_images_ink/{image_number}.txt"
        
        try:
            with open(caption_file, 'w', encoding='utf-8') as f:
                f.write(caption)
            print(f"✅ {caption_file} を更新しました")
            return True
        except Exception as e:
            print(f"❌ {caption_file} の更新に失敗: {e}")
            return False
    
    def batch_update_captions(self, image_features_list):
        """複数の画像のキャプションを一括更新"""
        results = []
        
        for i, features in enumerate(image_features_list, 1):
            caption = self.generate_caption(features)
            if caption:
                success = self.update_caption_file(i, caption)
                results.append({
                    'image_number': i,
                    'caption': caption,
                    'success': success
                })
        
        return results

# 使用例
if __name__ == "__main__":
    generator = CaptionGenerator()
    
    # 例：1.pngの特徴を定義
    image_1_features = {
        "subject": "an elderly man",
        "pose": "standing, front view",
        "expression": "gentle smile",
        "clothing": "wearing a suit, vest, and tie",
        "accessories": "with round glasses",
        "ink_style": "ink-style",
        "composition": "centered, isolated figure",
        "background": "pure white background, solid white background, clean composition",
        "quality": "black and white sketch, line art"
    }
    
    # キャプションを生成
    caption = generator.generate_caption(image_1_features)
    print(f"生成されたキャプション: {caption}")
    
    # ファイルを更新
    if generator.update_caption_file(1, caption):
        print("1.txtの更新が完了しました")

