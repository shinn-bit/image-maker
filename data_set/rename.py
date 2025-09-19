import os

# フォルダのパス（変更してください）
folder_path = "pC:/Users/1107s/OneDrive/デスクトップ/python/image_maker/input_images"

# 対象の拡張子（必要に応じて拡張）
image_extensions = [".jpg", ".jpeg", ".png"]

# フォルダ内のファイルを取得・フィルター
files = [f for f in os.listdir(folder_path) if os.path.splitext(f)[1].lower() in image_extensions]
files.sort()  # アルファベット順で固定順に

# リネーム処理
for idx, filename in enumerate(files, start=1):
    ext = os.path.splitext(filename)[1].lower()
    new_name = f"{idx:04d}{ext}"
    src = os.path.join(folder_path, filename)
    dst = os.path.join(folder_path, new_name)
    os.rename(src, dst)
    print(f"{filename} → {new_name}")
