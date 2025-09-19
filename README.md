# 🎨 AI画像生成アプリ (Colab版)

Stable Diffusion + LoRA + ControlNet を使用した高品質なAI画像生成アプリケーションです。

## ✨ 特徴

- **🎨 4種類のLoRAスタイル**: Vector、Ink、Pastel、デフォルト
- **🕺 厳選10種類のポーズ**: 事前に厳選されたポーズから選択
- **⚡ Colab最適化**: Google Colab Pro GPUで高速実行
- **🎯 簡単操作**: 直感的なWebUI
- **📱 レスポンシブ**: モバイル対応

## 🚀 クイックスタート

### 1. ファイルのダウンロード

#### パッケージファイル
[![Download](https://img.shields.io/badge/Download-colab_package_optimized.zip-blue?style=for-the-badge&logo=github)](https://github.com/your-username/ai-image-generator/releases/latest/download/colab_package_optimized.zip)

#### Colabノートブック
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/your-username/ai-image-generator/blob/main/AI_Image_Generator_Colab.ipynb)

[![Download](https://img.shields.io/badge/Download-AI_Image_Generator_Colab.ipynb-green?style=for-the-badge&logo=jupyter)](https://github.com/your-username/ai-image-generator/releases/latest/download/AI_Image_Generator_Colab.ipynb)

### 2. Google Colabで実行

#### 方法1: ノートブックを直接開く（推奨）
1. **Colabノートブック**をクリックしてGoogle Colabで開く
2. **パッケージファイル**をアップロード
3. **セルを順番に実行**

#### 方法2: 手動セットアップ
1. **Google Colab** を開く
2. **ファイル** → **アップロード** で `colab_package_optimized.zip` をアップロード
3. **ZIPファイルを解凍**
4. **`colab_notebook.ipynb`** を開いて実行

```python
# セル1: 依存関係のインストール
!pip install -r requirements.txt

# セル2: 環境セットアップ
!python setup_colab.py

# セル3: アプリケーション起動
!python main.py
```

## 📖 使用方法

### 基本的な画像生成

1. **プロンプト入力**: 生成したい画像の説明を入力
2. **スタイル選択**: LoRAスタイルを選択（Vector、Ink、Pastel、デフォルト）
3. **ポーズ選択**: 厳選された10種類のポーズから選択
4. **詳細設定**: 画像数、ネガティブプロンプト、強度調整
5. **生成実行**: 「🎨 画像生成」ボタンをクリック

### パラメータ説明

| パラメータ | 説明 | 推奨値 |
|-----------|------|--------|
| **LoRA強度** | スタイルの適用強度 | 0.8 |
| **ControlNet強度** | ポーズの適用強度 | 0.8 |
| **画像数** | 同時生成する画像数 | 1-4枚 |

## 🎨 利用可能なスタイル

### LoRAスタイル

| スタイル | 説明 | 特徴 |
|---------|------|------|
| **Vector** | フラットベクターイラスト | シンプルで洗練されたデザイン |
| **Ink** | モノクロ線画 | アーティスティックな線画風 |
| **Pastel** | パステルイラスト | 優しく温かみのある色調 |
| **デフォルト** | 標準的なアニメ風 | バランスの取れた表現 |

### ポーズ

厳選された10種類のポーズから選択可能：
- 立位ポーズ（3種類）
- 座りポーズ（3種類）
- アクションポーズ（2種類）
- リラックスポーズ（2種類）

## 🔧 システム要件

### 推奨環境

- **Google Colab Pro** (GPU: T4以上推奨)
- **RAM**: 12GB以上
- **ストレージ**: 5GB以上の空き容量

### 必要なライブラリ

```
torch>=2.0.0
diffusers>=0.21.0
transformers>=4.30.0
accelerate>=0.20.0
gradio>=3.40.0
pillow>=9.5.0
numpy>=1.24.0
```

## 📁 プロジェクト構造

```
colab_package_optimized/
├── main.py                 # メインアプリケーション
├── image_pipeline.py       # 画像生成パイプライン
├── ui_components.py        # UIコンポーネント
├── lora_manager.py         # LoRA管理
├── setup_colab.py          # Colab環境セットアップ
├── requirements.txt        # 依存関係
├── colab_notebook.ipynb    # Colab実行用ノートブック
├── selected_poses/         # 厳選ポーズ画像
├── pose_references/        # ポーズ参照画像
├── lora_references/        # LoRA参照画像
└── lora/                   # LoRAモデルファイル
```

## 🎯 使用例

### 例1: アニメキャラクター生成

```
プロンプト: "beautiful anime girl, red hair, blue eyes, school uniform"
スタイル: Vector
ポーズ: ポーズ 001
```

### 例2: アーティスティックな線画

```
プロンプト: "mysterious character, dark atmosphere, detailed lineart"
スタイル: Ink
ポーズ: ポーズ 005
```

### 例3: パステル調イラスト

```
プロンプト: "cute animal, soft colors, dreamy atmosphere"
スタイル: Pastel
ポーズ: ポーズ 008
```

## 🐛 トラブルシューティング

### よくある問題

**Q: メモリ不足エラーが発生する**
A: Google Colab Proにアップグレードするか、画像数を1枚に減らしてください。

**Q: ポーズが反映されない**
A: ControlNet強度を0.8以上に設定してください。

**Q: LoRAスタイルが適用されない**
A: LoRA強度を0.6以上に設定してください。

**Q: 生成速度が遅い**
A: GPUランタイムが有効になっているか確認してください。

## 📝 ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## 🤝 貢献

プルリクエストやイシューの報告を歓迎します！

## 📞 サポート

問題が発生した場合は、GitHubのIssuesページで報告してください。

---

**🎨 素晴らしいAI画像を生成してください！**
