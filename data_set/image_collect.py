import requests
from bs4 import BeautifulSoup
import os
import urllib

# スクレイピング対象ページ（人物カテゴリ）
url = "https://www.irasutoya.com/search/label/%E4%BA%BA%E7%89%A9"

# 保存フォルダ
os.makedirs("irasutoya_images", exist_ok=True)

# ページを取得
res = requests.get(url)
soup = BeautifulSoup(res.content, "html.parser")

# imgタグをすべて探す
for img in soup.find_all("img"):
    img_url = img.get("src")
    alt_text = img.get("alt")

    if img_url and alt_text:
        filename = alt_text.replace(" ", "_") + ".png"
        filepath = os.path.join("irasutoya_images", filename)

        # 画像を保存
        urllib.request.urlretrieve(img_url, filepath)
        print(f"保存: {filename} - {alt_text}")
