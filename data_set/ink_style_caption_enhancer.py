import os

class InkStyleCaptionEnhancer:
    def __init__(self):
        # inkスタイルの画風強化要素
        self.ink_style_enhancements = [
            "detailed ink strokes", "precise line work", "ink wash technique",
            "brush stroke details", "ink texture", "line art precision",
            "ink shading", "pen and ink style", "traditional ink technique",
            "ink line quality", "stroke variation", "ink density control"
        ]
        
        # スタンプ・版画スタイルの強化
        self.stamp_style_enhancements = [
            "stamp style details", "woodblock print style", "engraving technique",
            "etching style", "printmaking technique", "relief print style",
            "carved line style", "block print texture", "print medium style"
        ]
        
        # 背景の画風統一
        self.background_ink_enhancements = [
            "ink-style background", "minimalist ink background", "clean ink space",
            "ink wash background", "line art background", "ink texture background",
            "consistent ink style", "unified ink aesthetic", "cohesive ink design"
        ]
    
    def enhance_caption_for_ink_style(self, original_caption):
        """inkスタイルLoRA用にキャプションを拡張"""
        
        enhanced = original_caption
        
        # inkスタイルの画風強化
        enhanced += ", " + ", ".join(self.ink_style_enhancements)
        
        # スタンプ・版画スタイルの強化
        if any(word in original_caption.lower() for word in ["stamp", "print", "engraving"]):
            enhanced += ", " + ", ".join(self.stamp_style_enhancements)
        
        # 背景の画風統一
        enhanced += ", " + ", ".join(self.background_ink_enhancements)
        
        return enhanced
    
    def batch_enhance_captions(self, input_dir, output_dir=None):
        """フォルダ内の全キャプションファイルを一括拡張"""
        if output_dir is None:
            output_dir = input_dir + "_ink_enhanced"
        
        os.makedirs(output_dir, exist_ok=True)
        
        enhanced_count = 0
        skipped_count = 0
        
        print(f"�� inkスタイルLoRA用キャプション拡張")
        print(f"📁 入力ディレクトリ: {input_dir}")
        print(f"📁 出力ディレクトリ: {output_dir}")
        print("🚀 拡張処理を開始...")
        print("-" * 50)
        
        for filename in os.listdir(input_dir):
            if filename.endswith('.txt'):
                input_path = os.path.join(input_dir, filename)
                output_path = os.path.join(output_dir, filename)
                
                try:
                    # 元のキャプションを読み込み
                    with open(input_path, 'r', encoding='utf-8') as f:
                        original = f.read().strip()
                    
                    # キャプションを拡張
                    enhanced = self.enhance_caption_for_ink_style(original)
                    
                    # 拡張されたキャプションを保存
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(enhanced)
                    
                    enhanced_count += 1
                    print(f"✅ {filename}: 拡張完了")
                    
                except Exception as e:
                    print(f"❌ {filename}: エラー - {e}")
                    skipped_count += 1
        
        print("-" * 50)
        print(f"🎉 処理完了!")
        print(f"✅ 拡張成功: {enhanced_count}件")
        print(f"❌ スキップ: {skipped_count}件")
        print(f"📁 出力先: {output_dir}")
        
        return enhanced_count, skipped_count
    
    def preview_enhancement(self, caption_file):
        """特定のキャプションファイルの拡張結果をプレビュー"""
        try:
            with open(caption_file, 'r', encoding='utf-8') as f:
                original = f.read().strip()
            
            enhanced = self.enhance_caption_for_ink_style(original)
            
            print("📝 元のキャプション:")
            print(f"   {original}")
            print("\n🚀 inkスタイル強化キャプション:")
            print(f"   {enhanced}")
            print(f"\n�� 文字数: {len(original)} → {len(enhanced)} (+{len(enhanced) - len(original)})")
            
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
            self.preview_enhancement(sample_file)

def main():
    enhancer = InkStyleCaptionEnhancer()
    
    # 入力ディレクトリの設定
    input_dir = "data_set/train_images_ink"
    
    print("�� inkスタイルLoRA用キャプション拡張ツール")
    print("=" * 60)
    
    # 統計情報の表示
    if os.path.exists(input_dir):
        enhancer.show_statistics(input_dir)
    else:
        print(f"❌ ディレクトリが見つかりません: {input_dir}")
        return
    
    # 一括処理の実行
    print("\n" + "=" * 60)
    print("🚀 一括拡張を開始します...")
    
    enhanced_count, skipped_count = enhancer.batch_enhance_captions(input_dir)
    
    if enhanced_count > 0:
        print(f"\n🎯 次のステップ:")
        print(f"1. 拡張されたキャプションを確認: {input_dir}_ink_enhanced/")
        print(f"2. 必要に応じて手動調整")
        print(f"3. Kohya Colabで継続学習を開始")
        print(f"4. 拡張されたキャプションでデータセットを作成")

if __name__ == "__main__":
    main()