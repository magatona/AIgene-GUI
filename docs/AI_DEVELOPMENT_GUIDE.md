# AIgene GUI 完全仕様書 - AI開発者向け

**最終更新: 2025-10-27**

このドキュメントは、AIgene GUIの全機能・仕様・実装詳細をまとめた開発者向けガイドです。
他のAIエージェントが開発を継続する際の参考資料として使用してください。

---

## 📋 目次

1. [システム概要](#システム概要)
2. [アーキテクチャ](#アーキテクチャ)
3. [主要機能一覧](#主要機能一覧)
4. [AIプロバイダー](#aiプロバイダー)
5. [記事生成フロー](#記事生成フロー)
6. [ゴーストライター機能](#ゴーストライター機能)
7. [アフィリエイト機能](#アフィリエイト機能)
8. [ファイル構造](#ファイル構造)
9. [環境変数](#環境変数)
10. [重要な実装ルール](#重要な実装ルール)

---

## システム概要

### プロジェクト名
**AIgene GUI (AI記事生成システム)**

### 目的
複数のAIプロバイダーを使用して、高品質な記事を自動生成し、WordPress/note/楽天ルームなどに投稿するシステム

### 技術スタック
- **言語**: Python 3.11+
- **GUI**: Tkinter
- **AIプロバイダー**: 
  - Google Gemini 2.5 Pro
  - Anthropic Claude 4 Sonnet
  - Anthropic Claude 4.5 Sonnet (claude-sonnet-4-5-20250929)
- **主要ライブラリ**: 
  - google-generativeai
  - anthropic
  - requests
  - python-dotenv

### メインファイル
- **GUI**: `src/gui/aigene_complete_gui.py`
- **起動スクリプト**: `start_aigene_gui.bat`

---

## アーキテクチャ

### ディレクトリ構造

```
AIgene_GUI/
├── src/
│   ├── gui/                          # GUIアプリケーション
│   │   └── aigene_complete_gui.py    # メインGUI
│   ├── flows/                        # 記事生成フロー
│   │   ├── ghostwriter_flow.py       # ゴーストライター
│   │   ├── simple_premium_flow.py    # 有料コンテンツ
│   │   └── reliable_wordpress_flow.py
│   ├── generators/                   # AI記事生成器
│   │   ├── gemini/
│   │   │   └── gemini_article_generator.py
│   │   └── claude/
│   │       └── claude4_article_generator.py
│   ├── utils/                        # ユーティリティ
│   │   ├── affiliate_helper.py       # アフィリエイト
│   │   ├── inline_product_linker.py  # インライン商品リンク
│   │   └── wordpress_metadata_optimizer.py
│   ├── collectors/                   # 情報収集
│   │   ├── multi_source_collector.py
│   │   └── google_search_enhancer.py
│   └── publishers/                   # 投稿
│       └── wordpress_publisher.py
├── output/                           # 生成記事
│   ├── note_articles/               # note用記事
│   ├── ghostwriter_articles/        # ゴーストライター記事
│   ├── premium_content/             # 有料コンテンツ
│   └── social/                      # SNS拡散用コンテンツ
├── docs/                            # ドキュメント
├── data/
│   └── affiliate/
│       └── a8_offers.json           # 特別オファーカタログ（A8ほか）
├── run_multi_source_wordpress_flow.py  # メインフロー
├── run_ghostwriter.py               # ゴーストライター CLI
└── .env                             # 環境変数
```

### データフロー

```
ユーザー入力 (GUI)
    ↓
記事生成フロー選択
    ↓
AIプロバイダー選択 (Gemini/Claude 4/Claude 4.5)
    ↓
記事生成 (generators/)
    ↓
後処理 (アフィリエイト/画像/図解)
    ↓
出力 (WordPress投稿 or ファイル保存)
```

---

## 主要機能一覧

### 1. 通常記事生成
- **場所**: メインGUI左パネル
- **ボタン**: 🚀 記事生成開始
- **フロー**: `run_multi_source_wordpress_flow.py`
- **機能**:
  - トピック入力
  - AIプロバイダー選択
  - ブログタイプ選択 (AI/Gaming/Lifestyle/note/楽天ルーム/有料)
  - 最適化機能 (AI画像/図解/アフィリエイト/ファクトチェック)

### 2. トリプル記事生成
- **ボタン**: 🎯 トリプル記事生成
- **フロー**: `run_triple_article_flow.py`
- **機能**: 1つのトピックから3つの視点で記事生成
  - メジャー視点
  - マイナー視点
  - ニッチ視点

### 3. ゴーストライター ⭐NEW
- **ボタン**: ✍️ ゴーストライター
- **フロー**: `src/flows/ghostwriter_flow.py`
- **機能**: ブレインストーミングから記事生成
  - AIプロバイダー選択 (Gemini/Claude 4/Claude 4.5)
  - プロンプトプリセット (6種類)
  - 文体/ターゲット/長さ/トーン設定
  - 生成記事フォルダアクセス

### 4. 拡散コンテンツ生成 ⭐NEW
- **トリガー**: 📣 拡散コンテンツ生成 チェックボックス
- **ファイル**: `src/utils/social_content_generator.py` / `output/social/`
- **内容**:
  - TikTok/YouTubeショート台本、Instagramキャプション、Twitter(X)投稿3案、Pinterestピン案を自動生成
  - 記事の見出し・要約・画像ヒントをもとにプラットフォーム別テンプレートを作成
  - 生成テキストでは「アフィリエイト」「広告」といった語を避け、リンクは `【ブログのリンク】` プレースホルダーで表示

---


## AIプロバイダー

### 対応プロバイダー

#### 1. Gemini 2.5 Pro
- **識別子**: `gemini`
- **モデル**: `gemini-2.5-pro`
- **特徴**: 高速・コスト効率
- **API**: Google Generative AI
- **環境変数**: `GEMINI_API_KEY`

#### 2. Claude 4 Sonnet
- **識別子**: `claude4`
- **モデル**: フォールバックリスト使用
- **特徴**: 高品質・バランス型
- **API**: Anthropic API
- **環境変数**: `CLAUDE_API_KEY`

#### 3. Claude 4.5 Sonnet ⭐NEW
- **識別子**: `claude-sonnet-4-5-20250929`
- **モデル**: `claude-sonnet-4-5-20250929`
- **特徴**: 最新・最高品質
- **API**: Anthropic API
- **環境変数**: `CLAUDE_API_KEY`

### プロバイダー選択の実装

```python
# GUIでの選択
provider_var = tk.StringVar(value="gemini")
ttk.Radiobutton(frame, text="🔮 Gemini 2.5 Pro", variable=provider_var, value="gemini")
ttk.Radiobutton(frame, text="🧠 Claude 4 Sonnet", variable=provider_var, value="claude4")
ttk.Radiobutton(frame, text="⚡ Claude 4.5 Sonnet", variable=provider_var, value="claude-sonnet-4-5-20250929")

# フローでの使用
if provider == "gemini":
    generator = GeminiArticleGenerator(blog_type=blog_type)
elif provider in ("claude4", "claude", "claude-sonnet-4-5-20250929"):
    if provider == "claude-sonnet-4-5-20250929":
        generator = Claude4ArticleGenerator(blog_type=blog_type, model="claude-sonnet-4-5-20250929")
    else:
        generator = Claude4ArticleGenerator(blog_type=blog_type)
```

---

## 記事生成フロー

### ブログタイプ

#### 1. AI Blog (`ai`)
- WordPress投稿
- アフィリエイト有効
- 技術記事向け

#### 2. Gaming Blog (`gaming`)
- WordPress投稿
- ゲームサーバーテンプレート自動挿入
- ゲーミングデバイス記事向け

#### 3. Lifestyle Blog (`lifestyle`)
- WordPress投稿
- 生活お得情報向け

#### 4. note手動投稿 (`note`)
- ファイル保存のみ (WordPress投稿なし)
- アフィリエイト無効
- 出力先: `output/note_articles/`

#### 5. 楽天ルーム (`rakuten_room`)
- 楽天アフィリエイト投稿素材生成
- 出力先: `output/rakuten_room_posts/`

#### 6. 有料コンテンツ (`premium`)
- note/ココナラ/Brain向け
- 高品質・独自性重視
- 出力先: `output/premium_content/`

### 最適化機能

#### AI画像生成
- **環境変数**: `ENABLE_IMAGE_GENERATION=true`
- **API**: DALL-E 3
- **機能**: 記事に合わせた画像を自動生成

#### HTML図解ブロック
- **環境変数**: `ENABLE_DIAGRAM_GENERATION=true`
- **機能**: Mermaid図解を生成

#### アフィリエイト
- **文中アフィリエイト**: 記事の70%地点に挿入
- **文末アフィリエイト**: 記事の最後に挿入
- **インライン商品リンク**: 記事内の商品名を自動リンク化
- **環境変数**: `AMAZON_PARTNER_TAG`

#### ファクトチェック
- **環境変数**: `ENABLE_FACT_CHECK=true`
- **使用AI**: Claude 4.5 + Web Search
- **機能**: 記事の事実確認と修正

#### Google検索補強
- **環境変数**: `ENABLE_GOOGLE_SEARCH=true`
- **機能**: トレンドキーワードで追加情報収集

---

## ゴーストライター機能

### 概要
ユーザーのブレインストーミング・思考メモから完成度の高い記事を生成する機能

### ファイル
- **フロー**: `src/flows/ghostwriter_flow.py`
- **GUI**: `src/gui/aigene_complete_gui.py` (open_ghostwriter_window)
- **CLI**: `run_ghostwriter.py`

### プロンプトプリセット (6種類)

#### 1. note風（自己啓発）
- 温かく語りかける文体
- 「です・ます」調
- 読者に寄り添う共感的なトーン
- 改行多め、読みやすさ重視

#### 2. だ・である調
- 格調高い論評スタイル
- 客観的で冷静な視点
- 論文や評論のような文体
- 序論・本論・結論の三部構成

#### 3. 風刺・皮肉系
- ユーモアと批判精神
- 「〜らしい」「本当にそうだろうか？」
- 社会の矛盾を鋭く指摘
- 知的な風刺

#### 4. 論理的・分析系
- データと論理重視
- 冷静で客観的
- 「データによれば」「分析すると」
- 説得力のある論理展開

#### 5. エモーショナル系
- 感情豊かな表現
- 「本当に嬉しかった！」
- 感動と共感を呼ぶ
- 心を揺さぶる文章

#### 6. 挑発的・議論喚起系
- 常識に挑戦
- 「本当にそうだろうか？」「あえて言おう」
- 議論を呼ぶ挑発的な内容
- 読者に深く考えさせる

### 実装例

```python
# ゴーストライターフロー初期化
flow = GhostwriterFlow(provider="claude-sonnet-4-5-20250929")

# 記事生成
result = flow.generate_from_brainstorm(
    brainstorm_text="ユーザーの思考メモ",
    writing_style="カジュアル",
    target_audience="一般読者",
    article_length="標準（2000-3000文字）",
    tone="親しみやすい",
    prompt_preset="note風（自己啓発）"
)

# ファイル保存
filepath = flow.save_article()  # output/ghostwriter_articles/
```

### プリセット実装の仕組み

```python
def _get_preset_style_guide(self, preset: str) -> str:
    """プリセットに応じたスタイルガイドを取得"""
    
    if preset == "note風（自己啓発）":
        return """
【note風・自己啓発スタイルの執筆ガイドライン】
✨ 文体の特徴：
- 「です・ます」調で親しみやすく
- 読者に直接語りかけるような口調
...
"""
    elif preset == "だ・である調":
        return """
【だ・である調スタイルの執筆ガイドライン】
...
"""
    # 他のプリセットも同様
```

---

## アフィリエイト機能

### 種類

#### 1. 文中アフィリエイト
- **挿入位置**: 記事の70%地点
- **環境変数**: `ENABLE_MID_ARTICLE_AFFILIATE=true`
- **実装**: `_insert_mid_article_affiliate()`
- **商品数**: 最大3商品

#### 2. 文末アフィリエイト
- **挿入位置**: 記事の最後
- **実装**: `_enrich_with_affiliate()`
- **商品数**: 最大5商品

#### 3. インライン商品リンク
- **機能**: 記事内の商品名を自動検出してリンク化
- **環境変数**: `ENABLE_INLINE_PRODUCT_LINKS=true`
- **実装**: `src/utils/inline_product_linker.py`
- **最大数**: 10個の商品名

#### 4. 特別オファーCTA ⭐NEW
- **挿入位置**: 文末アフィリエイトセクション直後にクロージング枠として追加
- **データソース**: `data/affiliate/a8_offers.json`（A8以外の案件も登録可）
- **環境変数**: `ENABLE_SPECIAL_OFFER=true`、`SPECIAL_OFFERS_PATH`（任意でファイルを差し替え）※旧: `ENABLE_A8_AFFILIATE` / `A8_OFFERS_PATH`
- **実装**: `_select_special_offers()` + `_build_special_offer_block()`（`src/utils/affiliate_helper.py`）
- **特徴**: 記事内容からAIが最適な特別案件を選び、「ここまで読んでくださったあなたへ」CTAを生成

### note/有料コンテンツでのアフィリエイト無効化

```python
# note手動投稿と有料コンテンツの場合はアフィリエイトをオフ
if self.blog_type in ['note', 'premium']:
    logger.info(f"🚫 {self.blog_type}ではアフィリエイトを無効化しています")
    return content, None
```

### Amazon Partner Tag
- **環境変数**: `AMAZON_PARTNER_TAG=your_tag`
- **使用箇所**: 
  - アフィリエイトリンク生成
  - インライン商品リンク
  - 楽天ルーム投稿

---


## ファイル構造

### 重要なファイル一覧

#### GUI関連
```
src/gui/aigene_complete_gui.py          # メインGUI (2400+ lines)
├── __init__()                          # GUI初期化
├── create_control_panel()              # 左パネル（設定）
├── create_main_panel()                 # 中央パネル（ログ・プレビュー）
├── create_stats_panel()                # 右パネル（統計・監視）
├── start_generation()                  # 記事生成開始
├── open_ghostwriter_window()           # ゴーストライターウィンドウ ⭐NEW
├── save_note_article()                 # note記事保存
└── finish_generation()                 # 生成終了処理
```

#### フロー関連
```
run_multi_source_wordpress_flow.py      # メイン記事生成フロー
├── MultiSourceWordPressFlow            # フロークラス
├── run_auto_flow()                     # 自動実行
├── run_interactive_flow()              # 対話形式
├── _save_article_to_file()             # ファイル保存 ⭐NEW
└── _insert_mid_article_affiliate()     # 文中アフィリエイト

src/flows/ghostwriter_flow.py           # ゴーストライターフロー ⭐NEW
├── GhostwriterFlow                     # フロークラス
├── generate_from_brainstorm()          # 記事生成
├── _analyze_brainstorm()               # ブレインストーミング分析
├── _build_ghostwriter_prompt()         # プロンプト構築
├── _get_preset_style_guide()           # プリセット取得 ⭐NEW
└── save_article()                      # ファイル保存

run_ghostwriter.py                      # ゴーストライター CLI
```

#### 生成器関連
```
src/generators/gemini/gemini_article_generator.py
├── GeminiArticleGenerator
├── generate_article()                  # 記事生成
└── generate_article_with_inline_links() # インライン商品リンク付き

src/generators/claude/claude4_article_generator.py
├── Claude4ArticleGenerator
├── __init__(blog_type, model)          # model引数追加 ⭐NEW
├── generate_article()                  # 記事生成
└── _call_claude_api()                  # API呼び出し
```

#### ユーティリティ関連
```
src/utils/affiliate_helper.py           # アフィリエイト機能
├── generate_ai_affiliate_recommendations()  # AI商品推薦
├── generate_rakuten_room_posts()       # 楽天ルーム投稿生成
└── save_rakuten_room_posts_to_file()   # ファイル保存

src/utils/social_content_generator.py  # SNS拡散コンテンツ生成
└── SocialContentGenerator.generate_social_pack()

src/utils/inline_product_linker.py     # インライン商品リンク
├── InlineProductLinker
├── apply_inline_links()                # リンク適用
└── _detect_product_names()             # 商品名検出

src/utils/wordpress_metadata_optimizer.py  # メタデータ最適化
└── optimize_metadata()                 # SEO最適化
```

---

## 環境変数

### 必須環境変数

```bash
# AI API Keys
GEMINI_API_KEY=your_gemini_api_key
CLAUDE_API_KEY=your_claude_api_key
OPENAI_API_KEY=your_openai_api_key  # DALL-E用

# Amazon アフィリエイト
AMAZON_PARTNER_TAG=your_amazon_tag

# WordPress設定（ブログタイプ別）
WORDPRESS_URL_AI_NEWS=https://your-ai-blog.com
WORDPRESS_USERNAME_AI_NEWS=your_username
WORDPRESS_APP_PASSWORD_AI_NEWS=your_app_password

WORDPRESS_URL_GAMING_DEVICES=https://your-gaming-blog.com
WORDPRESS_USERNAME_GAMING_DEVICES=your_username
WORDPRESS_APP_PASSWORD_GAMING_DEVICES=your_app_password

# note手動投稿用（WordPress設定不要）
# 楽天ルーム用（WordPress設定不要）
# 有料コンテンツ用（WordPress設定不要）
```

### 機能制御環境変数

```bash
# 画像生成
ENABLE_IMAGE_GENERATION=true          # AI画像生成
NUM_IMAGES_PER_ARTICLE=3              # 画像数

# 図解生成
ENABLE_DIAGRAM_GENERATION=true        # Mermaid図解

# アフィリエイト
ENABLE_MID_ARTICLE_AFFILIATE=true     # 文中アフィリエイト
ENABLE_END_ARTICLE_AFFILIATE=true     # 文末アフィリエイト
# 特別オファー（A8互換対応）
ENABLE_SPECIAL_OFFER=true             # 特別オファーCTA
ENABLE_A8_AFFILIATE=true              # ※旧環境変数（自動同期）
# 拡散コンテンツ
ENABLE_SOCIAL_BOOST=false            # SNS拡散コンテンツ生成
ENABLE_INLINE_PRODUCT_LINKS=true      # インライン商品リンク
SPECIAL_OFFERS_PATH=data/affiliate/a8_offers.json  # 任意で案件ファイルを差し替え（旧: A8_OFFERS_PATH）
SOCIAL_OUTPUT_DIR=output/social               # 拡散コンテンツの保存先

# 品質向上
ENABLE_FACT_CHECK=true                # ファクトチェック
ENABLE_GOOGLE_SEARCH=true             # Google検索補強

# ゲーミングブログ専用
ENABLE_GAME_SERVER_TEMPLATE=true      # ゲームサーバーテンプレート

# WordPress投稿設定
WORDPRESS_POST_STATUS=draft           # 投稿ステータス (draft/publish)
```

---

## 重要な実装ルール

### 1. note/有料コンテンツでのアフィリエイト無効化

**必ず守ること**: note手動投稿と有料コンテンツではアフィリエイトを無効化

```python
if self.blog_type in ['note', 'premium']:
    logger.info(f"🚫 {self.blog_type}ではアフィリエイトを無効化しています")
    return content, None
```

- GUIで`note`/`premium`を選択すると、`ENABLE_SPECIAL_OFFER`（互換: `ENABLE_A8_AFFILIATE`）も自動で`false`に切り替わります
- 拡散コンテンツは`📣 拡散コンテンツ生成`をONにした場合のみ有効になり、`ENABLE_SOCIAL_BOOST`などの環境変数が`true`になります
- `data/affiliate/a8_offers.json`は案件を差し替えるたびに更新し、Git管理が不要な場合は`.gitignore`対象にしておくと安全です

### 2. note手動投稿時のWordPress投稿スキップ

```python
if self.blog_type in ["note", "rakuten_room", "premium"]:
    # 記事をファイルに保存
    saved_path = self._save_article_to_file(result.title, final_content, metadata_dict)
    logger.info("✅ %s生成完了 - WordPress投稿はスキップ（手動投稿用）", self.blog_label)
    return True

# wordpress_publisherがNoneの場合もスキップ
if self.wordpress_publisher is None:
    logger.warning("⚠️ WordPress Publisherが初期化されていません - 投稿をスキップ")
    return True
```

### 3. ゴーストライターウィンドウのエラーハンドリング

ウィンドウが閉じられた後にボタンにアクセスしないよう注意：

```python
try:
    if ghostwriter_window.winfo_exists():
        generate_btn.config(state='normal', text="🚀 記事生成")
except:
    pass
```

### 4. Claude 4.5の明示的なモデル指定

```python
if provider == "claude-sonnet-4-5-20250929":
    generator = Claude4ArticleGenerator(
        blog_type=blog_type, 
        model="claude-sonnet-4-5-20250929"
    )
```

### 5. プロンプトプリセットの拡張方法

新しいプリセットを追加する場合：

1. GUIのコンボボックスに追加
```python
preset_combo['values'] = (
    'note風（自己啓発）',
    'だ・である調',
    '新しいプリセット',  # ← 追加
)
```

2. `_get_preset_style_guide()`に実装追加
```python
elif preset == "新しいプリセット":
    return """
【新しいプリセットのガイドライン】
...
"""
```

### 6. ファイル保存パス

```python
# note手動投稿
output/note_articles/{timestamp}_{title}.md

# ゴーストライター
output/ghostwriter_articles/{timestamp}_{title}.md

# 有料コンテンツ
output/premium_content/{timestamp}_{title}_有料コンテンツ.md

# 楽天ルーム
output/rakuten_room_posts/{timestamp}_{title}_楽天ルーム投稿.md
```

### 7. GUIスレッド処理

長時間処理は必ず別スレッドで実行：

```python
def start_generation():
    # UIを無効化
    self.generate_btn.config(state='disabled')
    
    # 別スレッドで実行
    thread = threading.Thread(target=self.generate_article_thread, daemon=True)
    thread.start()

def generate_article_thread():
    try:
        # 長時間処理
        result = self.generator.generate_article(topic)
        
        # UI更新はroot.after()で
        self.root.after(0, lambda: self.on_success(result))
    except Exception as e:
        self.root.after(0, lambda: self.on_error(e))
```

---

## トラブルシューティング

### よくある問題と解決方法

#### 1. ゴーストライターボタンが表示されない
- **原因**: 左パネルをスクロールしていない
- **解決**: 左パネルは縦スクロール可能。下にスクロールする

#### 2. Claude 4.5が使用されない
- **原因**: モデル名が間違っている
- **解決**: `claude-sonnet-4-5-20250929`を使用

#### 3. note記事にアフィリエイトが入る
- **原因**: ブログタイプが正しく設定されていない
- **解決**: `blog_type='note'`を確認

#### 4. 記事生成後にエラー
- **原因**: ウィンドウが閉じられた後にボタンにアクセス
- **解決**: `winfo_exists()`でチェック

#### 5. プロンプトプリセットが反映されない
- **原因**: `prompt_preset`パラメータが渡されていない
- **解決**: `generate_from_brainstorm()`に`prompt_preset`を渡す

---

## 開発継続のためのチェックリスト

新しいAI開発者が開発を継続する際の確認事項：

### 環境セットアップ
- [ ] Python 3.11+がインストールされている
- [ ] `pip install -r requirements.txt`を実行
- [ ] `.env`ファイルを作成し、APIキーを設定
- [ ] `start_aigene_gui.bat`でGUIが起動する

### コードベース理解
- [ ] `src/gui/aigene_complete_gui.py`の構造を理解
- [ ] `run_multi_source_wordpress_flow.py`のフローを理解
- [ ] `src/flows/ghostwriter_flow.py`の実装を理解
- [ ] アフィリエイト無効化ルールを理解

### 機能テスト
- [ ] 通常記事生成が動作する
- [ ] ゴーストライターが動作する
- [ ] note手動投稿でアフィリエイトが無効化される
- [ ] Claude 4.5が正しく使用される
- [ ] プロンプトプリセットが正しく動作する

### ドキュメント
- [ ] このドキュメントを読んだ
- [ ] `docs/ghostwriter_guide.md`を読んだ
- [ ] `README.md`を読んだ

---

## 連絡先・参考資料

### ドキュメント
- **メインREADME**: `README.md`
- **ゴーストライターガイド**: `docs/ghostwriter_guide.md`
- **GUI改善履歴**: `docs/gui_improvements.md`
- **アフィリエイト無効化**: `docs/affiliate_disable_for_note_premium.md`

### 重要なコミット履歴
- ゴーストライター機能追加: 2025-10-26
- Claude 4.5対応: 2025-10-27
- プロンプトプリセット追加: 2025-10-27
- note手動投稿修正: 2025-10-19

---

**このドキュメントは継続的に更新してください。**
**新機能を追加した場合は、必ずこのドキュメントも更新すること。**

