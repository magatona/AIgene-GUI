# note手動投稿と有料コンテンツのアフィリエイト無効化

## 概要

note手動投稿と有料コンテンツ生成時に、アフィリエイトリンクが自動的に無効化されるように改善しました。
既存のWordPress投稿機能には影響を与えません。

## 変更内容

### 1. アフィリエイト無効化ロジックの追加

**ファイル**: `run_multi_source_wordpress_flow.py`

#### 途中アフィリエイト挿入の無効化

```python
def _insert_mid_article_affiliate(self, title: str, content: str, context: str = "") -> str:
    """記事の途中（70%地点）にアフィリエイト商品を自然に挿入する"""
    enable_mid_affiliate = os.getenv('ENABLE_MID_ARTICLE_AFFILIATE', 'true').lower() in {'1', 'true', 'yes'}
    
    # note手動投稿と有料コンテンツの場合はアフィリエイトをオフ
    if self.blog_type in ['note', 'premium']:
        logger.debug(f"途中アフィリエイト挿入は{self.blog_type}では無効です")
        return content
    
    # ... 既存のロジック
```

#### 末尾アフィリエイト挿入の無効化

```python
def _enrich_with_affiliate(self, title: str, content: str, context: str = "") -> Tuple[str, Optional[AffiliateRecommendation]]:
    """AI多様性機能を使ってアフィリエイト商品を推薦し、記事にCTAブロックを挿入する。"""
    # note手動投稿と有料コンテンツの場合はアフィリエイトをオフ
    if self.blog_type in ['note', 'premium']:
        logger.info(f"🚫 {self.blog_type}ではアフィリエイトを無効化しています")
        return content, None
    
    # ... 既存のロジック
```

### 2. noteブログタイプの追加

**ファイル**: `run_multi_source_wordpress_flow.py`

```python
BLOG_TYPE_ENV_SUFFIX = {
    'ai': 'AI_NEWS',
    'gaming': 'GAMING_DEVICES',
    'note': 'NOTE_MANUAL',  # 追加
    'rakuten_room': 'RAKUTEN_ROOM',
    'premium': 'PREMIUM_CONTENT'
}

BLOG_TYPE_LABELS = {
    'ai': 'AI blog',
    'gaming': 'Gaming blog',
    'note': 'note（手動投稿用）',  # 追加
    'rakuten_room': '楽天ルーム',
    'premium': '有料コンテンツ'
}

BLOG_TYPE_BRIEFS = {
    'ai': 'Focus on 2025-ready AI innovations, enterprise adoption stories, and trustworthy technical analysis.',
    'gaming': 'Cover 2025 gaming releases, platform roadmaps, hardware upgrades, and community sentiment for players.',
    'note': 'Create clean, readable content for manual posting to note platform without affiliate links or complex formatting.',  # 追加
    'rakuten_room': 'Generate product-focused content for Rakuten Room affiliate posts with engaging product descriptions.',
    'premium': 'Create high-value premium content for monetization platforms like note and Coconala with practical insights and actionable advice.'
}
```

### 3. WordPressPublisher初期化の調整

```python
# note手動投稿、楽天ルーム、有料コンテンツ選択時はWordPressPublisherを初期化しない
if self.blog_type not in ["note", "rakuten_room", "premium"]:
    self.wordpress_publisher = WordPressPublisher(self.wordpress_config)
else:
    self.wordpress_publisher = None
```

### 4. GUI自動設定の追加

**ファイル**: `src/gui/aigene_complete_gui.py`

#### note選択時の自動設定

```python
if blog_type == "note":
    # 画像生成とHTML図解を自動的にOFF
    self.ai_images_var.set(False)
    self.mermaid_var.set(False)
    # アフィリエイトもOFF（note手動投稿用）
    self.affiliate_var.set(False)
    # ゲームサーバーテンプレートもOFF
    self.game_server_var.set(False)
    self.game_server_checkbox.config(state='disabled')
```

#### 有料コンテンツ選択時の自動設定

```python
elif blog_type == "premium":
    # 有料コンテンツ選択時の自動設定
    self.ai_images_var.set(False)  # 有料コンテンツでは画像生成OFF
    self.mermaid_var.set(True)     # 図解は有効（価値向上のため）
    self.affiliate_var.set(False)  # アフィリエイトもOFF（有料コンテンツ用）
    self.game_server_var.set(False)
    self.game_server_checkbox.config(state='disabled')
```

### 5. 記事生成器のblog_type対応

**ファイル**: 
- `src/generators/gemini/gemini_article_generator.py`
- `src/generators/gemini/gemini_article_generator_delimiter.py`
- `src/generators/claude/claude4_article_generator.py`

```python
# ブログタイプの設定（無効な値の場合はデフォルトにフォールバック）
if blog_type not in ["ai", "gaming", "note", "rakuten_room", "premium"]:
    logger.warning(f"無効なブログタイプ '{blog_type}' が指定されました。デフォルトの 'ai' を使用します。")
    blog_type = "ai"
```

## 動作確認

### テストスクリプト

`test_affiliate_disable_for_note_premium.py`を実行して、以下を確認：

1. **note手動投稿**: アフィリエイトが無効化される
2. **有料コンテンツ**: アフィリエイトが無効化される
3. **WordPress投稿**: アフィリエイトが有効（既存機能維持）

### テスト結果

```
============================================================
📊 テスト結果サマリー
============================================================
note手動投稿: ✅ 成功
有料コンテンツ: ✅ 成功
WordPress投稿: ✅ 成功

🎉 すべてのテストが成功しました！

✨ 改善内容:
  • note手動投稿ではアフィリエイトが自動的にオフになります
  • 有料コンテンツ生成ではアフィリエイトが自動的にオフになります
  • 既存のWordPress投稿機能は影響を受けません
```

## 使用方法

### GUIから使用

1. **note手動投稿**を選択
   - アフィリエイトチェックボックスが自動的にオフになります
   - 記事生成時にアフィリエイトリンクは挿入されません

2. **有料コンテンツ**を選択
   - アフィリエイトチェックボックスが自動的にオフになります
   - 記事生成時にアフィリエイトリンクは挿入されません

3. **WordPress投稿**（AI blog / Gaming blog）を選択
   - アフィリエイトチェックボックスはデフォルトでオン
   - 従来通りアフィリエイトリンクが挿入されます

### プログラムから使用

```python
# note手動投稿
flow = MultiSourceWordPressFlow(provider="gemini", blog_type="note")
# アフィリエイトは自動的に無効化されます

# 有料コンテンツ
flow = SimplePremiumFlow(provider="gemini", platform="note")
# アフィリエイトは自動的に無効化されます

# WordPress投稿（従来通り）
flow = MultiSourceWordPressFlow(provider="gemini", blog_type="ai")
# アフィリエイトは有効です
```

## 影響範囲

### 変更されたファイル

1. `run_multi_source_wordpress_flow.py` - アフィリエイト無効化ロジック追加
2. `src/gui/aigene_complete_gui.py` - GUI自動設定追加
3. `src/generators/gemini/gemini_article_generator.py` - noteブログタイプ対応
4. `src/generators/gemini/gemini_article_generator_delimiter.py` - noteブログタイプ対応
5. `src/generators/claude/claude4_article_generator.py` - noteブログタイプ対応

### 既存機能への影響

- **影響なし**: WordPress投稿（AI blog / Gaming blog）
- **影響なし**: 楽天ルーム投稿
- **新機能**: note手動投稿でアフィリエイト無効化
- **新機能**: 有料コンテンツでアフィリエイト無効化

## まとめ

この改善により、note手動投稿と有料コンテンツ生成時に、アフィリエイトリンクが自動的に無効化されるようになりました。既存のWordPress投稿機能には一切影響を与えず、安全に新機能を追加できています。

ユーザーは投稿先を選択するだけで、適切な設定が自動的に適用されるため、使いやすさが向上しました。
