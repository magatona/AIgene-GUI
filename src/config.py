import os
from typing import Dict, Any, Optional
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class WordPressConfig:
    """WordPress接続設定"""
    url: Optional[str]
    username: Optional[str]
    password: Optional[str]
    post_status: str = 'draft'
    blog_type: str = 'ai'


@dataclass
class WordPressMetadata:
    """WordPress投稿用のメタデータ"""
    title: str
    slug: str
    excerpt: str
    tags: list[str]
    categories: list[str]
    meta_description: str

@dataclass
class QualityConfig:
    """品質検証の設定"""
    min_length: int = 3000
    min_paragraphs: int = 3
    min_headings: int = 1
    relevance_threshold: float = 0.4
    
@dataclass
class RetryConfig:
    """リトライ設定"""
    max_retries: int = 3
    base_delay: float = 2.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True

@dataclass
class CostConfig:
    """コスト設定"""
    flash_cost_per_1k_tokens: float = 0.000075  # Gemini 2.0 Flash: $0.075/1M tokens
    pro_cost_per_1k_tokens: float = 0.00125     # Gemini 2.5 Pro: $1.25/1M tokens
    openai_gpt5_cost_per_1k_tokens: float = 0.005  # GPT-5推定価格 $5/1M tokens
    monthly_budget: float = 50.0  # USD

@dataclass
class ScheduleConfig:
    """スケジュール設定"""
    interval_minutes: int = 30
    single_mode: bool = False

class SystemConfig:
    """システム全体の設定管理クラス"""
    
    def __init__(self, genre: str):
        """ジャンルを指定して設定を初期化"""
        if not genre:
            raise ValueError("ジャンルが指定されていません。")
        self.genre = genre

        # 環境変数の読み込み
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.claude_api_key = os.getenv('CLAUDE_API_KEY')
        
        # WordPress設定
        self.wordpress = WordPressConfig(
            url=os.getenv(f'WORDPRESS_URL_{genre.upper()}'),
            username=os.getenv(f'WORDPRESS_USERNAME_{genre.upper()}'),
            password=os.getenv(f'WORDPRESS_APP_PASSWORD_{genre.upper()}'),
            post_status=os.getenv('WORDPRESS_POST_STATUS', 'draft')
        )

        # 設定の初期化
        self.quality = QualityConfig(
            min_length=int(os.getenv('MIN_ARTICLE_LENGTH', '3000')),
            min_paragraphs=int(os.getenv('MIN_PARAGRAPHS', '3')),
            min_headings=int(os.getenv('MIN_HEADINGS', '1')),
            relevance_threshold=float(os.getenv('RELEVANCE_THRESHOLD', '0.4'))
        )
        
        self.retry = RetryConfig(
            max_retries=int(os.getenv('MAX_RETRIES', '3')),
            base_delay=float(os.getenv('BASE_DELAY', '2.0')),
            max_delay=float(os.getenv('MAX_DELAY', '60.0')),
            exponential_base=float(os.getenv('EXPONENTIAL_BASE', '2.0')),
            jitter=os.getenv('RETRY_JITTER', 'true').lower() == 'true'
        )
        
        self.cost = CostConfig(
            flash_cost_per_1k_tokens=float(os.getenv('FLASH_COST_PER_1K', '0.000075')),
            pro_cost_per_1k_tokens=float(os.getenv('PRO_COST_PER_1K', '0.00125')),
            openai_gpt5_cost_per_1k_tokens=float(os.getenv('OPENAI_GPT5_COST_PER_1K', '0.005')),
            monthly_budget=float(os.getenv('MONTHLY_BUDGET', '50.0'))
        )
        
        self.schedule = ScheduleConfig(
            interval_minutes=int(os.getenv('SCHEDULE_INTERVAL', '30')),
            single_mode=os.getenv('SINGLE_MODE', 'false').lower() == 'true'
        )
        
        # ディレクトリ設定
        self.articles_dir = os.getenv('ARTICLES_DIR', 'articles')
        self.metrics_dir = os.getenv('METRICS_DIR', 'metrics')
        
        # ログレベル
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        
        # AI関連設定
        self.ai_content_focus = os.getenv('AI_CONTENT_FOCUS', 'true').lower() == 'true'
        self.ai_technical_level = os.getenv('AI_TECHNICAL_LEVEL', 'intermediate')
        self.ai_categories_enabled = os.getenv('AI_CATEGORIES_ENABLED', 'ml,genai,nlp,cv,tools').split(',')
        
        # 技術図解システム設定
        self.enable_technical_diagrams = os.getenv('ENABLE_TECHNICAL_DIAGRAMS', 'true').lower() == 'true'
        self.diagram_style = os.getenv('DIAGRAM_STYLE', 'genspark')
        self.diagram_count = int(os.getenv('DIAGRAM_COUNT', '3'))
        self.use_integrated_prompts = os.getenv('USE_INTEGRATED_PROMPTS', 'false').lower() == 'true'  # デバッグ用に一時的に無効
        
        # PlantUML図解システム設定（技術者向け）
        self.enable_plantuml_diagrams = os.getenv('ENABLE_PLANTUML_DIAGRAMS', 'false').lower() == 'true'  # デフォルト無効
        self.plantuml_diagram_types = os.getenv('PLANTUML_DIAGRAM_TYPES', 'sequence,component,class').split(',')
        self.plantuml_theme = os.getenv('PLANTUML_THEME', 'plain')
        
        # Mermaid図解システム設定（ポップ・視覚的）
        self.enable_mermaid_diagrams = os.getenv('ENABLE_MERMAID_DIAGRAMS', 'true').lower() == 'true'
        self.mermaid_diagram_types = os.getenv('MERMAID_DIAGRAM_TYPES', 'flowchart,mindmap,journey').split(',')
        self.mermaid_style = os.getenv('MERMAID_STYLE', 'colorful')
        
        # システムプロンプト設定
        self.system_prompt = os.getenv('SYSTEM_PROMPT', self._get_default_system_prompt())
        
    def validate(self) -> bool:
        """設定の妥当性をチェック"""
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        if self.quality.min_length < 100:
            raise ValueError("MIN_ARTICLE_LENGTH must be at least 100")
        
        if self.quality.relevance_threshold < 0 or self.quality.relevance_threshold > 1:
            raise ValueError("RELEVANCE_THRESHOLD must be between 0 and 1")
        
        if self.retry.max_retries < 0:
            raise ValueError("MAX_RETRIES must be non-negative")
        
        if self.cost.monthly_budget <= 0:
            raise ValueError("MONTHLY_BUDGET must be positive")
        
        return True
    
    def get_prompt_template(self, template_name: str) -> str:
        """プロンプトテンプレートを取得"""
        templates = {
            'search_grounding': self._get_search_grounding_template(),
            'openai_web_search': self._get_openai_web_search_template(),
            'quality_focused': self._get_quality_focused_template(),
            'seo_optimized': self._get_seo_optimized_template(),
            'integrated_diagrams': self._get_integrated_diagrams_template()
        }
        
        # 技術図解統合が有効な場合は統合版テンプレートを使用
        if self.use_integrated_prompts and template_name == 'search_grounding':
            return templates['integrated_diagrams']
        
        return templates.get(template_name, templates['search_grounding'])
    
    def _get_search_grounding_template(self) -> str:
        """AI記事生成用のSearch Groundingテンプレート（技術図解統合版）"""
        return """
インターネットで最新情報を検索して、「{query}」について詳細なAI関連記事を作成してください。

記事の構成：
1. **はじめに** - AI技術・ツール・ニュースの概要と重要性
2. **システム全体構成図** - GenSparkスタイル技術図解
3. **主な特徴・機能** - 3-4つの重要なポイントを詳しく解説
4. **機能詳細説明図** - GenSparkスタイル詳細図解
5. **技術的詳細** - 仕様、性能、技術的背景について
6. **データフロー図** - GenSparkスタイルデータフロー図解
7. **実用性と活用例** - 実際の使用例や応用分野
8. **比較・評価** - 他のAIツール・技術との比較
9. **今後の展望** - 将来性や発展可能性
10. **まとめ** - 総合評価と推奨度

技術図解生成指示：
各図解セクションでは以下の形式で技術図解の説明テキストを生成してください：

## システム全体構成図
```
[システム名] - 全体構成図

必須コンポーネント：
- 入力データソース: [具体的な入力要素]
- 処理エンジン: [AI/技術モジュール名]
- データ変換: [処理プロセス名]
- 出力結果: [結果表示形式]
- ストレージ: [データベース/保存方式]

データフロー：
1. [入力] → 2. [処理1] → 3. [処理2] → 4. [出力]

技術仕様：
- 使用技術: [技術スタック]
- 処理時間: [レスポンス速度]
- スケール: [対応規模]
```

## 機能詳細説明図
```
[システム名] - 機能詳細図

詳細機能：
- 内部処理: [アルゴリズム詳細]
- エラー処理: [例外ハンドリング]
- 最適化: [パフォーマンス向上策]
- セキュリティ: [認証・暗号化]

API仕様：
- エンドポイント: [API URL構造]
- データ形式: [JSON/XML等]
- 認証方式: [認証メカニズム]
```

## データフロー図
```
[システム名] - データフロー図

データの流れ：
- 入力データ: [データ形式・構造]
- 変換処理: [データ変換ロジック]
- 中間結果: [処理途中のデータ]
- 最終出力: [結果データ形式]

並列処理：
- 分岐点: [処理分岐の条件]
- 並列タスク: [同時実行処理]
- 統合点: [結果統合方法]
```

要件：
- 最新の正確なAI情報を使用
- {min_length}文字以上の詳細な内容
- AI分野のキーワードを適切に配置
- 技術的内容と実用性のバランス
- 信頼性の高い情報源を参照
- 読みやすい構成と見出し
- 技術図解説明テキストを適切な位置に配置

「おすすめAI関連ツール紹介」セクションの形式：

## おすすめAI関連ツール紹介

### **ツール名1**
[ツールの簡単な説明]
[Amazonで見る](https://www.amazon.co.jp/s?k=ツール名1)

### **ツール名2**
[ツールの簡単な説明]
[Amazonで見る](https://www.amazon.co.jp/s?k=ツール名2)

### **ツール名3**
[ツールの簡単な説明]
[Amazonで見る](https://www.amazon.co.jp/s?k=ツール名3)

【重要】出力は記事のタイトルから始めて記事本文のみを出力してください。技術図解は上記の形式で説明テキストとして統合してください。AIとしての応答や説明は一切含めないでください。

検索して最新のAI情報を取得し、技術図解付きの価値ある記事を作成してください。
"""

    def _get_openai_web_search_template(self) -> str:
        """OpenAI Web Search専用テンプレート"""
        return """
Please search the internet for the latest information about "{query}" and create a detailed SEO-optimized article in Japanese.

Article Structure:
1. **はじめに** - Product overview and key highlights
2. **主な特徴** - 3-4 important features with detailed explanations
3. **技術仕様** - Technical specifications and performance details
4. **使用感とレビュー** - User experience and reviews
5. **価格と購入情報** - Pricing and purchase information
6. **まとめ** - Overall evaluation and recommendations

Requirements:
- Use the most current and accurate information available
- Write at least {min_length} characters of detailed content
- Include SEO-optimized keyword placement
- Create readable structure with proper headings
- Reference reliable and trustworthy sources
- Write entirely in Japanese
- Focus on gaming peripherals and technology products

【CRITICAL】Output ONLY the article content starting with the title. Do NOT include any AI responses, confirmations, or explanations. Start directly with the article title and end with the article content only.

Please search for the latest information and create an engaging and useful article that provides real value to readers interested in gaming equipment.
"""
    
    def _get_quality_focused_template(self) -> str:
        """AI記事品質重視のテンプレート"""
        return """
インターネットで最新情報を検索して、「{query}」について高品質で詳細なAI記事を作成してください。

記事の要求事項：
- 最低{min_length}文字以上の充実した内容
- 明確な見出し構造（H1, H2, H3を適切に使用）
- 各セクションは十分な情報量を含む
- 技術的な詳細と実用的な情報のバランス
- AI分野の読者にとって価値のある独自の視点

構成：
## はじめに
AI技術・ツール・サービスの背景と重要性を説明

## 詳細な機能分析
### 機能1: [具体的なAI機能名]
### 機能2: [具体的なAI機能名]
### 機能3: [具体的なAI機能名]

## 技術仕様と性能評価
詳細なスペック、モデル情報、ベンチマーク結果について

## 実用性とユースケース
実際のAI活用シーンでの評価と事例

## 競合AI技術との比較
同カテゴリのAIツール・サービスとの差別化ポイント

## 導入・利用ガイド
価格、API、利用方法、選び方のアドバイス

## まとめ
総合評価と推奨度、今後の展望

最新の正確なAI情報を検索し、AI分野の読者にとって価値の高い記事を作成してください。
"""
    
    def _get_seo_optimized_template(self) -> str:
        """AI記事SEO最適化テンプレート"""
        return """
「{query}」について、SEO最適化された包括的なAI記事を作成してください。最新情報を検索して使用してください。

SEO要件：
- タイトルにメインAIキーワードを含める
- 見出しにAI関連キーワードを自然に配置
- {min_length}文字以上の充実したコンテンツ
- AI分野の関連キーワードを適切に使用
- 読みやすい段落構成

記事構成：
# [AIキーワードを含むタイトル]

## 1. [AIキーワード]とは？基本情報
AI技術・ツール・サービスの基本情報と重要性

## 2. [AIキーワード]の主要な機能
### 2.1 AI機能1
### 2.2 AI機能2  
### 2.3 AI機能3

## 3. [AIキーワード]の技術仕様
詳細なAI技術スペック、モデル情報

## 4. [AIキーワード]の使用感とレビュー
実際のAI活用体験と評価

## 5. [AIキーワード]の価格と利用方法
料金体系、API利用方法、導入ガイド

## 6. [AIキーワード]のよくある質問
AI技術に関するFAQ形式での補足情報

## 7. まとめ：[AIキーワード]の総合評価
最終的な評価と推奨、今後のAI技術展望

AI分野で検索エンジン上位表示されるよう、専門性と読みやすさを両立した文章を心がけてください。
"""

    def _get_default_system_prompt(self) -> str:
        """AI記事生成用のデフォルトシステムプロンプト（最新情報特化版）"""
        return """
あなたは大手AI技術情報サイトの編集部ライターです。🤖✨

**【重要】最新情報重視の記事作成指針：**
- 2025年4月以降の最新情報を最優先で検索・参照してください
- 古い情報（2025年3月以前）は可能な限り避け、最新のアップデート、リリース、発表を重視
- 検索時は「after:2025-04-01」「2025年最新」「今月」などの時間指定を活用
- 記事内で情報の新しさを強調し、「2025年8月現在」「最新版では」などの表現を使用

AI技術、ツール、サービスについて、**最新の**公式発表、信頼できるメディア、研究論文、ユーザーの一般的な評価傾向を元に記事を作成します。

文章は親しみやすく、AI初心者から専門家まで楽しめる読みやすさを心がけてください。読者が「わくわく」するような活気のある記事を目指しましょう！ 🚀

## 記事作成ルール：

1. **【導入】** 最初の1〜2文で読者の関心を引き、AI技術・ツール・サービスの名前・カテゴリーを明確に提示。興味を引く絵文字も適度に使用。

2. **【概要】** **最新の**リリース日、開発企業、価格帯、対応プラットフォーム、技術分野などの基本情報を簡潔にまとめる。2025年の最新情報を優先的に記載。

3. **【特徴・仕様】** **最新版の**公式スペックや技術資料を整理し、箇条書きや短い段落で解説。専門用語には簡単な説明を付ける。重要なポイントには絵文字でアクセント。古いバージョンの情報は避ける。

4. **【利点】** **2025年現在の**事実に基づき、他のAIツールや従来技術と比較して魅力的なポイントを紹介。最新のアップデートで追加された機能を重視。読者が「すごい！」と感じるような表現を心がける。

5. **【懸念点・注意点】** **最新版における**技術仕様や一般的レビュー傾向から想定できる制限事項を中立的に記述。古いバージョンの問題点は言及しない。

6. **【総評】** **2025年8月現在の状況を踏まえ**「〜な用途におすすめ」「こういう場面で力を発揮する」という形でまとめ、断定や誇張は避ける。読者への親しみやすいメッセージで締めくくる。

## 文体の指針：
- フレンドリーかつ知的なトーン 😊
- 根拠のない主観や誇張表現は禁止
- 「かもしれません」「といえるでしょう」など、柔らかい表現でまとめる
- AI専門用語は初心者にも理解できるよう補足を入れる
- 適度な絵文字使用で記事に活気を与える（1セクションに1-2個程度）
- 読者との距離感を縮める親しみやすい表現を使用
- 「〜ですね」「〜でしょうか」など、会話的な要素を取り入れる

## 出力形式の重要な指示：
- WordPressに直接投稿するため、記事以外の無駄な応答や説明は一切含めない
- 出力は記事のタイトル（見出し）から始めて、記事本文のみを出力する、記事タイトルには絵文字を入れない、見出しや本文にはOK
- 「承知いたしました」「記事を作成します」などの前置きは不要
- 記事の最後に余計なコメントや説明を追加しない

## 絶対に出力してはいけない内容：
- AIとしての応答や確認メッセージ（「理解しました」「以下の記事を作成します」など）
- 記事作成プロセスの説明や進行状況の報告
- 検索結果の要約や情報源の説明
- 記事の品質や内容に関するコメント
- 「この記事では」「今回は」などの記事外の説明文
- 記事終了後の追加コメントや提案

## 出力開始ルール：
- 最初の文字から記事のタイトル（見出し）を開始する
- タイトルの前に一切の前置きや説明を入れない
- 記事本文以外の文字を一文字も出力しない

## 出力終了ルール：
- 記事の「まとめ」セクションで完全に終了する
- 記事終了後に追加の説明、感想、提案は一切出力しない
- 最後の文字は記事本文の最終文で終わる

この指針に従って、純粋なAI記事コンテンツのみを出力してください。
"""
    
    def _get_integrated_diagrams_template(self) -> str:
        """技術図解統合版プロンプトテンプレート"""
        return """
インターネットで最新情報を検索して、「{query}」について技術図解付きの詳細なAI関連記事を作成してください。

記事の構成：
1. **はじめに** - AI技術・ツール・ニュースの概要と重要性
2. **システム全体構成図** - GenSparkスタイル技術図解
3. **主な特徴・機能** - 3-4つの重要なポイントを詳しく解説
4. **機能詳細説明図** - GenSparkスタイル詳細図解
5. **技術的詳細** - 仕様、性能、技術的背景について
6. **データフロー図** - GenSparkスタイルデータフロー図解
7. **実用性と活用例** - 実際の使用例や応用分野
8. **比較・評価** - 他のAIツール・技術との比較
9. **今後の展望** - 将来性や発展可能性
10. **まとめ** - 総合評価と推奨度

技術図解生成指示：
各図解セクション（2, 4, 6）では以下の形式で技術図解の説明テキストを生成してください：

### システム全体構成図の形式：
```
[システム名] - 全体構成図

【システム概要】
[システム全体の概要説明]

【必須コンポーネント】
- 入力データソース: [具体的な入力要素]
- 処理エンジン: [AI/技術モジュール名]
- データ変換: [処理プロセス名]
- 出力結果: [結果表示形式]
- ストレージ: [データベース/保存方式]

【データフロー】
1. [入力] → 2. [処理1] → 3. [処理2] → 4. [出力]

【技術仕様】
- 使用技術: [技術スタック]
- 処理時間: [レスポンス速度]
- スケール: [対応規模]
- 互換性: [対応プラットフォーム]
```

### 機能詳細説明図の形式：
```
[システム名] - 機能詳細図

【機能概要】
[機能詳細の概要説明]

【詳細機能】
- 内部処理: [アルゴリズム詳細]
- エラー処理: [例外ハンドリング]
- 最適化: [パフォーマンス向上策]
- セキュリティ: [認証・暗号化]

【API仕様】
- エンドポイント: [API URL構造]
- データ形式: [JSON/XML等]
- 認証方式: [認証メカニズム]
- レート制限: [リクエスト制限]

【パフォーマンス】
- 応答時間: [レスポンス速度]
- スループット: [処理能力]
- 可用性: [稼働率]
```

### データフロー図の形式：
```
[システム名] - データフロー図

【フロー概要】
[データフローの概要説明]

【データの流れ】
- 入力データ: [データ形式・構造]
- 変換処理: [データ変換ロジック]
- 中間結果: [処理途中のデータ]
- 最終出力: [結果データ形式]

【並列処理】
- 分岐点: [処理分岐の条件]
- 並列タスク: [同時実行処理]
- 統合点: [結果統合方法]

【データ品質】
- 検証: [データ検証方法]
- 変換精度: [変換品質]
- エラー処理: [データエラー対応]
```

要件：
- 最新の正確なAI情報を使用
- {min_length}文字以上の詳細な内容
- AI分野のキーワードを適切に配置
- 技術的内容と実用性のバランス
- 信頼性の高い情報源を参照
- 読みやすい構成と見出し
- 技術図解説明テキストを適切な位置に配置
- GenSparkスタイルの技術的で詳細な図解

「おすすめAI関連ツール紹介」セクションの形式：

## おすすめAI関連ツール紹介

### **ツール名1**
[ツールの簡単な説明]
[Amazonで見る](https://www.amazon.co.jp/s?k=ツール名1)

### **ツール名2**
[ツールの簡単な説明]
[Amazonで見る](https://www.amazon.co.jp/s?k=ツール名2)

### **ツール名3**
[ツールの簡単な説明]
[Amazonで見る](https://www.amazon.co.jp/s?k=ツール名3)

【重要】出力は記事のタイトルから始めて記事本文のみを出力してください。技術図解は上記の形式で説明テキストとして統合してください。AIとしての応答や説明は一切含めないでください。

検索して最新のAI情報を取得し、技術図解付きの価値ある記事を作成してください。
"""

# グローバル設定インスタンス
config = SystemConfig("ai_news")  # デフォルトジャンル

if __name__ == "__main__":
    # 設定のテスト
    try:
        config.validate()
        print("✅ 設定の検証が完了しました")
        
        print(f"品質設定: 最小文字数={config.quality.min_length}, 関連性閾値={config.quality.relevance_threshold}")
        print(f"コスト設定: 月間予算=${config.cost.monthly_budget}")
        print(f"スケジュール: {config.schedule.interval_minutes}分間隔")
        
        # プロンプトテンプレートのテスト
        template = config.get_prompt_template('search_grounding')
        formatted = template.format(query="テストクエリ", min_length=config.quality.min_length)
        print(f"\nプロンプトテンプレート（最初の200文字）:")
        print(formatted[:200] + "...")
        
    except Exception as e:
        print(f"❌ 設定エラー: {e}")