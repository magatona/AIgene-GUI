# 2025年10月1日 更新ファイル集

このファイルは2025年10月1日に更新された4つのファイルの内容をまとめたものです。

## 更新ファイル一覧
1. `run_multi_source_wordpress_flow.py` - 2025/10/01 10:29:12
2. `src/generators/gemini/gemini_article_generator.py` - 2025/10/01 10:27:32
3. `test_affiliate_diversity_20251001.py` - 2025/10/01 10:16:26
4. `src/utils/affiliate_helper.py` - 2025/10/01 10:11:25

---

## 概要

これらの4つのファイルは、2025年10月1日に更新されたアフィリエイト機能の中核を成すファイルです：

### 主な機能
- **AIを活用した動的アフィリエイト商品推薦システム**
- **商品履歴管理による多様性確保**
- **WordPress投稿フローとの統合**
- **Gemini APIを使った記事生成の改良**

### 技術的特徴
- Gemini 2.5-pro を使用した商品推薦
- 商品履歴ファイル（product_history.json）による重複回避
- ブランド分散とカテゴリバランスの自動調整
- SEO最適化されたメタディスクリプション生成

---

## ファイル詳細

各ファイルの詳細な内容については、以下の個別ファイルを参照してください：

1. **run_multi_source_wordpress_flow.py** - マルチソース情報収集とWordPress投稿の統合フロー
2. **gemini_article_generator.py** - Gemini APIを使用した記事生成器
3. **test_affiliate_diversity_20251001.py** - アフィリエイト推薦システムの多様性テスト
4. **affiliate_helper.py** - アフィリエイト機能の中核ロジック

これらのファイルにより、AIを活用した多様なアフィリエイト商品推薦システムが実装されています。
## 1. 
run_multi_source_wordpress_flow.py (2025/10/01 10:29:12)

マルチソース AI情報連携記事生成・投稿フローの中核ファイル。

### 主な機能
- 複数の情報源からAI関連の最新情報を収集
- Gemini/GPT/Claudeで記事を生成
- Mermaid図解とアフィリエイトリンクを追加
- WordPressに自動投稿

### 重要な変更点
- WordPressMetadataクラスの統合
- アフィリエイト機能の組み込み
- ブログタイプ別の設定対応（AI/Gaming）

---

## 2. src/generators/gemini/gemini_article_generator.py (2025/10/01 10:27:32)

Gemini APIを使用した記事生成器の改良版。

### 主な機能
- 複数のGeminiモデルでのフォールバック対応
- SEO最適化されたメタディスクリプション生成
- JSON形式でのレスポンス解析
- 記事品質スコアの算出

### 対応モデル
- gemini-2.5-pro
- gemini-2.0-flash-exp
- gemini-1.5-pro
- gemini-1.5-flash

---

## 3. test_affiliate_diversity_20251001.py (2025/10/01 10:16:26)

アフィリエイト推薦システムの多様性をテストするためのスクリプト。

### テスト内容
- 同じ記事に対する複数回の推薦結果の多様性確認
- AI/Gaming両方のブログタイプでのテスト
- 商品履歴機能の動作確認

### 使用方法
```bash
python test_affiliate_diversity_20251001.py
```

---

## 4. src/utils/affiliate_helper.py (2025/10/01 10:11:25)

アフィリエイト機能の中核ロジックを含むファイル。

### 新機能
- **AIによる動的商品推薦**: Gemini 2.5-proを使用した商品提案
- **商品履歴管理**: 重複を避けるための履歴ファイル管理
- **多様性確保**: ブランド分散と価格帯バランスの自動調整
- **GUI統合**: `generate_affiliate_recommendations_for_gui`関数

### 設定パラメータ
```python
CONFIG = {
  'history_length': 50,        # 履歴保持数
  'popular_ratio': 0.4,        # 人気商品の比率
  'niche_ratio': 0.2,          # ニッチ商品の比率
  'brand_diversity': True,     # ブランド分散を強制
  'price_diversity': True,     # 価格帯分散を強制
  'amazon_tag': 'diza36900-22', # アソシエイトタグ
  'history_file': 'product_history.json' # 商品履歴ファイル
}
```

### 主要クラス
- `AffiliateProduct`: 商品情報を格納
- `AffiliateSelection`: 選択された商品情報
- `AffiliateRecommendation`: 推薦結果全体

---

## 技術的な改善点

### 1. 多様性の確保
- 商品履歴ファイル（product_history.json）による重複回避
- ブランド分散アルゴリズム
- 人気商品とニッチ商品のバランス調整

### 2. AI統合の強化
- Gemini 2.5-proを使用した動的商品推薦
- 記事内容に基づく関連性スコアリング
- フォールバック機能による安定性向上

### 3. WordPress統合の改善
- メタディスクリプションの自動生成
- SEO最適化されたスラッグ生成
- カテゴリ・タグの自動設定

### 4. テスト機能の充実
- 多様性テストスクリプト
- 複数ブログタイプでの動作確認
- エラーハンドリングの改善

---

## 使用方法

### 基本的な使用方法
```bash
# 自動フロー実行
python run_multi_source_wordpress_flow.py

# 対話形式での実行
python run_multi_source_wordpress_flow.py --interactive

# ブログタイプ指定
python run_multi_source_wordpress_flow.py --blog-type gaming
```

### 環境変数設定
```bash
GEMINI_API_KEY=your_gemini_api_key
AMAZON_PARTNER_TAG=your_amazon_associate_tag
WORDPRESS_URL_AI_NEWS=https://your-ai-blog.com
WORDPRESS_URL_GAMING_DEVICES=https://your-gaming-blog.com
```

これらの更新により、AIを活用した多様で高品質なアフィリエイト商品推薦システムが実現されています。