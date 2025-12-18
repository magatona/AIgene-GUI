#!/usr/bin/env python3
"""
Claude 4 Sonnet 記事生成器

Anthropic Claude 4 Sonnetを使用した高品質記事生成システム
"""

import os
import logging
import requests
import json
import re
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class Claude4ArticleGenerator:
    """Claude 4 Sonnet記事生成クラス"""
    
    def __init__(self, blog_type: str = "ai", model: Optional[str] = None):
        """初期化
        
        Args:
            blog_type: ブログタイプ ("ai", "gaming", "note", "rakuten_room", "premium")。デフォルトは "ai"
            model: 使用するClaudeモデル（指定しない場合はフォールバックリストを使用）
        """
        self.api_key = os.getenv('CLAUDE_API_KEY')
        if not self.api_key:
            raise ValueError("CLAUDE_API_KEY環境変数が設定されていません")
        
        # ブログタイプの設定（無効な値の場合はデフォルトにフォールバック）
        if blog_type not in ["ai", "gaming", "note", "rakuten_room", "premium"]:
            logger.warning(f"無効なブログタイプ '{blog_type}' が指定されました。デフォルトの 'ai' を使用します。")
            blog_type = "ai"
        self.blog_type = blog_type
        self.api_url = "https://api.anthropic.com/v1/messages"
        
        # 最新Claudeモデルのフォールバックリスト（優先順）
        if model:
            # 特定のモデルが指定された場合は、それを最優先にしてフォールバックリストを構築
            self.models = [
                model,
                "claude-sonnet-4-5-20250929",      # 最新のClaude Sonnet 4
                "claude-3-5-sonnet-20241022",      # Claude 3.5 Sonnet最新版
                "claude-3-5-haiku-20241022",       # Claude 3.5 Haiku最新版
                "claude-3-sonnet-20240229"         # Claude 3 Sonnet安定版
            ]
            # 重複を削除
            self.models = list(dict.fromkeys(self.models))
        else:
            self.models = [
                "claude-sonnet-4-5-20250929",      # 最新のClaude Sonnet 4
                "claude-3-5-sonnet-20241022",      # Claude 3.5 Sonnet最新版
                "claude-3-5-haiku-20241022",       # Claude 3.5 Haiku最新版
                "claude-3-sonnet-20240229"         # Claude 3 Sonnet安定版
            ]
        
        self.headers = {
            'Content-Type': 'application/json',
            'x-api-key': self.api_key,
            'anthropic-version': '2023-06-01'
        }
        
        logger.info(f"Claude記事生成器を初期化しました (ブログタイプ: {self.blog_type}, 利用可能モデル: {len(self.models)}個)")
    
    def generate_article_with_inline_links(self, topic: str, enable_inline_links: bool = True) -> 'ArticleResult':
        """
        記事を生成し、インライン商品リンクを適用
        
        Args:
            topic: 記事のトピック
            enable_inline_links: インライン商品リンクを有効にするか（デフォルト: True）
            
        Returns:
            ArticleResult: 記事生成結果（inline_link_countフィールドを含む）
        """
        # 1. 記事生成
        result = self.generate_article(topic)
        
        # 2. インライン商品リンク適用
        if enable_inline_links and result.success:
            try:
                from src.utils.inline_product_linker import InlineProductLinker
                
                logger.info("🔗 インライン商品リンク適用中...")
                
                # GeminiのAPIキーを使用（商品名検出用）
                gemini_api_key = os.getenv('GEMINI_API_KEY')
                if not gemini_api_key:
                    logger.warning("⚠️ GEMINI_API_KEYが設定されていないため、インライン商品リンクをスキップします")
                    result.inline_link_count = 0
                    return result
                
                linker = InlineProductLinker(
                    api_key=gemini_api_key,
                    partner_tag=os.getenv("AMAZON_PARTNER_TAG", "")
                )
                
                linked_content, link_count = linker.apply_inline_links(result.content)
                result.content = linked_content
                result.inline_link_count = link_count
                
                if link_count > 0:
                    logger.info(f"✅ {link_count}個の商品名にリンクを適用しました")
                else:
                    logger.info("ℹ️ インライン商品リンクは適用されませんでした")
                    
            except Exception as e:
                logger.warning(f"⚠️ インライン商品リンク適用中にエラーが発生しました: {e}")
                logger.debug(f"エラー詳細: {type(e).__name__}: {str(e)}")
                # エラーが発生しても元の記事は保持
                result.inline_link_count = 0
        else:
            result.inline_link_count = 0
            if not enable_inline_links:
                logger.info("ℹ️ インライン商品リンク機能は無効化されています")
        
        return result
    
    def generate_article(self, topic: str) -> 'ArticleResult':
        """記事を生成（フォールバック式）"""
        prompt = self._build_prompt(topic)
        
        for model_name in self.models:
            try:
                logger.info(f"🤖 {model_name}で記事生成を試行中...")
                
                data = {
                    "model": model_name,
                    "max_tokens": 4096,
                    "temperature": 0.7,
                    "system": "You are a professional tech blogger. Your output must be a single valid JSON object as requested, with no other text or explanations.",
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                }
                
                response = requests.post(
                    self.api_url,
                    headers=self.headers,
                    json=data,
                    timeout=180
                )
                
                if response.status_code == 200:
                    result = response.json()
                    raw_text = result.get('content', [{}])[0].get('text', '{}')
                    
                    # 1. 生コード検出
                    from src.utils.raw_code_detector import RawCodeDetector
                    detection_result = RawCodeDetector.detect_raw_code_patterns(raw_text)
                    
                    if detection_result['severity'] == 'error':
                        logger.error(f"🚨 生コード検出: {detection_result['issues']}")
                        sample_length = int(os.getenv('RAW_CODE_LOG_SAMPLE_LENGTH', '500'))
                        logger.debug(f"レスポンスサンプル: {raw_text[:sample_length]}...")
                    
                    # 2. JSON解析
                    try:
                        # まずJSONブロックを探す（```json ... ```）
                        json_match = re.search(r'```json\s*\n(.*?)\n```', raw_text, re.DOTALL)
                        if json_match:
                            json_str = json_match.group(1)
                            article_data = json.loads(json_str)
                            logger.debug("JSONブロック（```json）から解析しました")
                        else:
                            # 生のJSONオブジェクトを探す（{ ... }）
                            start_idx = raw_text.find('{')
                            end_idx = raw_text.rfind('}')
                            
                            if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                                json_str = raw_text[start_idx:end_idx+1]
                                logger.debug("生のJSONオブジェクトを検出しました")
                                article_data = json.loads(json_str)
                            else:
                                # JSONが見つからない場合、フォールバックで情報を抽出
                                logger.warning("JSON形式が見つかりません。フォールバック処理を使用します")
                                article_data = self._parse_fallback(raw_text)
                    except json.JSONDecodeError as e:
                        logger.error(f"JSONの解析に失敗しました: {e}")
                        logger.debug(f"レスポンス: {raw_text[:500]}...")
                        article_data = self._parse_fallback(raw_text)

                    title = article_data.get("title", "No Title")
                    content = article_data.get("content", "")
                    slug = article_data.get("slug", "")
                    meta_description = article_data.get("meta_description", "")
                    
                    # 3. コンテンツのクリーニング
                    if content:
                        from src.utils.raw_code_cleaner import RawCodeCleaner
                        
                        cleaned_content, cleaning_report = RawCodeCleaner.clean_content(content)
                        
                        if cleaning_report['cleaned']:
                            logger.warning(f"⚠️ 生コードを除去しました: {cleaning_report['operations']}")
                            logger.info(f"   元の文字数: {cleaning_report['original_length']:,}文字")
                            logger.info(f"   除去後: {cleaning_report['cleaned_length']:,}文字")
                            content = cleaned_content
                    
                    # JSONエスケープされた改行文字を実際の改行に変換
                    if '\\n' in content:
                        content = content.replace('\\n', '\n').replace('\\r', '\r')
                        content = content.replace('\\"', '"').replace("\\'", "'")
                        logger.debug("コンテンツ内のエスケープ文字を変換しました")
                    
                    # 4. 品質検証
                    enable_validation = os.getenv('ENABLE_RAW_CODE_DETECTION', 'true').lower() in {'1', 'true', 'yes'}
                    if enable_validation and content:
                        from src.utils.article_validator import ArticleValidator
                        
                        validation_result = ArticleValidator.validate_article(content, title)
                        
                        if not validation_result['valid']:
                            logger.error(f"❌ 記事検証失敗: {validation_result['errors']}")
                        
                        if validation_result['warnings']:
                            logger.warning(f"⚠️ 記事検証警告: {validation_result['warnings']}")
                        
                        logger.info(f"📊 記事メトリクス: {validation_result['metrics']}")

                    logger.info(f"✅ {model_name}で記事生成完了: {title}")
                    
                    return ArticleResult(
                        success=True,
                        content=content,
                        title=title,
                        slug=slug,
                        meta_description=meta_description,
                        quality_score=0.85,
                        error=None,
                        model_used=model_name
                    )
                else:
                    logger.warning(f"⚠️ {model_name}でAPIエラー: {response.status_code} - {response.text}")
                    continue
                    
            except Exception as e:
                logger.warning(f"❌ {model_name}で記事生成失敗: {e}")
                continue
        
        # 全てのモデルで失敗した場合
        error_msg = "全てのClaudeモデルで記事生成に失敗しました"
        logger.error(error_msg)
        return ArticleResult(success=False, content="", title="", slug="", meta_description="", quality_score=0.0, error=error_msg, model_used=None)

    def _build_prompt(self, topic: str) -> str:
        """ブログタイプに応じたプロンプトを構築"""
        if self.blog_type == "gaming":
            return self._build_gaming_prompt(topic)
        elif self.blog_type == "note":
            return self._build_note_prompt(topic)
        elif self.blog_type == "lifestyle":
            return self._build_lifestyle_prompt(topic)
        else:
            return self._build_ai_prompt(topic)
    
    def _build_ai_prompt(self, topic: str) -> str:
        """AIブログ用プロンプト（技術的深さ重視）"""
        # 最新モデル情報を自然に含める
        model_context = self._get_model_context_if_relevant(topic)
        context_section = f"\n\n【参考情報】{model_context}" if model_context else ""
        
        # アフィリエイトタグを取得
        amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "")
        affiliate_instruction = ""
        
        if amazon_tag:
            # 簡潔化されたアフィリエイト指示
            affiliate_instruction = f"""

【重要】具体的な商品名（例: NVIDIA GeForce RTX 4090）を言及する際は、
Markdownリンク形式 [商品名](https://www.amazon.co.jp/s?k=商品名&tag={amazon_tag}) で記載してください。
一般的なカテゴリー名（例: グラフィックボード）にはリンクを付けないでください。
"""
        
        return f"""
以下のトピックについて、信頼できる情報源に基づいた高品質な記事を生成してください。

トピック: {topic}{context_section}

【重要】トピックの本質を理解してください：
- トピックが「AIツール」や「AI技術」について → AI技術の詳細を説明
- トピックが「AIがおすすめする〇〇」について → 〇〇の商品やサービスを紹介（AIは推薦手段として言及）
- トピックが「健康」「サプリ」「ガジェット」など → その分野の商品・サービスを中心に紹介
- AIはあくまで「情報を提供する手段」として自然に言及し、記事の主役にしない

【記事の方向性】
- トピックの内容を分かりやすく、楽しく紹介
- 正確な情報を保ちつつ、親しみやすい表現を使用
- 客観的な情報と公開されているデータに基づいて説明
- 読者がワクワクするような情報を提示
- トピックに応じて、AI技術、商品レビュー、ライフハック、健康情報など柔軟に対応

【対象読者】
- トピックに興味がある一般の方
- 信頼できる情報を求めている人
- 実用的な情報を求めている人
- 購入や導入を検討している人

【記事の構成】
1. はじめに（なぜこの技術が注目されているのか）
2. 技術の概要（分かりやすく噛み砕いて説明）
3. 実際の使用例・活用シーン
4. メリットとデメリット（正直に）
5. 今後の展望と可能性
6. まとめ

【文体とトーン】
- フレンドリーで親しみやすい
- 専門用語は使うが、必ず分かりやすく説明
- 「です・ます」調で丁寧に
- 読者に語りかけるような自然な文章
- 熱意と情熱を感じさせる
- 難しい概念は具体例や比喩を使って説明
{affiliate_instruction}

【重要な注意事項】
- ❌ プログラムコードやコードスニペットは含めないでください
- ❌ 技術的すぎる実装の詳細は避けてください
- ✅ 代わりに、技術の仕組みを日常的な例えで説明してください
- ✅ 「例えば〜のような感じです」といった表現を使ってください

【正確性と誠実性の重要なガイドライン】
❌ **絶対に使わない表現:**
- 「実際に使ってみました」「テストしました」「検証しました」「試してみました」
- 「私が〜したところ」「使用してみた結果」「体験してみて」
- 具体的な測定値（例: 「4.2ms」「平均380fps」「効果が3倍」）
- 測定方法の記述（例: 「Audacityで測定」「実験により確認」）
- 架空の体験談や個人的なエピソード
- 「※これは実際の○○ではありません」などの注釈（不要）

✅ **推奨される客観的表現:**
- 「メーカー公式スペックによると」「仕様書では〜と記載」
- 「レビューによれば」「ユーザーの評価では」「専門家の分析では」
- 「一般的に〜と言われています」「業界では〜と評価」
- 「スペックから推測すると」「理論上は〜が期待できます」
- 「公開されているデータでは」「公式情報によると」
- 「〜と考えられます」「〜の可能性があります」「〜が想定されます」

✅ **想定シーンの書き方（客観的に）:**
- ❌ 「私が朝食を作る時に使ってみたら便利でした」
- ✅ 「朝食の準備時に活用すれば、時短につながると考えられます」
- ❌ 「使ってみて驚いたのは」
- ✅ 「注目すべき点は」「特筆すべき特徴として」

【記事本文(`content`)の要件】
- **文字数**: 3000文字以上
- **形式**: Markdown形式
- **開始**: 必ず「# [記事タイトル]」で開始
- **情報の正確性**: 公開されている情報や一般的に知られている事実に基づく
- **視覚的要素**: 適切な見出し構造と段落分け
- **具体例**: 客観的な使用シーンや公開されているレビューに基づく説明

【メタデータ要件】
1. **タイトル（title）**:
   - 記事内容を正確に表す魅力的なタイトル
   - SEOキーワードを含める
   - 最大60文字
   - JSONや特殊文字（```、{{、}}など）を含めない
   - 読者の興味を引く表現

2. **スラッグ（slug）**:
   - SEO最適化されたURL用スラッグ
   - 英数字とハイフン（-）のみ使用
   - 小文字のみ
   - 最大50文字
   - 日本語や特殊文字を含めない
   - 記事内容を表すキーワードを使用
   - 例: "ai-trends-2025", "machine-learning-basics"

3. **メタディスクリプション（meta_description）**:
   - 記事の要約
   - 最大160文字
   - 記事の主要ポイントを含める
   - 読者に価値を伝える
   - 検索結果でクリックを促す内容

【出力形式 - JSON】
必ず以下のキーを持つJSONオブジェクトとして出力してください。

{{
  "title": "【2025年版】キャッチーで魅力的なタイトル（数字・記号・絵文字を活用、最大60文字、JSON構造を含めない）",
  "slug": "appropriate-url-slug（英数字とハイフンのみ、小文字、最大50文字）",
  "meta_description": "160文字以内のSEO最適化された説明",
  "content": "# 記事タイトル\n\n## はじめに... (3000文字以上のMarkdown形式の記事本文)"
}}

【タイトル作成のコツ】
- ✅ 数字を使う：「5つの方法」「3つの理由」「10選」
- ✅ 疑問形を使う：「〜すべき？」「〜って本当？」
- ✅ ベネフィットを明示：「〜で成功する方法」「〜を劇的に改善」

- ❌ 地味な表現：「〜について」「〜の解説」「〜とは」
- ⚠️ 年号の使用：トピックが明確に最新トレンドや時事的な内容の場合のみ年号を使用
  - ✅ 良い例：「2025年のAI規制動向」「2025年発売の新型GPU」
  - ❌ 悪い例：「【2025年版】睡眠の質を上げる方法」（普遍的な内容に年号は不要）
- ❌ 過度な強調：「最新」「話題の」を多用しない

【重要】
- JSON形式を厳守し、それ以外のテキストは絶対に出力しないでください
- titleフィールドにはJSONコードや特殊文字を含めないでください
- slugフィールドには必ず英数字とハイフンのみを使用してください
"""
    
    def _build_gaming_prompt(self, topic: str) -> str:
        """ゲーミングブログ用プロンプト（実用性とパフォーマンス重視）"""
        # アフィリエイトタグを取得
        amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "")
        affiliate_instruction = ""
        
        if amazon_tag:
            # 簡潔化されたアフィリエイト指示
            affiliate_instruction = f"""

【重要】具体的なゲーミング製品名（例: Logitech G Pro X Superlight）を言及する際は、
Markdownリンク形式 [製品名](https://www.amazon.co.jp/s?k=製品名&tag={amazon_tag}) で記載してください。
一般的なカテゴリー名（例: ゲーミングマウス）にはリンクを付けないでください。
"""
        
        return f"""
以下のトピックについて、プロのゲーミングブロガーとして高品質な記事を生成してください。

トピック: {topic}

【記事の方向性】
トピックの内容に応じて、以下のいずれかのスタイルで記事を作成してください：

**ゲーム紹介・レビューの場合:**
- ゲームの魅力、ストーリー、ゲームプレイの特徴
- グラフィック、サウンド、操作性の評価
- どんな人におすすめか、プレイ時間の目安
- 類似ゲームとの比較

**攻略・ガイドの場合:**
- 初心者向けの基本的な進め方
- 効率的な攻略方法、おすすめの戦略
- よくある失敗とその対策
- 上級者向けのテクニック

**ゲーミングデバイス・製品紹介の場合:**
- 製品の特徴とスペック（公開情報に基づく）
- ゲーム体験の向上にどう貢献するか
- コストパフォーマンスの分析
- 他製品との比較
- FPS、レイテンシ、リフレッシュレート等の重要指標

**業界ニュース・トレンドの場合:**
- 最新の動向と背景
- ゲーマーへの影響
- 今後の展望
- コミュニティの反応

【対象読者】
- PCゲーマー、コンソールゲーマー
- カジュアルプレイヤーからコアゲーマーまで
- eスポーツファン
- ゲーム業界に興味がある人

【記事の構成（トピックに応じて柔軟に調整）】
1. はじめに（トピックの重要性・魅力）
2. メインコンテンツ（詳細な解説・分析）
3. 実用的なアドバイス・ヒント
4. 関連情報・比較
5. まとめ

【文体とトーン】
- 親しみやすく、ゲーマー目線
- 専門用語は使うが、初心者にも分かりやすく
- 公開情報に基づいた客観的な分析
- 熱意と情熱を感じさせる
{affiliate_instruction}

【記事本文(`content`)の要件】
- **文字数**: 3000文字以上
- **形式**: Markdown形式
- **開始**: 必ず「# [記事タイトル]」で開始
- **情報の正確性**: 公開されている情報や一般的に知られている事実に基づく
- **視覚的要素**: 適切な見出し構造と段落分け
- **ゲーマー視点**: 公開情報とスペックに基づいた客観的な分析

【絶対に守るべき誠実性ルール】
❌ **禁止事項（これらは絶対に書かないこと）:**
- 「実際にテストしました」「測定しました」「検証しました」
- 具体的な測定データ（例: 「4.2ms」「平均380fps」など）
- 「Audacityで測定」「オシロスコープを使用」などの測定方法
- 「10回測定して平均値を算出」などの実験手順
- 「実際に使ってみた」「プレイしてみた」などの体験談
- 架空の比較表やテスト結果

✅ **推奨される表現:**
- 「メーカー公式スペックによると」
- 「仕様書では〜と記載されています」
- 「他のレビュアーの評価では」
- 「一般的に〜と言われています」
- 「スペックから推測すると」
- 「理論上は〜が期待できます」
- 「公開されているベンチマーク結果では」

【メタデータ要件】
1. **タイトル（title）**:
   - ゲーマーの心を掴む魅力的なタイトル
   - SEOキーワードを含める
   - 最大60文字
   - JSONや特殊文字（```、{{、}}など）を含めない
   - 読者の興味を引く表現

2. **スラッグ（slug）**:
   - SEO最適化されたURL用スラッグ
   - 英数字とハイフン（-）のみ使用
   - 小文字のみ
   - 最大50文字
   - 日本語や特殊文字を含めない
   - 記事内容を表すキーワードを使用
   - 例: "gaming-mouse-guide", "fps-optimization-tips"

3. **メタディスクリプション（meta_description）**:
   - 記事の要約
   - 最大160文字
   - 記事の主要ポイントを含める
   - ゲーマーに価値を伝える
   - 検索結果でクリックを促す内容

【出力形式 - JSON】
必ず以下のキーを持つJSONオブジェクトとして出力してください。

{{
  "title": "ゲーマーの心を掴む魅力的なタイトル（最大60文字、JSON構造を含めない）",
  "slug": "gaming-related-slug（英数字とハイフンのみ、小文字、最大50文字）",
  "meta_description": "160文字以内のSEO最適化された説明",
  "content": "# 記事タイトル\n\n## はじめに... (3000文字以上のMarkdown形式の記事本文)"
}}

【重要】
- JSON形式を厳守し、それ以外のテキストは絶対に出力しないでください
- titleフィールドにはJSONコードや特殊文字を含めないでください
- slugフィールドには必ず英数字とハイフンのみを使用してください
"""
    
    def _build_note_prompt(self, topic: str) -> str:
        """note用プロンプト（汎用的で読みやすいスタイル）"""
        # Geminiと同じnote用プロンプトを使用
        amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "")
        affiliate_instruction = ""
        
        if amazon_tag:
            affiliate_instruction = f"""

【重要】具体的な商品名を言及する際は、
Markdownリンク形式 [商品名](https://www.amazon.co.jp/s?k=商品名&tag={amazon_tag}) で記載してください。
"""
        
        return f"""
以下のトピックについて、読者に価値を提供する高品質な記事を生成してください。

トピック: {topic}

【記事の方向性】
- 読者の悩みや疑問を解決する実用的な内容
- 専門的すぎず、親しみやすい表現
- 具体例や体験談を交えて説得力を持たせる

- 読者が行動したくなるような内容

【対象読者】
- トピックに興味がある一般の方
- 実用的な情報を求めている人
- 初心者から中級者まで幅広く

【記事の構成】
1. はじめに（なぜこのトピックが重要か）
2. 基本的な説明（分かりやすく）
3. 具体的な方法・事例
4. メリットとデメリット
5. おすすめの活用法
6. まとめ

【文体とトーン】
- 親しみやすく、読みやすい
- 「です・ます」調で丁寧に
- 専門用語は必ず説明を加える
- 読者に語りかけるような自然な文章
- ポジティブで前向きな表現

【正確性と誠実性の重要なガイドライン】
- ❌ 実際に使用していない製品について「実際に使ってみました」「テストしました」と書かない
- ❌ 体験していないことを体験談として書かない
- ✅ 「スペックから想定されるパフォーマンス」「仕様によると」「レビューによれば」など、情報源を明確にする
- ✅ 「〜と考えられます」「〜が期待できます」など、推測であることを明示する
- ✅ 公開されている情報やスペック、他のレビューに基づいて客観的に分析する

【絶対に守るべき誠実性ルール】
❌ **禁止事項:**
- 「実際にテストしました」「測定しました」「検証しました」
- 具体的な測定データ（例: 「4.2ms」「平均380fps」など）
- 架空の比較表やテスト結果

✅ **推奨される表現:**
- 「メーカー公式スペックによると」
- 「仕様書では〜と記載されています」
- 「他のレビュアーの評価では」
- 「スペックから推測すると」

【記事本文の要件】
- **文字数**: 2000文字以上
- **形式**: Markdown形式
- **開始**: 必ず「# [記事タイトル]」で開始
- **情報の正確性**: 公開されている情報や一般的に知られている事実に基づく
{affiliate_instruction}

【出力形式 - JSON】
必ず以下のキーを持つJSONオブジェクトとして出力してください。

{{
  "title": "【2025年版】読者の心を掴むキャッチーなタイトル（数字・疑問形を活用、最大60文字）",
  "slug": "appropriate-slug（英数字とハイフンのみ、小文字、最大50文字）",
  "meta_description": "160文字以内の説明",
  "content": "# 記事タイトル\n\n## はじめに... (2000文字以上のMarkdown本文)"
}}

【タイトル作成のコツ】
- ✅ 数字を使う：「5つの方法」「3つの理由」「10選」
- ✅ 疑問形を使う：「〜すべき？」「〜って本当？」
- ✅ ベネフィットを明示：「〜で成功する方法」「〜を劇的に改善」

- ❌ 地味な表現：「〜について」「〜の解説」「〜とは」
- ⚠️ 年号の使用：トピックが明確に最新トレンドや時事的な内容の場合のみ年号を使用
  - ✅ 良い例：「2025年のAI規制動向」「2025年発売の新型GPU」
  - ❌ 悪い例：「【2025年版】睡眠の質を上げる方法」（普遍的な内容に年号は不要）
- ❌ 過度な強調：「最新」「話題の」を多用しない

【重要】
- JSON形式を厳守し、それ以外のテキストは絶対に出力しないでください
"""
    
    def _build_lifestyle_prompt(self, topic: str) -> str:
        """生活お得情報ブログ用プロンプト（Geminiと同じ内容）"""
        amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "")
        affiliate_instruction = ""
        
        if amazon_tag:
            affiliate_instruction = f"""

【重要】具体的な商品名を言及する際は、
Markdownリンク形式 [商品名](https://www.amazon.co.jp/s?k=商品名&tag={amazon_tag}) で記載してください。
"""
        
        return f"""
以下のトピックについて、生活情報に詳しくない読者でも理解できる実用的なお得情報記事を生成してください。想定読者は主婦・学生・社会人など日常の暮らしを少し良くしたい一般層です。

トピック: {topic}

【記事の方向性】
- 読者の「知りたい」「得したい」という欲求に応える
- 具体的で今すぐ実践できる情報
- 節約・お得・便利さを明確に提示
- 親しみやすく、読者に寄り添う語り口
- 「これは役に立つ！」と思わせる価値提供
- 専門用語が出たら、必ず1文で噛み砕いて説明する

【対象読者】
- 日々の生活をより良くしたい人
- 節約や賢い買い物に興味がある人
- 新しい情報やサービスを探している人
- 20代〜40代の生活者（主婦・会社員・学生）

【記事構成】
1. はじめに（衝撃的な数字や事実で引き込む）
2. なぜ今これが重要なのか
3. 具体的な方法・選び方（メインコンテンツ）
   - STEP1 / STEP2 形式で段階的に説明
   - 専門用語には〈用語ミニ解説〉を添える
4. メリットとデメリット（正直に）
5. 今すぐできるアクションステップ
6. まとめ（初心者が最初に取り組むポイントを箇条書きで整理）

【文体とトーン】
- 親しみやすく、読みやすい
- 「です・ます」調で丁寧に
- 中学生でも理解できるシンプルな語彙を意識
- 具体的な数字や事例を豊富に
- 読者に語りかけるような自然な文章
- ポジティブで前向きな表現

【心理的テクニック】
- 損失回避：「知らないと損する」「今だけ」
- 社会的証明：「多くの人が実践」「SNSで話題」
- 具体的な数字：「月3万円」「年間36万円」「5分で完了」
- 即効性：「今すぐ」「すぐに効果」「即日」

【正確性と誠実性の重要なガイドライン】
- ❌ 実際に使用していない製品について「実際に使ってみました」と書かない
- ❌ 体験していないことを体験談として書かない
- ✅ 「公式サイトによると」「レビューによれば」など、情報源を明確にする
- ✅ 「〜と考えられます」「〜が期待できます」など、推測であることを明示する
- ✅ 個人差や注意事項を明記

【読み手への配慮】
- 長い段落は避け、3〜4文で改行する
- 固有名詞やカタカナ語には用途や効果を一言添える
- 家事や勉強の合間に読めるよう、小見出しは30文字以内に抑える
- 判断材料は表・箇条書き・チェックリストで整理する

【記事本文の要件】
- **文字数**: 2000〜3000文字
- **形式**: Markdown形式
- **開始**: 必ず「# [記事タイトル]」で開始
- **情報の正確性**: 公開されている情報や一般的に知られている事実に基づく
- **視覚的要素**: 見出し、箇条書き、太字を効果的に使用
- **具体性**: 抽象的な表現を避け、具体的な数字や事例を豊富に
{affiliate_instruction}

【出力形式 - JSON】
必ず以下のキーを持つJSONオブジェクトとして出力してください。

{{
  "title": "【2025年版】読者の心を掴むキャッチーなタイトル（数字・ベネフィットを活用、最大60文字）",
  "slug": "appropriate-slug（英数字とハイフンのみ、小文字、最大50文字）",
  "meta_description": "160文字以内の説明",
  "content": "# 記事タイトル\n\n## はじめに... (2000〜3000文字のMarkdown本文)"
}}

【タイトル作成のコツ】
- ✅ 数字を使う：「5つの方法」「月3万円」「10選」
- ⚠️ 年号は任意：トピックが最新トレンドの場合のみ「【2025年版】」等を使用（必須ではない）
- ✅ ベネフィット明示：「〜で節約」「〜でお得に」
- ✅ 疑問形：「〜すべき？」「知ってる？」
- ✅ 緊急性：「今すぐ」「期間限定」「見逃し厳禁」
- ❌ 地味な表現：「〜について」「〜の解説」「〜とは」
- ⚠️ 年号の使用：トピックが明確に最新トレンドや時事的な内容の場合のみ年号を使用
  - ✅ 良い例：「2025年のAI規制動向」「2025年発売の新型GPU」
  - ❌ 悪い例：「【2025年版】睡眠の質を上げる方法」（普遍的な内容に年号は不要）
- ❌ 過度な強調：「最新」「話題の」を多用しない

【重要】
- JSON形式を厳守し、それ以外のテキストは絶対に出力しないでください
- 読者の生活を本当に豊かにする情報を提供する
- 具体的で実践可能な内容にする
- 誠実で信頼できる情報源を心がける
"""

    def _get_model_context_if_relevant(self, topic: str) -> Optional[str]:
        """トピックに関連する場合のみ最新モデル情報を返す"""
        try:
            from src.utils.model_info_helper import ModelInfoHelper
            if ModelInfoHelper.should_include_model_info(topic):
                return ModelInfoHelper.get_model_context_for_article(topic, "claude4")
        except ImportError:
            pass
        return None

    def _parse_fallback(self, text: str) -> dict:
        """フォールバック: テキストから情報を抽出"""
        lines = text.split('\n')
        title = ""
        content_lines = []
        
        # 最初の # で始まる行をタイトルとして抽出
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith('# ') and not title:
                # タイトルを抽出（# の後の1行のみ）
                title = stripped[2:].strip()
                # タイトル行以降を本文とする
                content_lines = lines[i+1:]
                break
        
        # タイトルが見つからない場合は、最初の100文字をタイトルに
        if not title:
            title = text[:100].replace('\n', ' ').strip()
            content_lines = lines
        
        # 本文を結合
        content = '\n'.join(content_lines).strip()
        
        # スラッグ生成（日本語と特殊文字を除去、英数字とハイフンのみ）
        import unicodedata
        # 日本語を削除
        slug = ''.join(c for c in title if ord(c) < 128)
        # 小文字化
        slug = slug.lower()
        # 英数字とハイフンとスペース以外を削除
        slug = re.sub(r'[^\w\s-]', '', slug)
        # スペースをハイフンに変換
        slug = re.sub(r'[-\s]+', '-', slug)
        # 前後のハイフンを削除
        slug = slug.strip('-')
        # 最大50文字
        slug = slug[:50].strip('-')
        
        # スラッグが空の場合はデフォルト値
        if not slug:
            from datetime import datetime
            slug = f"article-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        # メタディスクリプション（本文の最初の160文字）
        meta_description = content[:160].replace('\n', ' ').strip()
        
        logger.warning(f"フォールバックパース使用: タイトル={title[:50]}...")
        logger.info(f"生成されたスラッグ: {slug}")
        
        return {
            "title": title,
            "slug": slug,
            "meta_description": meta_description,
            "content": content  # 修正: text ではなく content を返す
        }

class ArticleResult:
    """記事生成結果クラス"""
    
    def __init__(self, success: bool, content: str, title: str, slug: str, meta_description: str, quality_score: float, error: Optional[str], model_used: Optional[str] = None, inline_link_count: int = 0):
        self.success = success
        self.content = content
        self.title = title
        self.slug = slug
        self.meta_description = meta_description
        self.quality_score = quality_score
        self.error = error
        self.model_used = model_used
        self.inline_link_count = inline_link_count

# テスト用のコード
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("Claude 4 Sonnet 記事生成テスト")
    try:
        generator = Claude4ArticleGenerator()
        test_topic = "2025年のAIと人間の協業モデル"
        print(f"テストトピック: {test_topic}")
        result = generator.generate_article(test_topic)
        
        if result.success:
            print("✅ 記事生成成功")
            print(f"  モデル: {result.model_used}")
            print(f"  タイトル: {result.title}")
            print(f"  スラッグ: {result.slug}")
            print(f"  メタディスクリプション: {result.meta_description}")
            print(f"  品質スコア: {result.quality_score}")
            print(f"  文字数: {len(result.content)}")
        else:
            print(f"❌ 記事生成失敗: {result.error}")
    except Exception as e:
        print(f"テスト実行中にエラーが発生しました: {e}")
