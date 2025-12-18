#!/usr/bin/env python3
"""
Gemini記事生成器（区切り文字形式対応版）

JSON形式の代替として区切り文字形式を使用する改良版です。
"""

import os
import logging
import json
import re
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from src.generators.gemini.delimiter_parser import DelimiterParser

load_dotenv()
logger = logging.getLogger(__name__)

class GeminiArticleGeneratorDelimiter:
    """Gemini記事生成クラス（区切り文字形式対応）"""
    
    def __init__(self, blog_type: str = "ai", use_delimiter_format: bool = True):
        """初期化
        
        Args:
            blog_type: ブログタイプ ("ai", "gaming", "note", "rakuten_room", "premium")
            use_delimiter_format: 区切り文字形式を使用するか（デフォルト: True）
        """
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY環境変数が設定されていません")
        
        # ブログタイプの設定
        if blog_type not in ["ai", "gaming", "rakuten_room", "premium", "note"]:
            logger.warning(f"無効なブログタイプ '{blog_type}' が指定されました。デフォルトの 'ai' を使用します。")
            blog_type = "ai"
        self.blog_type = blog_type
        
        # 出力形式の設定
        self.use_delimiter_format = use_delimiter_format
        
        # 最新モデルのフォールバックリスト
        self.model_names = [
            "gemini-3-pro-preview",     # 最新のGemini 3 Pro Preview
            "gemini-2.5-pro",           # 安定版Gemini 2.5 Pro（フォールバック）
            "gemini-2.0-flash-exp",
            "gemini-1.5-pro-latest",
            "gemini-pro"
        ]
        
        self.current_model_name = self.model_names[0]
        
        logger.info(f"Gemini記事生成器を初期化しました (ブログタイプ: {self.blog_type}, 形式: {'区切り文字' if use_delimiter_format else 'JSON'})")
    
    def generate_article_with_inline_links(self, topic: str, enable_inline_links: bool = True) -> 'ArticleResult':
        """記事を生成し、インライン商品リンクを適用"""
        # 1. 記事生成
        result = self.generate_article(topic)
        
        # 2. インライン商品リンク適用
        if enable_inline_links and result.success:
            try:
                from src.utils.inline_product_linker import InlineProductLinker
                
                logger.info("🔗 インライン商品リンク適用中...")
                
                linker = InlineProductLinker(
                    api_key=self.api_key,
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
                result.inline_link_count = 0
        else:
            result.inline_link_count = 0
            if not enable_inline_links:
                logger.info("ℹ️ インライン商品リンク機能は無効化されています")
        
        return result
    
    def generate_article(self, topic: str) -> 'ArticleResult':
        """記事を生成"""
        import google.generativeai as genai
        genai.configure(api_key=self.api_key)
        
        for model_name in self.model_names:
            try:
                logger.info(f"🤖 {model_name}で記事生成を試行中...")
                model = genai.GenerativeModel(model_name)
                prompt = self._build_prompt(topic)
                
                response = model.generate_content(prompt)
                
                if response and hasattr(response, 'text') and response.text:
                    # 形式に応じて解析
                    if self.use_delimiter_format:
                        article_data = DelimiterParser.parse_response(response.text)
                    else:
                        article_data = self._parse_json_response(response.text)
                    
                    title = article_data.get("title", "")
                    content = article_data.get("content", "")
                    slug = article_data.get("slug", "")
                    meta_description = article_data.get("meta_description", "")
                    
                    # JSONエスケープされた改行文字を実際の改行に変換
                    if '\\n' in content:
                        content = content.replace('\\n', '\n').replace('\\r', '\r')
                        content = content.replace('\\"', '"').replace("\\'", "'")
                        logger.debug("コンテンツ内のエスケープ文字を変換しました")
                    
                    logger.info(f"✅ {model_name}で記事生成完了: {title}")
                    
                    return ArticleResult(
                        success=True,
                        content=content,
                        title=title,
                        slug=slug,
                        meta_description=meta_description,
                        quality_score=0.9,
                        error=None,
                        model_used=model_name
                    )
                else:
                    logger.warning(f"⚠️ {model_name}からの応答が空でした")
                    continue
                    
            except Exception as e:
                logger.warning(f"❌ {model_name}で記事生成失敗: {e}")
                continue
        
        error_msg = "すべてのGeminiモデルで記事生成に失敗しました"
        logger.error(error_msg)
        return ArticleResult(success=False, content="", title="", slug="", meta_description="", quality_score=0.0, error=error_msg, model_used=None)

    def _build_prompt(self, topic: str) -> str:
        """ブログタイプに応じたプロンプトを構築"""
        if self.blog_type == "gaming":
            return self._build_gaming_prompt(topic)
        elif self.blog_type == "note":
            return self._build_note_prompt(topic)
        else:
            return self._build_ai_prompt(topic)
    
    def _build_ai_prompt(self, topic: str) -> str:
        """AIブログ用プロンプト（区切り文字形式対応）"""
        # 最新モデル情報を自然に含める
        model_context = self._get_model_context_if_relevant(topic)
        context_section = f"\n\n【参考情報】{model_context}" if model_context else ""
        
        # アフィリエイトタグを取得
        amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "")
        affiliate_instruction = ""
        
        if amazon_tag:
            affiliate_instruction = f"""

【重要】具体的な商品名（例: NVIDIA GeForce RTX 4090）を言及する際は、
Markdownリンク形式 [商品名](https://www.amazon.co.jp/s?k=商品名&tag={amazon_tag}) で記載してください。
一般的なカテゴリー名（例: グラフィックボード）にはリンクを付けないでください。
"""
        
        # 出力形式の指示
        output_format = DelimiterParser.build_delimiter_prompt_suffix() if self.use_delimiter_format else self._build_json_format_suffix()
        
        return f"""
以下のトピックについて、最新技術やトレンドを楽しく紹介するブロガーとして高品質な記事を生成してください。

トピック: {topic}{context_section}

【重要】トピックの本質を理解してください：
- トピックが「AIツール」や「AI技術」について → AI技術の詳細を説明
- トピックが「AIがおすすめする〇〇」について → 〇〇の商品やサービスを紹介（AIは推薦手段として言及）
- トピックが「健康」「サプリ」「ガジェット」など → その分野の商品・サービスを中心に紹介
- AIはあくまで「情報を提供する手段」として自然に言及し、記事の主役にしない

【記事の方向性】
- トピックの内容を分かりやすく、楽しく紹介
- 正確な情報を保ちつつ、親しみやすい表現を使用
- 実際の使用例や体験談を交えて具体的に説明
- 読者がワクワクするような情報を提示
- トピックに応じて、AI技術、商品レビュー、ライフハック、健康情報など柔軟に対応

【対象読者】
- トピックに興味がある一般の方
- 最新トレンドを追いかけたい人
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

【重要な注意事項】
- ❌ プログラムコードやコードスニペットは含めないでください
- ❌ 技術的すぎる実装の詳細は避けてください
- ✅ 代わりに、技術の仕組みを日常的な例えで説明してください
- ✅ 「例えば〜のような感じです」といった表現を使ってください

【正確性と誠実性の重要なガイドライン】
- ❌ 実際に使用していない製品について「実際に使ってみました」「テストしました」と書かない
- ❌ 体験していないことを体験談として書かない
- ✅ 「スペックから想定されるパフォーマンス」「仕様によると」「レビューによれば」など、情報源を明確にする
- ✅ 「〜と考えられます」「〜が期待できます」など、推測であることを明示する
- ✅ 公開されている情報やスペック、他のレビューに基づいて客観的に分析する
- ✅ 不確実な情報は「〜の可能性があります」と表現する

【記事本文の要件】
- **文字数**: 3000文字以上
- **形式**: Markdown形式
- **開始**: 必ず「# [記事タイトル]」で開始
- **最新性**: 最新の技術情報を含める（年号の記載は任意、トピックに応じて自然に判断）
- **視覚的要素**: 読みやすさを重視し、適切な見出し構造と段落分けを行うこと
- **具体例**: 実際の使用シーンや体験談を含める
{affiliate_instruction}

【メタデータ要件】
1. **タイトル（title）**:
   - 記事内容を正確に表す魅力的なタイトル
   - SEOキーワードを含める
   - 最大60文字
   - 特殊文字を含めない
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

{output_format}
"""
    
    def _build_gaming_prompt(self, topic: str) -> str:
        """ゲーミングブログ用プロンプト（区切り文字形式対応）"""
        # 基本的な構造は同じで、出力形式のみ変更
        output_format = DelimiterParser.build_delimiter_prompt_suffix() if self.use_delimiter_format else self._build_json_format_suffix()
        
        # ゲーミング用の内容は省略（元のコードと同じ）
        return f"""
[ゲーミング用プロンプト内容]
{output_format}
"""
    
    def _build_note_prompt(self, topic: str) -> str:
        """note用プロンプト（区切り文字形式対応）"""
        # 基本的な構造は同じで、出力形式のみ変更
        output_format = DelimiterParser.build_delimiter_prompt_suffix() if self.use_delimiter_format else self._build_json_format_suffix()
        
        # note用の内容は省略（元のコードと同じ）
        return f"""
[note用プロンプト内容]
{output_format}
"""
    
    def _build_json_format_suffix(self) -> str:
        """JSON形式用のプロンプト末尾"""
        return """
【出力形式 - JSON】
必ず以下のキーを持つJSONオブジェクトとして出力してください。

{
  "title": "技術的で魅力的なタイトル（最大60文字、JSON構造を含めない）",
  "slug": "appropriate-url-slug（英数字とハイフンのみ、小文字、最大50文字）",
  "meta_description": "160文字以内のSEO最適化された説明",
  "content": "# 記事タイトル\\n\\n## はじめに... (ここに3000文字以上のMarkdown本文)"
}

【重要】
- JSON形式を厳守し、それ以外のテキストは絶対に出力しないでください
- titleフィールドにはJSONコードや特殊文字を含めないでください
- slugフィールドには必ず英数字とハイフンのみを使用してください
"""
    
    def _get_model_context_if_relevant(self, topic: str) -> Optional[str]:
        """トピックに関連する場合のみ最新モデル情報を返す"""
        try:
            from src.utils.model_info_helper import ModelInfoHelper
            if ModelInfoHelper.should_include_model_info(topic):
                return ModelInfoHelper.get_model_context_for_article(topic, "gemini")
        except ImportError:
            pass
        return None

    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """JSON形式のレスポンスを解析（従来の方法）"""
        try:
            # JSONブロックを探す
            json_match = re.search(r'```json\s*\n(.*?)\n```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
                article_data = json.loads(json_str)
            else:
                # 生のJSONオブジェクトを探す
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}')
                
                if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                    json_str = response_text[start_idx:end_idx+1]
                    article_data = json.loads(json_str)
                else:
                    # フォールバック
                    article_data = self._parse_fallback(response_text)
            
            return article_data
            
        except Exception as e:
            logger.warning(f"JSON解析エラー: {e}")
            return self._parse_fallback(response_text)

    def _parse_fallback(self, text: str) -> dict:
        """フォールバック: テキストから情報を抽出"""
        return DelimiterParser._parse_fallback(text)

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
    import sys
    logging.basicConfig(level=logging.INFO)
    
    def test_delimiter_generation():
        print("Gemini区切り文字形式記事生成テスト")
        try:
            generator = GeminiArticleGeneratorDelimiter(use_delimiter_format=True)
            test_topic = "2025年のAIトレンドとビジネスへの影響"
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
    
    test_delimiter_generation()