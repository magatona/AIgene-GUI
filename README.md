# 🤖 Multi-AI Provider Article Generation System

**次世代マルチプロバイダーAI記事生成システム**

複数のAIプロバイダー（Gemini、GPT-5、Claude Sonnet 4）を統合し、高品質な技術記事を自動生成するシステムです。

## ✨ 主要機能

### 🎯 **マルチプロバイダー対応**
- **Gemini 2.5 Pro** - 高速・コスト効率重視
- **GPT-5** - 最新技術・高品質生成
- **Claude Sonnet 4** - 技術的精度・構造化思考

### 📝 **包括のコンテンツ生成**
- **記事生成** - 2000-3000文字の技術記事
- **トリプル記事生成** - 1つのトピックから3つの視点（メジャー・マイナー・ニッチ）で記事を一気に生成
- **ゴーストライター** - あなたの思考・ブレインストーミングから記事を生成（NEW!）
- **SEOメタデータ** - タイトル・説明・キーワード最適化
- **Mermaid図解** - フローチャート・シーケンス図
- **トレンド検索** - 最新技術動向の検索クエリ

### 🛍️ **アフィリエイト商品推薦**
- **AIによる商品推薦** - 記事内容に合わせたAmazon商品を自動推薦
- **インライン商品リンク** - 記事本文中の商品名を自動検出してリンク化（NEW!）
- **特別オファーCTA** - 記事読了ユーザー向けに案件を自動レコメンド（NEW!）
- **SNS拡散パック** - TikTok/Instagram/Twitter/Pinterest向け導線を一括生成（NEW!）
- **キーワードマッチング** - 記事内容と商品キーワードの一致度評価
- **マルチ商品表示** - 複数の関連商品を一括で表示
- **GUI統合** - 完全版GUIから簡単に商品推薦を生成

### 🔍 **品質保証システム**
- **7つの品質指標** による記事評価
- **クロスプロバイダー比較** 分析
- **自動品質検証** とスコアリング
- **改善提案** の自動生成

### 📊 **モニタリング・分析**
- **リアルタイムダッシュボード** (Web UI)
- **プロバイダー比較** 分析
- **コスト追跡** と予算管理
- **アラートシステム** (5段階)

### 🔄 **フォールバック機能**
- **自動プロバイダー切り替え**
- **エラー分類** と最適ルーティング
- **品質保証** 付きフォールバック

## 🚀 クイックスタート

### 1. 環境設定

```bash
# リポジトリクローン
git clone <repository-url>
cd multi-ai-provider-system

# 依存関係インストール
pip install -r requirements.txt

# 環境変数設定
cp .env.example .env
# .envファイルを編集してAPIキーを設定
```

### 2. APIキー設定

`.env`ファイルに以下のAPIキーを設定：

```env
# Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# OpenAI API (GPT-5)
OPENAI_API_KEY=your_openai_api_key_here

# Anthropic API (Claude Sonnet 4)
CLAUDE_API_KEY=your_claude_api_key_here

# Amazon アフィリエイトタグ（インライン商品リンク機能に必須）
AMAZON_PARTNER_TAG=your_amazon_associate_tag

# 特別オファーカタログのパス（任意・既定は data/affiliate/a8_offers.json）
# SPECIAL_OFFERS_PATH=custom/path/to/special_offers.json
# A8_OFFERS_PATH=custom/path/to/a8_offers.json  # 互換用

# SNS拡散コンテンツの保存先（任意）
# ENABLE_SOCIAL_BOOST=false
# SOCIAL_OUTPUT_DIR=output/social
```

### 3. 基本的な使用方法

```bash
# Geminiで記事生成
python run_gemini_generation.py "AI技術の最新動向"

# GPT-5で記事生成
python run_gpt5_generation.py "機械学習の応用事例"

# Claude Sonnet 4で記事生成
python run_claude4_generation.py "深層学習の理論と実践"

# WordPress統合フロー
python run_gpt5_wordpress_flow.py "ChatGPT最新機能" --interactive

# トリプル記事生成（メジャー・マイナー・ニッチの3記事を一気に生成）
python run_triple_article_flow.py "AI技術" --provider gemini --blog-type ai

# ゴーストライター（あなたの思考から記事を生成）
python run_ghostwriter.py --interactive

# 完全版GUI起動（アフィリエイト機能付き）
python src/gui/aigene_complete_gui.py
```

### 4. ダッシュボード起動

```bash
# モニタリングダッシュボード起動
python -m src.dashboard.monitoring_system

# ブラウザでアクセス
# http://localhost:8080
```

## 📖 詳細ドキュメント

### 📋 **設定ガイド**
- [🔧 初期設定ガイド](docs/setup-guide.md)
- [🔑 APIキー設定](docs/api-keys-setup.md)
- [⚙️ 設定リファレンス](docs/configuration-reference.md)
- [✍️ ゴーストライター使い方](docs/ghostwriter_guide.md) - NEW!

### 🎯 **プロバイダーガイド**
- [🤖 Gemini設定ガイド](docs/providers/gemini-setup.md)
- [🧠 GPT-5設定ガイド](docs/providers/gpt5-setup.md)
- [🎭 Claude Sonnet 4設定ガイド](docs/providers/claude4-setup.md)

### 💻 **使用方法**
- [📝 記事生成ガイド](docs/usage/article-generation.md)
- [🏷️ メタデータ生成](docs/usage/metadata-generation.md)
- [📊 図解生成](docs/usage/diagram-generation.md)
- [📈 トレンド分析](docs/usage/trend-analysis.md)

### 🔍 **品質・監視**
- [📊 品質評価システム](docs/quality/quality-system.md)
- [📈 ダッシュボード使用法](docs/monitoring/dashboard-guide.md)
- [🚨 アラート設定](docs/monitoring/alert-configuration.md)

### 🛠️ **開発者向け**
- [🏗️ アーキテクチャ概要](docs/development/architecture.md)
- [🧪 テスト実行](docs/development/testing.md)
- [🔌 API リファレンス](docs/development/api-reference.md)

### 🆘 **トラブルシューティング**
- [❓ よくある質問](docs/troubleshooting/faq.md)
- [🔧 問題解決ガイド](docs/troubleshooting/common-issues.md)
- [📞 サポート情報](docs/troubleshooting/support.md)

## 🏗️ プロジェクト構造

```
AIgene_GUI/
├── src/                              # ソースコード
│   ├── gui/                          # GUIアプリケーション
│   ├── generators/                   # 記事生成モジュール
│   │   ├── gemini/                   # Gemini実装
│   │   ├── claude/                   # Claude実装
│   │   └── ai_image_generator.py    # AI画像生成
│   ├── publishers/                   # WordPress投稿
│   ├── collectors/                   # 情報収集
│   ├── utils/                        # ユーティリティ
│   │   ├── affiliate_helper.py       # アフィリエイト機能
│   │   ├── inline_product_linker.py  # インライン商品リンク
│   │   ├── wordpress_metadata_optimizer.py  # メタデータ最適化
│   │   ├── raw_code_detector.py      # 生コード検出
│   │   ├── raw_code_cleaner.py       # 生コードクリーニング
│   │   └── article_validator.py      # 記事検証
│   └── config/                       # 設定管理
│
├── docs/                             # ドキュメント
│   └── troubleshooting_raw_code.md   # トラブルシューティング
│
├── archive/                          # アーカイブ（テスト・レポート）
│   ├── test_*.py                     # テストファイル
│   ├── *_IMPLEMENTATION_*.md         # 実装レポート
│   └── TASK_*.md                     # タスク完了レポート
│
├── .kiro/                            # Kiro設定・Spec
│   ├── specs/                        # 機能仕様
│   └── settings/                     # 設定ファイル
│
├── articles/                         # 生成された記事
├── logs/                             # ログファイル
│
├── run_multi_source_wordpress_flow.py  # メインフロー
├── start_aigene_gui.bat              # GUI起動
├── start_monitoring_dashboard.bat    # ダッシュボード起動
├── requirements.txt                  # 依存関係
├── .env.example                      # 環境変数テンプレート
├── ARTICLE_GENERATION_FLOW_DIAGRAM.md  # フロー図解
├── AIgene_Complete_GUI_Flow_Specifications.md  # GUI仕様
├── AIgene_Complete_GUI_User_Guide.md  # ユーザーガイド
└── README.md                         # このファイル
```

### 📁 主要ディレクトリの説明

- **src/**: 実際に動作するソースコード
- **docs/**: ドキュメント・ガイド
- **archive/**: 開発中に作成されたテスト・レポート（参考用）
- **.kiro/**: Kiro IDE設定・機能仕様
- **articles/**: 生成された記事の保存先
- **logs/**: システムログ

## 📊 パフォーマンス比較

| プロバイダー | 処理速度 | コスト効率 | 品質スコア | 技術精度 |
|-------------|----------|------------|------------|----------|
| **Gemini**  | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐   | ⭐⭐⭐⭐   |
| **GPT-5**   | ⭐⭐⭐⭐   | ⭐⭐⭐     | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Claude4** | ⭐⭐⭐     | ⭐⭐⭐     | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

## 🎯 使用例

### 基本的な記事生成

```python
from src.generators.gpt5 import GPT5SearchArticleGenerator

# GPT-5で記事生成
generator = GPT5SearchArticleGenerator()
result = await generator.generate_article(
    query="ChatGPT最新機能と活用方法",
    quality_priority=True
)

if result.success:
    print(f"タイトル: {result.title}")
    print(f"品質スコア: {result.quality_score}")
    print(f"コスト: ${result.cost:.4f}")
```

### アフィリエイト商品推薦

```python
from src.utils.affiliate_helper import generate_affiliate_recommendations_for_gui

# 記事内容に基づいたアフィリエイト商品推薦
recommendation = generate_affiliate_recommendations_for_gui(
    article_title="AIで写真を魔法のように変身させる方法",
    article_body="この記事では最新のAI技術を使って写真を...",
    blog_type="ai",
    use_ai=True  # AIを使用して商品を推薦
)

if recommendation:
    print(f"推薦商品: {recommendation.product.name}")
    print(f"商品説明: {recommendation.product.blurb}")
    print(f"Amazonリンク: {recommendation.link_url}")
```

### インライン商品リンク（NEW!）

```python
from src.utils.inline_product_linker import InlineProductLinker

# 記事本文中の商品名を自動検出してリンク化
linker = InlineProductLinker(
    api_key=os.getenv("GEMINI_API_KEY"),
    partner_tag=os.getenv("AMAZON_PARTNER_TAG")
)

# 記事本文にインライン商品リンクを適用
linked_content, link_count = linker.apply_inline_links(article_content)

print(f"✅ {link_count}個の商品名にリンクを適用しました")
print(f"変換例: NVIDIA GeForce RTX 4080 → [NVIDIA GeForce RTX 4080](Amazon検索リンク)")
```

**特徴:**
- 記事本文中の商品名をAIが自動検出
- 最初の出現箇所のみをリンク化（重複を避ける）
- 既存のマークダウンリンク内は除外
- 最大10個の商品名に対応
- 処理時間: 約10秒以内
- エラー時は元の記事を保持（安全性重視）

### プロバイダー比較

```python
from src.quality import CrossProviderQualityValidator

# 複数プロバイダーで同じクエリを生成
validator = CrossProviderQualityValidator()
comparison = await validator.compare_providers({
    'gemini': gemini_result,
    'gpt5': gpt5_result,
    'claude4': claude4_result
}, content_type='article')

print(f"最優秀: {comparison.best_provider}")
print(f"推奨事項: {comparison.recommendations}")
```

### ダッシュボード統合

```python
from src.dashboard import MonitoringSystem

# モニタリングシステム起動
monitoring = MonitoringSystem()
await monitoring.start()
```

## 🔧 高度な設定

### インライン商品リンク設定

```python
from src.utils.inline_product_linker import InlineProductLinker

# カスタム設定でインライン商品リンクを使用
linker = InlineProductLinker(
    api_key=os.getenv("GEMINI_API_KEY"),
    partner_tag=os.getenv("AMAZON_PARTNER_TAG")
)

# 記事生成器との統合
from src.generators.gemini import GeminiArticleGenerator

generator = GeminiArticleGenerator()
result = generator.generate_article_with_inline_links(
    topic="2025年のAI画像生成技術",
    enable_inline_links=True  # インライン商品リンクを有効化
)

print(f"インライン商品リンク数: {result.inline_link_count}")
```

**設定のポイント:**
- `AMAZON_PARTNER_TAG`環境変数が必須
- デフォルトでON（GUIから制御可能）
- 最大10個の商品名を検出
- 処理時間は約10秒以内
- エラー時は自動的にスキップ

### カスタムプロバイダー設定

```python
from src.config import MultiProviderConfig, ProviderConfig

# カスタム設定
config = MultiProviderConfig(
    providers={
        'gemini': ProviderConfig(
            provider_name='gemini',
            api_key='your_key',
            primary_model='gemini-2.5-pro',
            temperature=0.7,
            max_tokens=4000
        )
    },
    default_provider='gemini',
    fallback_order=['gemini', 'gpt5', 'claude4']
)
```

### アラートルール設定

```python
from src.dashboard.alert_manager import AlertRule, AlertType, AlertSeverity

# カスタムアラート
rule = AlertRule(
    id="high_cost_alert",
    name="高コストアラート",
    type=AlertType.COST_THRESHOLD,
    severity=AlertSeverity.HIGH,
    metric_name="daily_cost",
    threshold_value=20.0,
    comparison_operator=">"
)
```

## 🧪 テスト実行

```bash
# 全テスト実行
make test-all

# ユニットテストのみ
make test-unit

# 統合テストのみ
make test-integration

# カバレッジ付きテスト
make test-coverage

# プロバイダー別テスト
make test-gemini
make test-gpt5
make test-claude4
```

## 📈 メトリクス・分析

### 品質メトリクス
- **記事品質**: 7つの指標による総合評価
- **メタデータ品質**: SEO最適化度の測定
- **図解品質**: Mermaid構文と視覚効果の評価

### パフォーマンスメトリクス
- **処理時間**: プロバイダー別レスポンス時間
- **成功率**: エラー率とフォールバック頻度
- **コスト効率**: 品質あたりのコスト分析

### 使用量分析
- **時間別使用パターン**: ピーク時間の特定
- **プロバイダー分布**: 使用率の可視化
- **トレンド分析**: 使用量の傾向分析

## 🔄 アップデート・メンテナンス

### 定期メンテナンス

```bash
# 古いデータのクリーンアップ
python -m src.dashboard.data_collector --cleanup

# レポート生成
python -m src.dashboard.report_generator --type monthly

# システムヘルスチェック
python -m src.dashboard.monitoring_system --health-check
```

### 設定バックアップ

```bash
# 設定のバックアップ
cp -r .kiro/settings/ backup/settings_$(date +%Y%m%d)/
cp .env backup/env_$(date +%Y%m%d)
```

## 🤝 コントリビューション

1. **Issue報告**: バグや機能要望は[Issues](issues)で報告
2. **プルリクエスト**: 改善提案は[Pull Requests](pulls)で送信
3. **ドキュメント改善**: 誤字脱字や説明の改善も歓迎

### 開発環境セットアップ

```bash
# 開発用依存関係インストール
make install-dev

# コード品質チェック
make lint

# コードフォーマット
make format

# テスト実行
make test-all
```

## 📄 ライセンス

このプロジェクトは[MIT License](LICENSE)の下で公開されています。

## 🙏 謝辞

- **Google Gemini** - 高速で効率的なAI生成
- **OpenAI GPT-5** - 最先端の言語理解
- **Anthropic Claude** - 高精度な技術分析
- **コミュニティ** - フィードバックと改善提案

## ⚠️ 免責事項・プライバシーポリシー

**重要**: 本システムを使用する前に、必ず以下をお読みください：

📋 **[免責事項・プライバシーポリシー](DISCLAIMER_AND_PRIVACY_POLICY.md)**

本システムはAIを使用してコンテンツを生成します。以下の点にご注意ください：

- ✋ **情報の正確性保証なし**: AI生成コンテンツは必ずしも正確ではありません
- 📝 **利用者の責任**: 公開前に必ず内容を確認・編集してください
- ⚖️ **法的責任**: 公開されたコンテンツの責任は利用者にあります
- 🔍 **事実確認必須**: 重要な情報は必ず一次情報源で確認してください

詳細は[免責事項・プライバシーポリシー](DISCLAIMER_AND_PRIVACY_POLICY.md)をご確認ください。

## 📞 サポート

- **ドキュメント**: [docs/](docs/)
- **FAQ**: [docs/troubleshooting/faq.md](docs/troubleshooting/faq.md)
- **Issues**: [GitHub Issues](issues)
- **Discussions**: [GitHub Discussions](discussions)
- **免責事項**: [DISCLAIMER_AND_PRIVACY_POLICY.md](DISCLAIMER_AND_PRIVACY_POLICY.md)

---

**🚀 Multi-AI Provider System で次世代のAI記事生成を体験してください！**

**⚠️ 注意**: 本システムは記事作成の補助ツールです。生成されたコンテンツは必ず人間が確認・編集してから公開してください。

# AIgene GUI パッケージ

このパッケージは、AIgeneのGUI関連機能のみを独立させたものです。

## フォルダ構成

```
AIgene_GUI/
├── src/
│   ├── gui/                    # GUIアプリケーション
│   ├── utils/                  # ユーティリティモジュール
│   ├── collectors/             # 情報収集モジュール
│   ├── generators/             # 記事生成モジュール
│   ├── publishers/             # 投稿モジュール
│   ├── config/                 # 設定モジュール
│   ├── quality/                # 品質管理モジュール
│   ├── validators/             # 検証モジュール
│   └── mcp/                    # MCP統合モジュール
├── tests/                      # テストファイル
├── docs/                       # ドキュメント
├── start_aigene_gui.bat        # GUI起動バッチファイル
├── start_monitoring_dashboard.bat  # モニタリングダッシュボード起動バッチファイル
├── requirements.txt            # 依存関係
├── .env.example               # 環境設定ファイル例
└── README.md                  # このファイル
```

## セットアップ方法

1. 仮想環境を作成してアクティベートします:
   ```bash
   python -m venv venv
   # Windowsの場合
   venv\Scripts\activate
   # macOS/Linuxの場合
   source venv/bin/activate
   ```

2. 依存関係をインストールします:
   ```bash
   pip install -r requirements.txt
   ```

3. 環境変数を設定します:
   ```bash
   cp .env.example .env
   # .envファイルを編集してAPIキーなどを設定してください
   ```

## 使用方法

### GUIの起動
```bash
# Windowsの場合
start_aigene_gui.bat
# または
python src/gui/aigene_complete_gui.py
```

### モニタリングダッシュボードの起動
```bash
# Windowsの場合
start_monitoring_dashboard.bat
# または
python src/gui/monitoring_dashboard.py
```

## 主要機能

1. **AIgene完全版GUI**
   - Gemini/Claude 4選択
   - AI画像生成
   - HTML図解ブロック（シンプル表示）
   - リアルタイム監視
   - 記事プレビュー
   - アフィリエイト商品推薦
   - インライン商品リンク（NEW!）

2. **モニタリングダッシュボード**
   - システム状態のリアルタイム監視
   - パフォーマンスメトリクスの表示
   - エラーログの確認

## テスト

ユニットテストを実行するには:
```bash
python -m pytest tests/
```

## ドキュメント

- `docs/AIgene_Complete_GUI_Flow_Specifications.md` - GUIフロー仕様書
- `docs/gui_affiliate_overview.md` - GUIアフィリエイト拡張ガイド
