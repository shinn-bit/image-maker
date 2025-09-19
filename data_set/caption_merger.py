import os
import shutil

class CaptionMerger:
    def __init__(self):
        # inkスタイルの強化要素
        self.ink_style_enhancements = [
            "detailed ink strokes", "precise line work", "ink wash technique",
            "brush stroke details", "ink texture", "line art precision",
            "ink shading", "pen and ink style", "traditional ink technique",
            "ink line quality", "stroke variation", "ink density control",
            "stamp style details", "woodblock print style", "engraving technique",
            "etching style", "printmaking technique", "relief print style",
            "carved line style", "block print texture", "print medium style",
            "ink-style background", "minimalist ink background", "clean ink space",
            "ink wash background", "line art background", "ink texture background",
            "consistent ink style", "unified ink aesthetic", "cohesive ink design"
        ]
        
        # 背景制御の強化要素
        self.background_enhancements = [
            "pure white background", "solid white background", "clean white space",
            "minimalist background", "no background details", "isolated subject",
            "background control", "controlled environment", "clean background",
            "minimal background", "white void background", "empty background",
            "pure white void", "no background elements", "background isolation",
            "clean white backdrop", "minimal white space", "controlled white background",
            "easy background removal", "clean background separation",
            "clear foreground isolation", "precise background control",
            "background removal optimized", "clean extraction ready",
            "transparent background ready", "background free composition",
            "isolated character design", "high contrast foreground",
            "sharp edge definition", "clean boundary lines",
            "precise outline", "background removal friendly"
        ]
    
    def merge_captions_intelligently(self, original_caption):
        """元のキャプションにinkスタイルと背景制御の要素を賢く融合"""
        
        # 基本要素を保持
        base_elements = [
            "illustration of a person", "ink-style", "line art style",
            "pure white background", "solid white background"
        ]
        
        # 元のキャプションから重要な要素を抽出
        original_words = original_caption.split(", ")
        important_elements = []
        
        # キャラクターの特徴を保持
        character_keywords = ["hair", "eyes", "wearing", "suit", "glasses", "man", "woman", "elderly", "young"]
        for word in original_words:
            if any(keyword in word.lower() for keyword in character_keywords):
                important_elements.append(word)
        
        # ポーズ・構図の要素を保持
        pose_keywords = ["standing", "sitting", "upper body", "full body", "pose", "view"]
        for word in original_words:
            if any(keyword in word.lower() for keyword in pose_keywords):
                important_elements.append(word)
        
        # スタイル要素を保持
        style_keywords = ["black and white", "sketch", "detailed", "formal", "sophisticated"]
        for word in original_words:
            if any(keyword in word.lower() for keyword in style_keywords):
                important_elements.append(word)
        
        # 重複を除去して要素を結合
        all_elements = list(set(base_elements + important_elements))
        
        # inkスタイル要素を追加
        all_elements.extend(self.ink_style_enhancements)
        
        # 背景制御要素を追加
        all_elements.extend(self.background_enhancements)
        
        # 最終的な融合キャプションを作成
        merged_caption = ", ".join(all_elements)
        
        return merged_caption
    
    def update_original_dataset(self, input_dir, backup_dir=None):
        """元のデータセットのキャプションを融合キャプションで更新"""
        
        if backup_dir is None:
            backup_dir = input_dir + "_backup_original"
        
        # バックアップディレクトリを作成
        os.makedirs(backup_dir, exist_ok=True)
        
        print(f"🔄 元のデータセットを更新中...")
        print(f"📁 入力: {input_dir}")
        print(f"📁 バックアップ: {backup_dir}")
        
        updated_count = 0
        skipped_count = 0
        
        for filename in os.listdir(input_dir):
            if filename.endswith('.txt'):
                input_path = os.path.join(input_dir, filename)
                backup_path = os.path.join(backup_dir, filename)
                
                try:
                    # 元のキャプションをバックアップ
                    shutil.copy2(input_path, backup_path)
                    
                    # 元のキャプションを読み込み
                    with open(input_path, 'r', encoding='utf-8') as f:
                        original = f.read().strip()
                    
                    # 融合キャプションを作成
                    merged = self.merge_captions_intelligently(original)
                    
                    # 元のファイルを更新
                    with open(input_path, 'w', encoding='utf-8') as f:
                        f.write(merged)
                    
                    updated_count += 1
                    print(f"✅ {filename}: 更新完了")
                    
                except Exception as e:
                    print(f"❌ {filename}: エラー - {e}")
                    skipped_count += 1
        
        print(f"\n🎉 データセット更新完了!")
        print(f"✅ 更新成功: {updated_count}件")
        print(f"❌ スキップ: {skipped_count}件")
        print(f"📁 バックアップ: {backup_dir}")
        
        return updated_count, skipped_count
    
    def preview_merge(self, caption_file):
        """特定のファイルの融合結果をプレビュー"""
        try:
            with open(caption_file, 'r', encoding='utf-8') as f:
                original = f.read().strip()
            
            merged = self.merge_captions_intelligently(original)
            
            print("📝 元のキャプション:")
            print(f"   {original}")
            print(f"\n🚀 融合キャプション:")
            print(f"   {merged}")
            print(f"\n📊 文字数: {len(original)} → {len(merged)} (+{len(merged) - len(original)})")
            
        except Exception as e:
            print(f"❌ エラー: {e}")
    
    def show_statistics(self, input_dir):
        """入力ディレクトリの統計情報を表示"""
        txt_files = [f for f in os.listdir(input_dir) if f.endswith('.txt')]
        total_files = len(txt_files)
        
        print(f"📊 ディレクトリ統計: {input_dir}")
        print(f"📄 テキストファイル数: {total_files}")
        
        if total_files > 0:
            # 最初のファイルでサンプル表示
            sample_file = os.path.join(input_dir, txt_files[0])
            print(f"\n🔍 サンプルファイル: {txt_files[0]}")
            self.preview_merge(sample_file)

def main():
    merger = CaptionMerger()
    
    # 入力ディレクトリの設定
    input_dir = "./data_set/train_images_ink"
    
    print("🎨 inkスタイル + 背景制御 キャプション融合ツール")
    print("=" * 80)
    
    # 統計情報の表示
    if os.path.exists(input_dir):
        merger.show_statistics(input_dir)
    else:
        print(f"❌ ディレクトリが見つかりません: {input_dir}")
        return
    
    # 更新の実行
    print("\n" + "=" * 80)
    print("🔄 元のデータセットのキャプションを融合キャプションで更新します...")
    print("⚠️  注意: 元のファイルはバックアップされます")
    
    # 更新の実行
    updated_count, skipped_count = merger.update_original_dataset(input_dir)
    
    if updated_count > 0:
        print(f"\n🎯 更新完了!")
        print(f"📁 更新されたデータセット: {input_dir}")
        print(f"📁 バックアップ: {input_dir}_backup_original/")
        print(f"\n💡 次のステップ:")
        print(f"1. 更新されたキャプションでLoRA学習を開始")
        print(f"2. inkスタイルと背景制御の両方に特化したLoRAが作成可能")
        print(f"3. 背景除去の精度が大幅に向上するはず")

if __name__ == "__main__":
    main()
