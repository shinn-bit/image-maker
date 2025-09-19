# 🚀 セットアップガイド

## 📋 前提条件

- Google Colabアカウント
- Google Colab Pro（推奨）
- 基本的なPython知識

## 🔧 セットアップ手順

### ステップ1: ファイルのダウンロード

1. [リリースページ](https://github.com/your-username/ai-image-generator/releases/latest)にアクセス
2. 以下のファイルをダウンロード：
   - `colab_package_optimized.zip` - メインパッケージ
   - `AI_Image_Generator_Colab.ipynb` - Colabノートブック

### ステップ2: Google Colabでの実行

#### 2.1 ノートブックを開く

**方法1: ダウンロードしたノートブックを使用（推奨）**
1. ダウンロードした `AI_Image_Generator_Colab.ipynb` を[Google Colab](https://colab.research.google.com/)で開く
2. 「ファイル」→「ノートブックをアップロード」でノートブックをアップロード

**方法2: 新しいノートブックを作成**
1. [Google Colab](https://colab.research.google.com/)にアクセス
2. 「新しいノートブック」を作成

#### 2.2 ファイルのアップロード

```python
# セル1: ファイルアップロード
from google.colab import files
uploaded = files.upload()
```

1. `colab_package_optimized.zip` を選択してアップロード

#### 2.3 ZIPファイルの解凍

```python
# セル2: ZIPファイルの解凍
import zipfile
import os

# ZIPファイルを解凍
with zipfile.ZipFile('colab_package_optimized.zip', 'r') as zip_ref:
    zip_ref.extractall('.')

# 解凍されたファイルを確認
os.listdir('.')
```

#### 2.4 依存関係のインストール

```python
# セル3: 依存関係のインストール
!pip install -r colab_package_optimized/requirements.txt
```

#### 2.5 環境セットアップ

```python
# セル4: 環境セットアップ
!cd colab_package_optimized && python setup_colab.py
```

#### 2.6 アプリケーション起動

```python
# セル5: アプリケーション起動
!cd colab_package_optimized && python main.py
```

### ステップ3: アプリケーションの使用

1. 出力されたURLをクリック
2. WebUIが開きます
3. プロンプトを入力して画像生成を開始

## ⚡ 高速セットアップ（ワンクリック）

以下のコードを1つのセルにコピー&ペーストして実行：

```python
# ワンクリックセットアップ
import os
import zipfile
import subprocess

# 1. ファイルアップロード
from google.colab import files
print("📁 colab_package_optimized.zip をアップロードしてください...")
uploaded = files.upload()

# 2. ZIPファイルの解凍
print("📦 ZIPファイルを解凍中...")
with zipfile.ZipFile('colab_package_optimized.zip', 'r') as zip_ref:
    zip_ref.extractall('.')

# 3. 依存関係のインストール
print("📚 依存関係をインストール中...")
subprocess.run(['pip', 'install', '-r', 'colab_package_optimized/requirements.txt'], check=True)

# 4. 環境セットアップ
print("🔧 環境をセットアップ中...")
subprocess.run(['python', 'setup_colab.py'], cwd='colab_package_optimized', check=True)

# 5. アプリケーション起動
print("🚀 アプリケーションを起動中...")
subprocess.run(['python', 'main.py'], cwd='colab_package_optimized')
```

## 🔍 トラブルシューティング

### メモリ不足エラー

```python
# メモリ使用量を確認
import psutil
print(f"使用可能メモリ: {psutil.virtual_memory().available / (1024**3):.1f} GB")
```

### GPUが認識されない

```python
# GPUの確認
import torch
print(f"CUDA利用可能: {torch.cuda.is_available()}")
print(f"GPU数: {torch.cuda.device_count()}")
```

### 依存関係のエラー

```python
# 依存関係の再インストール
!pip install --upgrade torch torchvision torchaudio
!pip install --upgrade diffusers transformers accelerate
```

## 📱 モバイルでの使用

1. Google Colabアプリをインストール
2. ノートブックを開く
3. アプリケーションを起動
4. ブラウザでWebUIにアクセス

## 🎯 最適化のヒント

### パフォーマンス向上

- **GPUランタイム**を使用
- **Colab Pro**にアップグレード
- **画像数**を1-2枚に制限

### メモリ節約

- **不要なセル**を削除
- **変数をクリア**する
- **定期的に再起動**する

```python
# メモリクリア
import gc
gc.collect()
torch.cuda.empty_cache()
```

## 📞 サポート

問題が発生した場合：

1. **GitHub Issues**で報告
2. **エラーメッセージ**をコピー
3. **実行環境**の情報を提供

---

**🎨 素晴らしいAI画像生成をお楽しみください！**
