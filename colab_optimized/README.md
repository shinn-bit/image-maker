# AI画像生成アプリ - Google Colab版

## 🚀 概要

このアプリケーションは、Google Colab環境でAI画像生成を行うための最適化されたバージョンです。

## 📁 ファイル構成

```
colab_optimized/
├── main.py              # メインアプリケーション
├── image_pipeline.py    # 画像生成パイプライン
├── ui_components.py     # UI関連コンポーネント
├── lora_manager.py      # LoRA管理
├── setup_colab.py       # Colab用セットアップスクリプト
└── README.md           # このファイル
```

## 🛠️ セットアップ手順

### 1. 必要なファイルのアップロード

Colab環境に以下のファイルをアップロードしてください：

- `colab_optimized/` フォルダ内のすべてのファイル
- `lora/` フォルダ（LoRAモデル）
- `processed_poses/` フォルダ（ポーズ画像）

### 2. セットアップスクリプトの実行

```python
# セットアップスクリプトを実行
!python setup_colab.py
```

### 3. アプリケーションの起動

```python
# メインアプリケーションを起動
!python main.py
```

## 🎨 機能

### スタイル選択
- **None**: デフォルトスタイル
- **Vector**: フラットベクターイラスト
- **Ink**: モノクロ線画
- **Pastel**: パステルイラスト
- **Clay**: 3Dクレイ風

### ポーズ制御
- 282種類のポーズ画像から選択
- ControlNetによる正確なポーズ制御

### 詳細設定
- 画像数: 1-4枚
- LoRA強度: 0.1-1.0
- ControlNet強度: 0.1-1.5
- ネガティブプロンプト

## 🔧 Colab最適化機能

### メモリ最適化
- 遅延読み込み
- 自動メモリクリーンアップ
- キャッシュサイズ調整

### パフォーマンス最適化
- GPU最適化
- 並列処理制御
- 進捗表示

### エラーハンドリング
- 詳細なエラーメッセージ
- 自動復旧機能
- ログ記録

## 📊 システム要件

### 推奨環境
- **GPU**: T4, L4, A100 (推奨)
- **メモリ**: 12GB以上
- **ストレージ**: 5GB以上

### 最小環境
- **GPU**: なし（CPU実行）
- **メモリ**: 8GB以上
- **ストレージ**: 3GB以上

## 🚨 トラブルシューティング

### よくある問題

#### 1. メモリ不足エラー
```python
# メモリクリーンアップを実行
import torch
import gc
torch.cuda.empty_cache()
gc.collect()
```

#### 2. モデル読み込みエラー
```python
# インターネット接続を確認
!ping -c 3 huggingface.co
```

#### 3. ポーズ画像が見つからない
```python
# ポーズ画像の存在確認
import os
print("ポーズ画像数:", len(os.listdir("processed_poses")))
```

## 📝 使用方法

### 基本的な使用手順

1. **プロンプト入力**: 生成したい画像の説明を入力
2. **スタイル選択**: 希望するスタイルを選択
3. **ポーズ選択**: 希望するポーズを選択（任意）
4. **詳細設定**: 必要に応じて設定を調整
5. **生成実行**: 「画像生成」ボタンをクリック

### プロンプトの例

```
# ベーシック
beautiful anime girl, red hair, blue eyes

# 詳細
cute anime character, long silver hair, green eyes, school uniform, sitting pose

# ネガティブプロンプト
blurry, low quality, bad anatomy, extra limbs
```

## 🔄 アップデート

新しいバージョンがリリースされた場合：

1. 新しいファイルをダウンロード
2. 既存のファイルを置き換え
3. セットアップスクリプトを再実行

## 📞 サポート

問題が発生した場合：

1. ログファイルを確認 (`logs/` フォルダ)
2. エラーメッセージを記録
3. システム情報を確認

## 📄 ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## 🙏 謝辞

- Stable Diffusion
- ControlNet
- Diffusers
- Gradio
- Google Colab
