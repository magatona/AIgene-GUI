# 画像生成機能セットアップガイド

## 概要

AIgeneシステムでは、記事に自動的にAI生成画像を挿入できます。現在、以下のサービスに対応しています：

1. **OpenAI DALL-E 3** (推奨)
2. **Stability AI**
3. **Google Gemini** (実験的)

## クイックスタート

### 1. OpenAI DALL-E 3を使用する場合（推奨）

最も簡単で高品質な画像が生成できます。

#### ステップ1: OpenAI APIキーを取得

1. [OpenAI Platform](https://platform.openai.com/)にアクセス
2. アカウントを作成/ログイン
3. API Keysセクションで新しいキーを作成
4. キーをコピー

#### ステップ2: .envファイルに設定

```env
# OpenAI API Key（既に設定済みの場合はスキップ）
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxx

# 画像生成を有効化
ENABLE_IMAGE_GENERATION=true

# 画像生成サービスを指定（省略可、デフォルトはopenai）
IMAGE_GENERATION_SERVICE=openai

# 1記事あたりの画像数（デフォルトは3）
NUM_IMAGES_PER_ARTICLE=3
```

#### ステップ3: 記事生成

GUIまたはコマンドラインから記事を生成すると、自動的に画像が挿入されます。

```bash
python run_multi_source_wordpress_flow.py "AIの最新トレンド"
```

### 2. Stability AIを使用する場合

より芸術的な画像が生成できます。

#### ステップ1: Stability AI APIキーを取得

1. [Stability AI Platform](https://platform.stability.ai/)にアクセス
2. アカウントを作成
3. API Keysセクションでキーを作成
4. キーをコピー

#### ステップ2: .envファイルに設定

```env
# Stability AI API Key
STABILITY_API_KEY=sk-xxxxxxxxxxxxxxxxxx

# 画像生成を有効化
ENABLE_IMAGE_GENERATION=true

# 画像生成サービスを指定
IMAGE_GENERATION_SERVICE=stability
```

### 3. Google Geminiを使用する場合（実験的）

Gemini APIキーが既にある場合、追加設定なしで使用できます。

```env
# Gemini API Key（既に設定済み）
GEMINI_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxx

# 画像生成を有効化
ENABLE_IMAGE_GENERATION=true

# 画像生成サービスを指定
IMAGE_GENERATION_SERVICE=gemini
```

## 画像生成の仕組み

1. **プロンプト生成**: 記事内容を分析し、適切な画像プロンプトを自動生成
2. **画像生成**: 選択したAIサービスで画像を生成
3. **最適化**: 画像をWordPress用に最適化
4. **挿入**: 記事の適切な位置に画像を自動挿入

## 高度な設定

### 画像数の調整

```env
# 1記事あたりの画像数（1-5推奨）
NUM_IMAGES_PER_ARTICLE=3
```

### 画像スタイルの指定

```env
# 画像スタイル（professional, artistic, minimalist, vibrant）
IMAGE_STYLE=professional
```

### 画像サイズの指定

```env
# 画像サイズ（1024x1024, 1792x1024, 1024x1792）
IMAGE_SIZE=1024x1024
```

## トラブルシューティング

### 画像が生成されない

1. `.env`ファイルで`ENABLE_IMAGE_GENERATION=true`になっているか確認
2. APIキーが正しく設定されているか確認
3. APIキーに十分なクレジットがあるか確認

### 画像の品質が低い

1. `IMAGE_GENERATION_SERVICE=openai`に変更（DALL-E 3が最高品質）
2. `IMAGE_STYLE=professional`を設定

### コストが気になる

- OpenAI DALL-E 3: 約$0.04/画像（1024x1024）
- Stability AI: 約$0.02/画像
- Gemini: 無料（実験的）

1記事3画像の場合、約$0.12（約18円）のコストがかかります。

## GUIから設定

AIgene GUIを使用している場合：

1. GUIを起動: `python src/gui/aigene_complete_gui.py`
2. 「AI画像生成」チェックボックスをON
3. 記事を生成

## コマンドラインから一時的に有効化

```bash
# 一時的に画像生成を有効化
ENABLE_IMAGE_GENERATION=true python run_multi_source_wordpress_flow.py "トピック"
```

## 推奨設定

初めての方には以下の設定を推奨します：

```env
# OpenAI DALL-E 3（高品質・安定）
OPENAI_API_KEY=your_key_here
ENABLE_IMAGE_GENERATION=true
IMAGE_GENERATION_SERVICE=openai
NUM_IMAGES_PER_ARTICLE=3
IMAGE_STYLE=professional
```

## サンプル出力

画像生成が有効な場合、記事には以下のように画像が挿入されます：

```markdown
## AIの最新トレンド

![AI技術の進化](https://your-wordpress.com/wp-content/uploads/2025/10/ai-trends.png)

人工知能技術は急速に進化しています...
```

## まとめ

- **簡単**: `.env`で`ENABLE_IMAGE_GENERATION=true`を設定するだけ
- **高品質**: OpenAI DALL-E 3推奨
- **自動**: 記事生成時に自動的に画像が挿入される
- **コスト**: 1記事約18円（3画像の場合）

画像生成機能を使うことで、記事の視覚的魅力が大幅に向上します！
