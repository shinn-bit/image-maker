import os

# フォルダのパスを指定（例：画像があるフォルダ）
folder_path = "C:/Users/1107s/OneDrive/デスクトップ/python/sd-lora/train_images_ink"

# キャプション内容（共通文）
caption_text = "illustration of a person, ink-style, black and white sketch, line art, white background"

# 対象とする画像拡張子
image_extensions = [".jpg", ".jpeg", ".png"]

# フォルダ内のファイルを確認
for filename in os.listdir(folder_path):
    name, ext = os.path.splitext(filename)
    if ext.lower() in image_extensions:
        txt_path = os.path.join(folder_path, f"{name}.txt")
        # すでにtxtがある場合はスキップ
        if not os.path.exists(txt_path):
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(caption_text)
            print(f"Created: {txt_path}")
        else:
            print(f"Skipped (already exists): {txt_path}")
