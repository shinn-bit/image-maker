import os

class BackgroundEnhancer:
    def __init__(self):
        # 背景制御に特化した要素
        self.background_enhancements = [
            "pure white background", "solid white background", "clean white space",
            "minimalist background", "no background details", "isolated subject",
            "background control", "controlled environment", "clean background",
            "minimal background", "white void background", "empty background",
            "pure white void", "no background elements", "background isolation",
            "clean white backdrop", "minimal white space", "controlled white background"
        ]
        
        # 背景除去の精度向上要素
        self.removal_enhancements = [
            "easy background removal", "clean background separation",
            "clear foreground isolation", "precise background control",
            "background removal optimized", "clean extraction ready",
            "transparent background ready", "background free composition",
            "isolated character design", "high contrast foreground",
            "sharp edge definition", "clean boundary lines",
            "precise outline", "background removal friendly"
        ]
    
    def enhance_caption_for_background_control(self, original_caption):
        """既存のキャプションに背景制御要素を追加"""
        
        # 既存のキャプションに背景制御要素を追加
        enhanced = original_caption + ", " + ", ".join(self.background_enhancements)
        
        # 背景除去の精度向上要素も追加
        enhanced += ", " + ", ".join(self.removal_enhancements)
        
        return enhanced
    
    def batch_enhance_captions(self, input_dir, output_dir=None):
        """フォルダ内の全キャプションファイルを一括拡張"""
        if output_dir is None:
            output_dir = input_dir + "_background_enhanced"
        
        os.makedirs(output_dir, exist_ok=True)
        
        enhanced_count = 0
        skipped_count = 0
        
        print(f" 背景制御用キャプション拡張ツール")
        print(f"📁 入力ディレクトリ: {input_dir}")
        print(f"📁 出力ディレクトリ: {output_dir}")
        print("�� 背景制御要素の追加を開始...")
        print("-" * 60)
        
        for filename in os.listdir(input_dir):
            if filename.endswith('.txt'):
                input_path = os.path.join(input_dir, filename)
                output_path = os.path.join(output_dir, filename)
                
                try:
                    # 元のキャプションを読み込み
                    with open(input_path, 'r', encoding='utf-8') as f:
                        original = f.read().strip()
                    
                    # キャプションを拡張
                    enhanced = self.enhance_caption_for_background_control(original)
                    
                    # 拡張されたキャプションを保存
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(enhanced)
                    
                    enhanced_count += 1
                    print(f"✅ {filename}: 背景制御要素追加完了")
                    
                except Exception as e:
                    print(f"❌ {filename}: エラー - {e}")
                    skipped_count += 1
        
        print("-" * 60)
        print(f"🎉 処理完了!")
        print(f"✅ 拡張成功: {enhanced_count}件")
        print(f"❌ スキップ: {skipped_count}件")
        print(f"📁 出力先: {output_dir}")
        
        return enhanced_count, skipped_count
    
    def create_background_lora_dataset(self, input_dir, output_dir=None):
        """背景LoRA学習用の専用データセットを作成"""
        if output_dir is None:
            output_dir = input_dir + "_background_lora_ready"
        
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"\n🎯 背景LoRA学習用データセット作成中...")
        print(f"📁 入力: {input_dir}")
        print(f"📁 出力: {output_dir}")
        
        # 背景制御に特化した強化要素
        background_lora_enhancements = [
            "pure white background", "solid white background", "clean white space",
            "minimalist background", "no background details", "isolated subject",
            "background control", "controlled environment", "clean background",
            "minimal background", "white void background", "empty background",
            "pure white void", "no background elements", "background isolation",
            "clean white backdrop", "minimal white space", "controlled white background",
            "background removal optimized", "easy background separation",
            "clear foreground isolation", "precise background control",
            "clean extraction ready", "transparent background ready",
            "background free composition", "isolated character design",
            "high contrast foreground", "sharp edge definition",
            "clean boundary lines", "precise outline", "background removal friendly"
        ]
        
        enhanced_count = 0
        skipped_count = 0
        
        for filename in os.listdir(input_dir):
            if filename.endswith('.txt'):
                input_path = os.path.join(input_dir, filename)
                output_path = os.path.join(output_dir, filename)
                
                try:
                    # 元のキャプションを読み込み
                    with open(input_path, 'r', encoding='utf-8') as f:
                        original = f.read().strip()
                    
                    # 背景LoRA用に最適化されたキャプションを作成
                    enhanced = original + ", " + ", ".join(background_lora_enhancements)
                    
                    # 拡張されたキャプションを保存
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(enhanced)
                    
                    enhanced_count += 1
                    print(f"✅ {filename}: 背景LoRA用キャプション作成完了")
                    
                except Exception as e:
                    print(f"❌ {filename}: エラー - {e}")
                    skipped_count += 1
        
        print(f"\n🎉 背景LoRA用データセット作成完了!")
        print(f"✅ 作成成功: {enhanced_count}件")
        print(f"❌ スキップ: {skipped_count}件")
        
        return enhanced_count, skipped_count
    
    def preview_enhancement(self, caption_file):
        """特定のキャプションファイルの拡張結果をプレビュー"""
        try:
            with open(caption_file, 'r', encoding='utf-8') as f:
                original = f.read().strip()
            
            enhanced = self.enhance_caption_for_background_control(original)
            
            print("📝 元のキャプション:")
            print(f"   {original}")
            print("\n🚀 背景制御強化キャプション:")
            print(f"   {enhanced}")
            print(f"\n 文字数: {len(original)} → {len(enhanced)} (+{len(enhanced) - len(original)})")
            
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
    enhancer = BackgroundEnhancer()
    
    # 利用可能なデータセット
    available_datasets = [
        "./data_set/train_images_ink",
        "./data_set/train_images_retro",
        "./data_set/train_images_ink_ink_enhanced"
    ]
    
    print(" 背景制御用キャプション拡張ツール")
    print("=" * 70)
    
    # 利用可能なデータセットの確認
    print("📁 利用可能なデータセット:")
    for i, dataset in enumerate(available_datasets, 1):
        if os.path.exists(dataset):
            print(f"  {i}. ✅ {dataset}")
        else:
            print(f"  {i}. ❌ {dataset} (存在しません)")
    
    # 最初に存在するデータセットを選択
    input_dir = None
    for dataset in available_datasets:
        if os.path.exists(dataset):
            input_dir = dataset
            break
    
    if input_dir is None:
        print("\n❌ 利用可能なデータセットが見つかりません")
        return
    
    print(f"\n🎯 選択されたデータセット: {input_dir}")
    
    # 統計情報の表示
    enhancer.show_statistics(input_dir)
    
    # 一括処理の実行
    print("\n" + "=" * 70)
    print("🚀 背景制御要素の一括追加を開始します...")
    
    # 通常の背景制御強化
    enhanced_count, skipped_count = enhancer.batch_enhance_captions(input_dir)
    
    if enhanced_count > 0:
        print(f"\n🎯 通常の背景制御強化完了!")
        print(f"📁 出力先: {input_dir}_background_enhanced/")
        
        # 背景LoRA学習用データセットの作成
        print(f"\n🚀 背景LoRA学習用データセットを作成しますか？")
        print(f"これにより、背景制御に特化したLoRA学習が可能になります")
        
        # 背景LoRA用データセットの作成
        lora_enhanced_count, lora_skipped_count = enhancer.create_background_lora_dataset(input_dir)
        
        if lora_enhanced_count > 0:
            print(f"\n🎯 次のステップ:")
            print(f"1. 通常強化キャプション: {input_dir}_background_enhanced/")
            print(f"2. 背景LoRA用キャプション: {input_dir}_background_lora_ready/")
            print(f"3. 背景LoRAの学習を開始")
            print(f"4. 背景制御の精度向上を確認")
            print(f"\n💡 背景LoRA学習のコツ:")
            print(f"   - 学習率を低めに設定 (1e-4 〜 1e-5)")
            print(f"   - より長い学習時間 (1000-2000 steps)")
            print(f"   - 背景制御に特化したプロンプトでテスト")

if __name__ == "__main__":
    main()