# AIgene GUI - 全AIプロンプト完全版

**生成日時**: 2025年11月20日  
**プログラム**: AIgene GUI  
**使用モデル**: Gemini 3 Pro Preview (gemini-3-pro-preview) + フォールバック

---

## 📋 プロンプト一覧

このフォルダには、AIgene GUIで使用されているすべてのAIプロンプトの完全版が含まれています。

### 1. 記事生成プロンプト（8種類）

#### 通常版（4種類）

| # | ファイル名 | 対象 | 文字数 | 特徴 |
|---|-----------|------|--------|------|
| 01 | `01_AI_BLOG_PROMPT.txt` | AI技術、商品レビュー、ライフハック | 3000文字以上 | フレンドリーで親しみやすい、客観的表現重視 |
| 02 | `02_GAMING_BLOG_PROMPT.txt` | ゲーム紹介、攻略、デバイスレビュー | 3000文字以上 | ゲーマー目線、実用性重視、具体的指標 |
| 03 | `03_NOTE_BLOG_PROMPT.txt` | 汎用的な記事、悩み解決 | 2000文字以上 | 親しみやすく読みやすい、初心者向け |
| 04 | `04_LIFESTYLE_BLOG_PROMPT.txt` | 節約、お得情報、生活の知恵 | 2000〜3000文字 | 中学生でも理解できる語彙、具体的な数字 |

#### 創造的自由度版（4種類）🎨

| # | ファイル名 | 対象 | 文字数 | 特徴 |
|---|-----------|------|--------|------|
| 01C | `01_AI_BLOG_PROMPT_CREATIVE.txt` | AI技術（創造的） | 2800〜3500文字 | 型にはまらない展開、予測不可能な切り口、独創的表現 |
| 02C | `02_GAMING_BLOG_PROMPT_CREATIVE.txt` | ゲーム（創造的） | 2800〜3500文字 | ゲーム文化の深掘り、哲学的考察、ストーリーテリング |
| 03C | `03_NOTE_BLOG_PROMPT_CREATIVE.txt` | Note（創造的） | 2000〜3000文字 | 内省的エッセイ、詩的表現、対話形式 |
| 04C | `04_LIFESTYLE_BLOG_PROMPT_CREATIVE.txt` | ライフスタイル（創造的） | 2800〜3500文字 | 科学的探求、文化的考察、哲学的問い |

### 2. プロンプトパターン（3種類 + 6種類）

| # | ファイル名 | パターン | 文字数 | 特徴 |
|---|-----------|---------|--------|------|
| 05 | `05_PSYCHOLOGY_PATTERN_PROMPT.txt` | 心理学活用 | 3000文字以上 | 心理学・認知科学のテクニックで読者を引き込む |
| 06 | `06_DETAILED_PATTERN_PROMPT.txt` | 詳細解説 | 4000文字以上 | 技術的な詳細まで踏み込んだ深い解説 |
| 07 | `07_HOWTO_PATTERN_PROMPT.txt` | ハウツー | 3000文字以上 | 実践的な手順を詳しく解説 |

**その他のパターン（PromptManager内）:**
- 標準パターン (STANDARD)
- カジュアルパターン (CASUAL)
- プロフェッショナルパターン (PROFESSIONAL)
- ストーリーテリングパターン (STORYTELLING)
- リスト形式パターン (LISTICLE)
- 比較・レビューパターン (COMPARISON)

### 3. 商品関連プロンプト（2種類）

| # | ファイル名 | 目的 | 出力 |
|---|-----------|------|------|
| 08 | `08_INLINE_PRODUCT_DETECTION_PROMPT.txt` | 記事本文から商品名を抽出 | JSON（商品名、位置、信頼度、検索クエリ） |
| 09 | `09_AFFILIATE_PRODUCT_RECOMMENDATION_PROMPT.txt` | 記事に合う商品を5つ提案 | JSON（商品名、説明、特徴） |

### 4. 品質向上プロンプト（1種類）

| # | ファイル名 | 目的 | 出力 |
|---|-----------|------|------|
| 10 | `10_ORIGINALITY_ENHANCEMENT_PROMPT.txt` | 競合にない独自の視点を生成 | JSON（5つの独自視点） |

---

## 📊 統計情報

| カテゴリ | プロンプト数 | ファイル数 |
|---------|------------|-----------|
| 記事生成（通常版） | 4 | 4 |
| 記事生成（創造的版）🎨 | 4 | 4 |
| プロンプトパターン | 9 | 3 |
| 商品関連 | 2 | 2 |
| 品質向上 | 1 | 1 |
| **合計** | **20** | **14** |

---

## 🎯 プロンプトの共通特徴

### 1. JSON出力形式
すべてのプロンプトがJSON形式で構造化されたデータを出力します。

### 2. 誠実性重視
- ❌ 架空の体験談や測定データを禁止
- ✅ 公開情報とスペックに基づく客観的表現

### 3. バランスの取れた視点
- メリット・デメリット両方を記載
- 代替案や他の選択肢も提示
- 個人差や注意点を明記

### 4. SEO最適化
- タイトル（最大60文字）
- スラッグ（英数字とハイフン）
- メタディスクリプション（最大160文字）

### 5. 読みやすさ重視
- 適切な見出し構造
- 3-4行ごとに改行
- 箇条書きの活用
- 重要ポイントの強調

## 🎨 創造的自由度版プロンプトの特徴

### 通常版との違い

| 特徴 | 通常版 | 創造的自由度版 🎨 |
|------|--------|-----------------|
| 構成 | 定型的（導入→本文→まとめ） | 自由（型にはまらない展開） |
| 切り口 | 予測可能 | 予測不可能、独創的 |
| トーン | 一定 | 柔軟（カジュアル、詩的、哲学的など） |
| 情報の深さ | バランス型 | 深掘り型（文化、心理、哲学） |
| 表現 | 標準的 | 独創的（比喩、ストーリー、対話） |
| アフィリエイト | 記事内に配置可 | 記事の最後のみ（まとめの後） |

### 創造的版の執筆哲学

**AIブログ（創造的版）**
- 技術の背後にある思想や人間とAIの関係性を深掘り
- 逆説的アプローチ、未来予測、哲学的考察

**ゲーミングブログ（創造的版）**
- ゲームは文化であり芸術であるという視点
- ゲームデザイン分析、プレイヤー心理、文化的考察

**Noteブログ（創造的版）**
- 個人の声を大切に、読者との対話を重視
- 内省的エッセイ、詩的表現、ストーリーテリング

**ライフスタイルブログ（創造的版）**
- 人生の質を高める本質的な知恵を伝える
- 科学的探求、文化的考察、心理学的視点

### アフィリエイト配置の変更

**通常版**: 記事本文中にも配置可能  
**創造的版**: 記事の最後（まとめの後）のみ

```markdown
## まとめ
（記事の総括）

---

## 関連商品・おすすめアイテム
（ここにアフィリエイト商品を配置）
```

この変更により、記事の本質的な価値を損なわず、読者体験を最優先にしています。

---

## 🔧 使用方法

### 記事生成プロンプトの使用

```python
from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator

# 通常版プロンプト
generator = GeminiArticleGenerator(blog_type="ai")
result = generator.generate_article("AIの最新トレンド")

# 創造的自由度版プロンプト 🎨
generator = GeminiArticleGenerator(blog_type="ai")
result = generator.generate_article("AIの最新トレンド", use_creative_prompt=True)

# ゲーミングブログ（通常版）
generator = GeminiArticleGenerator(blog_type="gaming")
result = generator.generate_article("FPS上達のコツ")

# ゲーミングブログ（創造的版）🎨
generator = GeminiArticleGenerator(blog_type="gaming")
result = generator.generate_article("FPS上達のコツ", use_creative_prompt=True)

# note（通常版）
generator = GeminiArticleGenerator(blog_type="note")
result = generator.generate_article("時間管理術")

# note（創造的版）🎨
generator = GeminiArticleGenerator(blog_type="note")
result = generator.generate_article("時間管理術", use_creative_prompt=True)

# ライフスタイル（通常版）
generator = GeminiArticleGenerator(blog_type="lifestyle")
result = generator.generate_article("節約テクニック")

# ライフスタイル（創造的版）🎨
generator = GeminiArticleGenerator(blog_type="lifestyle")
result = generator.generate_article("節約テクニック", use_creative_prompt=True)
```

### プロンプトパターンの使用

```python
from src.prompts.prompt_manager import PromptManager, PromptPattern

manager = PromptManager(blog_type="ai")

# 心理学パターン
prompt = manager.build_prompt(
    topic="ChatGPTの活用法",
    pattern=PromptPattern.PSYCHOLOGY
)

# 詳細解説パターン
prompt = manager.build_prompt(
    topic="機械学習の基礎",
    pattern=PromptPattern.DETAILED
)

# ハウツーパターン
prompt = manager.build_prompt(
    topic="Pythonの始め方",
    pattern=PromptPattern.HOWTO
)
```

### インライン商品リンクの使用

```python
from src.utils.inline_product_linker import InlineProductLinker

linker = InlineProductLinker(
    api_key=os.getenv("GEMINI_API_KEY"),
    partner_tag=os.getenv("AMAZON_PARTNER_TAG")
)

# 記事本文に商品リンクを適用
linked_content, count = linker.apply_inline_links(article_content)
print(f"{count}個の商品名にリンクを適用しました")
```

### アフィリエイト商品推薦の使用

```python
from src.utils.affiliate_helper import select_affiliate_product

recommendation = select_affiliate_product(
    article_title="AIツールの比較",
    article_body=article_content,
    blog_type="ai",
    top_n=5
)

if recommendation:
    print(f"推薦商品: {recommendation.product.name}")
    print(f"リンク: {recommendation.link_url}")
```

### 独自性強化の使用

```python
from src.quality.originality_enhancer import OriginalityEnhancer

enhancer = OriginalityEnhancer(provider="gemini")

# 独自の視点を生成
unique_angles = enhancer.generate_unique_angles(
    topic="AIの活用法",
    competitors=competitor_list
)

# オリジナリティスコアを算出
score = enhancer.calculate_originality_score(
    content=article_content,
    similarity_results=similarity_results,
    unique_angles=unique_angles
)

print(f"オリジナリティスコア: {score.total_score:.1f}点 (グレード: {score.grade})")
```

---

## 🚀 最新の変更

**2025年12月9日**
- ✅ 創造的自由度版プロンプトを全ジャンルに追加 🎨
- ✅ アフィリエイト商品を記事の最後（まとめの後）のみに配置
- ✅ 型にはまらない展開、予測不可能な切り口を実現
- ✅ 本物志向の記事生成を可能に

**2025年11月20日**
- ✅ Gemini 3 Pro Preview (`gemini-3-pro-preview`) を第1優先モデルに設定
- ✅ Gemini 2.5 Pro をフォールバックモデルとして追加
- ✅ すべてのGemini関連モジュールで最新モデルを使用
- ✅ 自動フォールバック機能により安定性を確保

---

## 📝 プロンプトの詳細

各プロンプトの完全なテキストは、対応する番号のファイルを参照してください。

すべてのプロンプトは実際のプログラムで使用されているものと同一です。

---

## 💡 ヒント

### プロンプトのカスタマイズ
各プロンプトは、ソースコードを編集することでカスタマイズできます。

### 新しいパターンの追加
`src/prompts/prompt_manager.py` に新しいパターンを追加できます。

### プロンプトのテスト
各プロンプトは、対応するテストファイルで動作確認できます。

---

**作成者**: Kiro AI Assistant  
**プロジェクト**: AIgene GUI  
**ライセンス**: プロジェクトのライセンスに準拠
