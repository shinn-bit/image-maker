# 🤝 貢献ガイドライン

このプロジェクトへの貢献をありがとうございます！

## 🚀 貢献の方法

### バグレポート

1. **既存のIssues**を確認
2. **新しいIssue**を作成
3. **詳細な情報**を提供：
   - 実行環境
   - エラーメッセージ
   - 再現手順

### 機能追加

1. **Issue**で提案を議論
2. **Fork**してブランチを作成
3. **プルリクエスト**を送信

## 📝 開発環境のセットアップ

### 必要な環境

- Python 3.9+
- CUDA対応GPU（推奨）
- 8GB以上のRAM

### セットアップ手順

```bash
# リポジトリをクローン
git clone https://github.com/your-username/ai-image-generator.git
cd ai-image-generator

# 仮想環境を作成
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存関係をインストール
pip install -r colab_optimized/requirements.txt

# 開発用依存関係をインストール
pip install pytest black flake8
```

## 🎨 コーディング規約

### Python

- **PEP 8**に準拠
- **Black**でフォーマット
- **型ヒント**を使用
- **docstring**を記述

```python
def generate_image(
    prompt: str, 
    num_images: int = 1
) -> List[PIL.Image.Image]:
    """
    画像を生成する
    
    Args:
        prompt: プロンプト
        num_images: 生成する画像数
        
    Returns:
        生成された画像のリスト
    """
    pass
```

### コミットメッセージ

```
feat: 新機能を追加
fix: バグを修正
docs: ドキュメントを更新
style: コードスタイルを修正
refactor: リファクタリング
test: テストを追加
```

## 🧪 テスト

### テストの実行

```bash
# 全テストを実行
pytest

# 特定のテストを実行
pytest tests/test_image_pipeline.py

# カバレッジを確認
pytest --cov=colab_optimized
```

### テストの追加

新しい機能には必ずテストを追加してください：

```python
def test_generate_image():
    """画像生成のテスト"""
    pipeline = ImageGenerationPipeline()
    images = pipeline.generate_images("test prompt", 1)
    assert len(images) == 1
    assert isinstance(images[0], PIL.Image.Image)
```

## 📚 ドキュメント

### READMEの更新

- 新機能の説明を追加
- 使用例を更新
- トラブルシューティングを追加

### コードコメント

```python
# 複雑な処理にはコメントを追加
def complex_algorithm():
    # ステップ1: データの前処理
    processed_data = preprocess(data)
    
    # ステップ2: 機械学習モデルの実行
    result = model.predict(processed_data)
    
    return result
```

## 🔄 プルリクエストの流れ

### 1. ブランチの作成

```bash
git checkout -b feature/new-feature
```

### 2. 変更の実装

- 機能を実装
- テストを追加
- ドキュメントを更新

### 3. テストの実行

```bash
# コードフォーマット
black .

# リントチェック
flake8 .

# テスト実行
pytest
```

### 4. プルリクエストの作成

- **明確なタイトル**
- **詳細な説明**
- **関連するIssue**をリンク

## 🎯 貢献できる分野

### コード

- バグ修正
- 新機能追加
- パフォーマンス改善
- リファクタリング

### ドキュメント

- READMEの改善
- 使用例の追加
- トラブルシューティング
- 翻訳

### テスト

- ユニットテスト
- 統合テスト
- エッジケースのテスト

### デザイン

- UI/UXの改善
- ロゴの作成
- スクリーンショット
- 動画チュートリアル

## 📞 サポート

質問や提案がある場合：

- **GitHub Discussions**で議論
- **Discord**でチャット
- **Email**で連絡

## 🏆 貢献者の認証

貢献者には以下の方法で認証します：

- **CONTRIBUTORS.md**に名前を追加
- **GitHub**の貢献者として表示
- **リリースノート**で言及

---

**🎨 一緒に素晴らしいAI画像生成アプリを作りましょう！**
