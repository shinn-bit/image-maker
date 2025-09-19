import json
import os
from pathlib import Path

class PatternBasedCaptionGenerator:
    def __init__(self, patterns_path="ink_patterns.json", classification_path="image_classification_matrix.json"):
        """パターンベースのキャプション生成クラス"""
        self.patterns = self.load_json(patterns_path)
        self.classifications = self.load_json(classification_path)
    
    def load_json(self, file_path):
        """JSONファイルを読み込み"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"ファイル {file_path} が見つかりません")
            return None
    
    def get_pattern_text(self, pattern_key, category):
        """パターンキーからテキストを取得"""
        if not pattern_key or pattern_key == "none":
            return ""
        
        # 階層的なパターン（例：formal.suit）
        if "." in pattern_key:
            main_cat, sub_cat = pattern_key.split(".")
            if main_cat in self.patterns[category] and sub_cat in self.patterns[category][main_cat]:
                return self.patterns[category][main_cat][sub_cat]
        else:
            # 単純なパターン
            if pattern_key in self.patterns[category]:
                return self.patterns[category][pattern_key]
        
        return ""
    
    def generate_caption_from_classification(self, image_num):
        """分類情報からキャプションを生成"""
        if str(image_num) not in self.classifications["image_classifications"]:
            print(f"画像 {image_num} の分類情報が見つかりません")
            return None
        
        classification = self.classifications["image_classifications"][str(image_num)]
        
        # 基本キャプションの構築
        caption_parts = []
        
        # 必須要素（subjectは分類から推測）
        subject = self.guess_subject_from_classification(classification)
        caption_parts.append(f"illustration of {subject}")
        
        # インクスタイル（必須）
        caption_parts.append("ink-style")
        
        # 各パターンからテキストを取得
        clothing = self.get_pattern_text(classification.get("clothing"), "clothing_patterns")
        if clothing:
            caption_parts.append(clothing)
        
        art_style = self.get_pattern_text(classification.get("art_style"), "art_style_patterns")
        if art_style:
            caption_parts.append(art_style)
        
        composition = self.get_pattern_text(classification.get("composition"), "composition_patterns")
        if composition:
            caption_parts.append(composition)
        
        pose = self.get_pattern_text(classification.get("pose"), "pose_patterns")
        if pose:
            caption_parts.append(pose)
        
        accessory = self.get_pattern_text(classification.get("accessory"), "accessory_patterns")
        if accessory:
            caption_parts.append(accessory)
        
        face_detail = self.get_pattern_text(classification.get("face_detail"), "face_detail_patterns")
        if face_detail:
            caption_parts.append(face_detail)
        
        # 品質・スタイル（必須）
        caption_parts.append("black and white sketch")
        
        # 背景（必須）
        caption_parts.append("pure white background, solid white background, clean composition")
        
        # ノートがあれば追加
        if classification.get("notes"):
            caption_parts.append(classification["notes"])
        
        return ", ".join(caption_parts)
    
    def guess_subject_from_classification(self, classification):
        """分類情報から被写体を推測"""
        # 服装から性別・年齢を推測
        clothing = classification.get("clothing", "")
        if "dress" in clothing:
            return "a woman"
        elif "suit" in clothing:
            return "a person"
        else:
            return "a person"
    
    def batch_generate_captions(self, start_num=1, end_num=50):
        """指定範囲の画像のキャプションを一括生成"""
        results = []
        
        for i in range(start_num, end_num + 1):
            caption = self.generate_caption_from_classification(i)
            if caption:
                success = self.update_caption_file(i, caption)
                results.append({
                    'image_number': i,
                    'caption': caption,
                    'success': success
                })
                print(f"画像 {i}: {'✅' if success else '❌'}")
        
        return results
    
    def update_caption_file(self, image_number, caption):
        """キャプションファイルを更新"""
        caption_file = f"train_images_ink/{image_number}.txt"
        
        try:
            with open(caption_file, 'w', encoding='utf-8') as f:
                f.write(caption)
            return True
        except Exception as e:
            print(f"❌ {caption_file} の更新に失敗: {e}")
            return False
    
    def preview_caption(self, image_num):
        """キャプションのプレビュー表示"""
        caption = self.generate_caption_from_classification(image_num)
        if caption:
            print(f"画像 {image_num} の生成キャプション:")
            print(f"  {caption}")
            print()
        return caption

# 使用例
if __name__ == "__main__":
    generator = PatternBasedCaptionGenerator()
    
    # プレビューモード（最初の3枚を確認）
    print("=== キャプションプレビューモード ===")
    for i in range(1, 4):
        generator.preview_caption(i)
    
    # 一括処理を実行
    print("\n=== 一括処理の実行 ===")
    print("1-50番の画像のキャプションを一括生成します...")
    results = generator.batch_generate_captions(1, 50)
    
    success_count = sum(1 for r in results if r['success'])
    print(f"\n✅ 完了！ {success_count}/{len(results)} 件の更新に成功しました。")
    
    # 結果の詳細表示
    print("\n=== 更新結果の詳細 ===")
    for result in results:
        status = "✅" if result['success'] else "❌"
        print(f"画像 {result['image_number']}: {status}")
