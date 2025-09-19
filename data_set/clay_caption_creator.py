import os

class ClayCaptionCreator:
    def __init__(self):
        # clay.mdから読み込んだプロンプト（25個）
        self.clay_prompts = [
            "3D clay illustration of a young woman holding a laptop, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a man using a smartphone, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a student carrying books, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a businesswoman holding a coffee cup, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a man sitting at a desk with a computer, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a teacher pointing at a book, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a designer with a tablet and stylus, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a student writing in a notebook, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a man wearing glasses and reading a document, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a woman giving a presentation with a clipboard, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a programmer typing on a laptop, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a student carrying a backpack and holding a notebook, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a man in a suit holding a tablet, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a woman sitting with a smartphone in hand, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a teacher holding chalk and a book, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a woman carrying a folder and pen, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a businessman holding a briefcase and a document, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a young man listening to headphones while using a laptop, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a woman writing on a clipboard, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a student holding a graduation cap and diploma, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a man drinking coffee while reading a book, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a woman working on a desktop computer, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a teacher raising a book in one hand, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a businesswoman holding a pen and notebook, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background",
            "3D clay illustration of a man giving a presentation with a laptop in hand, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background"
        ]
    
    def create_captions(self, image_dir, output_dir=None):
        """画像に対応するキャプションファイルを作成"""
        if output_dir is None:
            output_dir = image_dir
        
        print(f"🎨 3Dクレイ風用キャプションファイル作成中...")
        print(f"📁 画像ディレクトリ: {image_dir}")
        print(f"📁 出力ディレクトリ: {output_dir}")
        print(f"📊 プロンプト数: {len(self.clay_prompts)}")
        print(f"📊 画像数: 100枚")
        print("-" * 60)
        
        created_count = 0
        skipped_count = 0
        
        for i in range(1, 101):  # 1.png 〜 100.png
            # プロンプト番号を計算（1-4 → プロンプト1, 5-8 → プロンプト2, ...）
            prompt_index = (i - 1) // 4
            
            if prompt_index < len(self.clay_prompts):
                caption = self.clay_prompts[prompt_index]
                
                # キャプションファイルを作成
                caption_file = os.path.join(output_dir, f"{i}.txt")
                
                try:
                    with open(caption_file, 'w', encoding='utf-8') as f:
                        f.write(caption)
                    
                    created_count += 1
                    print(f"✅ {i}.txt: プロンプト{prompt_index + 1}のキャプション作成")
                    
                except Exception as e:
                    print(f"❌ {i}.txt: エラー - {e}")
                    skipped_count += 1
            else:
                print(f"⚠️ {i}.png: プロンプトが不足しています")
                skipped_count += 1
        
        print("-" * 60)
        print(f"🎉 キャプションファイル作成完了!")
        print(f"✅ 作成成功: {created_count}件")
        print(f"❌ スキップ: {skipped_count}件")
        print(f"📁 出力先: {output_dir}")
        
        return created_count, skipped_count
    
    def show_mapping_preview(self):
        """対応関係のプレビューを表示"""
        print("📋 画像とプロンプトの対応関係プレビュー:")
        print("-" * 60)
        
        for i in range(1, 21):  # 最初の20枚の対応関係を表示
            prompt_index = (i - 1) // 4
            if prompt_index < len(self.clay_prompts):
                prompt_preview = self.clay_prompts[prompt_index][:50] + "..."
                print(f"{i:2d}.png → プロンプト{prompt_index + 1:2d}: {prompt_preview}")
        
        print("...")
        print("97-100.png → プロンプト25: 3D clay illustration of a man giving a presentation...")
        print("-" * 60)
    
    def verify_captions(self, image_dir):
        """作成されたキャプションファイルの検証"""
        print("🔍 キャプションファイルの検証中...")
        
        txt_files = [f for f in os.listdir(image_dir) if f.endswith('.txt')]
        png_files = [f for f in os.listdir(image_dir) if f.endswith('.png')]
        
        print(f"📄 テキストファイル数: {len(txt_files)}")
        print(f"🖼️ 画像ファイル数: {len(png_files)}")
        
        if len(txt_files) == len(png_files):
            print("✅ 画像とキャプションファイルの数が一致しています")
        else:
            print("⚠️ 画像とキャプションファイルの数が一致していません")
        
        # サンプルキャプションの表示
        if txt_files:
            sample_file = os.path.join(image_dir, txt_files[0])
            try:
                with open(sample_file, 'r', encoding='utf-8') as f:
                    sample_content = f.read().strip()
                print(f"\n📝 サンプルキャプション ({txt_files[0]}):")
                print(f"   {sample_content}")
            except Exception as e:
                print(f"❌ サンプルファイル読み込みエラー: {e}")

def main():
    creator = ClayCaptionCreator()
    
    # 入力ディレクトリの設定
    image_dir = "./data_set/train_3d"
    
    print("🎨 3Dクレイ風用キャプションファイル作成ツール")
    print("=" * 70)
    
    # 対応関係のプレビュー
    creator.show_mapping_preview()
    
    # ディレクトリの存在確認
    if not os.path.exists(image_dir):
        print(f"❌ ディレクトリが見つかりません: {image_dir}")
        return
    
    # キャプションファイルの作成
    print("\n" + "=" * 70)
    print("🚀 キャプションファイルの作成を開始します...")
    
    created_count, skipped_count = creator.create_captions(image_dir)
    
    if created_count > 0:
        print(f"\n🎯 次のステップ:")
        print(f"1. 作成されたキャプションファイルを確認: {image_dir}/")
        print(f"2. 必要に応じて手動調整")
        print(f"3. 3Dクレイ風LoRAの学習を開始")
        print(f"4. 学習完了後にmain.pyに統合")
        
        # 検証の実行
        print(f"\n" + "=" * 70)
        creator.verify_captions(image_dir)

if __name__ == "__main__":
    main()

