"""
インライン商品リンク機能

記事本文中に登場する商品名を自動検出し、Amazonアソシエイトリンクを適用する
"""

import os
import logging
import json
import re
import time
from dataclasses import dataclass
from typing import Optional, Tuple, List
import google.generativeai as genai

logger = logging.getLogger(__name__)


@dataclass
class ProductMention:
    """記事本文中の商品名の出現情報"""
    
    product_name: str      # 商品名（例: "NVIDIA GeForce RTX 4080"）
    start_pos: int         # 開始位置（文字オフセット）
    end_pos: int           # 終了位置（文字オフセット）
    confidence: float      # 信頼度（0.0-1.0）
    search_query: str      # Amazon検索用クエリ（例: "NVIDIA RTX 4080"）


class InlineProductLinker:
    """記事本文中の商品名を検出してAmazonリンクを適用するクラス"""
    
    # デフォルト設定
    DEFAULT_CONFIG = {
        'max_products': 50,           # 最大リンク数（増加）
        'min_confidence': 0.7,        # 最小信頼度
        'timeout': 60,                # タイムアウト（秒）（増加）
        'retry_count': 1,             # リトライ回数
    }
    
    def __init__(self, api_key: str, partner_tag: Optional[str] = None):
        """
        初期化
        
        Args:
            api_key: Gemini API Key（商品名検出用）
            partner_tag: Amazonアソシエイトタグ（Noneの場合は環境変数から取得）
        """
        self.api_key = api_key
        
        # Amazonアソシエイトタグを取得
        if partner_tag:
            self.partner_tag = partner_tag
        else:
            self.partner_tag = os.getenv("AMAZON_PARTNER_TAG", "")
        
        # アソシエイトタグが設定されていない場合は警告
        if not self.partner_tag:
            logger.warning("⚠️ AMAZON_PARTNER_TAGが設定されていません。インライン商品リンクは無効化されます。")
        
        # Gemini APIの設定
        genai.configure(api_key=self.api_key)
        
        # 最新モデルのフォールバックリスト（利用可能なモデル）
        self.model_names = [
            "gemini-2.5-flash",               # 最新Flash
            "gemini-2.0-flash",               # Flash安定版
            "gemini-flash-latest",            # Flash latest
        ]
        
        # 最初のモデルを使用
        self.model = genai.GenerativeModel(self.model_names[0])
        
        logger.info(f"✅ InlineProductLinkerを初期化しました（モデル: {self.model_names[0]}）")
    
    def apply_inline_links(self, article_content: str) -> Tuple[str, int]:
        """
        記事本文に商品リンクを適用
        
        このメソッドは以下の処理を統合します:
        1. 商品名検出（AI）
        2. Amazonリンク生成
        3. 記事本文にリンク適用
        
        Args:
            article_content: 記事本文（Markdown形式）
            
        Returns:
            Tuple[str, int]: (リンク適用後の記事本文, 適用した商品数)
        """
        start_time = time.time()
        
        # アソシエイトタグが設定されていない場合はスキップ
        if not self.partner_tag:
            logger.info("ℹ️ Amazonアソシエイトタグが設定されていないため、インライン商品リンクをスキップします")
            return article_content, 0
        
        # 記事本文が空の場合はスキップ
        if not article_content or not article_content.strip():
            logger.info("ℹ️ 記事本文が空のため、インライン商品リンクをスキップします")
            return article_content, 0
        
        try:
            logger.info("🔍 インライン商品リンク適用中...")
            logger.info("   ステップ1: 記事本文から商品名を検出中...")
            
            # 商品名を検出
            mentions = self._detect_product_names(article_content)
            
            if not mentions:
                logger.info("ℹ️ 商品名が検出されませんでした")
                elapsed_time = time.time() - start_time
                logger.info(f"⏱️ インライン商品リンク処理時間: {elapsed_time:.2f}秒")
                return article_content, 0
            
            logger.info(f"✅ {len(mentions)}個の商品名を検出しました")
            
            # 検出された商品名をログに出力（デバッグ用）
            for i, mention in enumerate(mentions, 1):
                logger.debug(f"   {i}. {mention.product_name} (信頼度: {mention.confidence:.2f})")
            
            logger.info("   ステップ2: 商品名にAmazonリンクを適用中...")
            
            # リンクを適用
            linked_content = self._apply_links_to_content(article_content, mentions)
            
            # 実際に適用されたリンク数をカウント
            # （_apply_links_to_contentで一部スキップされる可能性があるため）
            applied_count = linked_content.count('](https://www.amazon.co.jp/s?k=') - article_content.count('](https://www.amazon.co.jp/s?k=')
            
            elapsed_time = time.time() - start_time
            logger.info(f"✅ {applied_count}個の商品名にリンクを適用しました")
            logger.info(f"⏱️ インライン商品リンク処理時間: {elapsed_time:.2f}秒")
            
            # パフォーマンス警告（10秒を超えた場合）
            if elapsed_time > 10:
                logger.warning(f"⚠️ インライン商品リンク処理に{elapsed_time:.2f}秒かかりました（推奨: 10秒以内）")
            
            return linked_content, applied_count
            
        except Exception as e:
            elapsed_time = time.time() - start_time
            logger.error(f"❌ インライン商品リンク適用中にエラーが発生しました: {e}")
            logger.debug(f"エラー詳細: {type(e).__name__}: {str(e)}")
            logger.info(f"⏱️ エラー発生までの処理時間: {elapsed_time:.2f}秒")
            
            # エラーが発生しても元の記事本文を返す
            return article_content, 0
    
    def _build_detection_prompt(self, article_content: str) -> str:
        """
        商品名検出用のプロンプトを構築（改善版）
        
        Args:
            article_content: 記事本文
            
        Returns:
            str: 商品名検出用プロンプト
        """
        return f"""
あなたは商品名抽出の専門家です。以下の記事本文から、**購入可能な具体的な商品の固有名詞のみ**を正確に抽出してください。

【✅ 抽出対象（これらのみを抽出）】

1. **完全な商品名（ブランド + モデル名）**
   - 例: "NVIDIA GeForce RTX 4080", "iPhone 15 Pro Max", "Sony WH-1000XM5"
   - 例: "Logitech G Pro X Superlight", "Razer DeathAdder V3 Pro"
   - 例: "Samsung Galaxy S24 Ultra", "Dell XPS 15"

2. **固有の製品名（ブランド + 製品ライン）**
   - 例: "MacBook Pro", "PlayStation 5", "Xbox Series X"
   - 例: "Kindle Paperwhite", "AirPods Pro", "Surface Pro 9"

3. **ソフトウェア・サービスの具体的なプラン名**
   - 例: "ChatGPT Plus", "Adobe Photoshop CC", "Microsoft 365 Business"
   - 例: "Notion Pro", "Slack Enterprise Grid"

4. **ゲーミングデバイスの完全な型番**
   - 例: "ASUS ROG Ally X", "Steam Deck OLED", "Meta Quest 3"
   - 例: "BenQ ZOWIE XL2546K", "HyperX Cloud Alpha Wireless"

【❌ 除外対象（これらは絶対に抽出しない）】

1. **一般的なカテゴリー名**
   - ❌ "スマートフォン", "パソコン", "ゲーム機", "タブレット"
   - ❌ "グラフィックボード", "ノートPC", "ゲーミングマウス"
   - ❌ "ヘッドセット", "キーボード", "モニター"

2. **抽象的な概念・技術名**
   - ❌ "AI技術", "機械学習", "クラウドサービス"
   - ❌ "VR", "AR", "5G", "Wi-Fi"

3. **企業名のみ（製品名を伴わない）**
   - ❌ "Apple", "Google", "Microsoft", "NVIDIA"
   - ✅ "Apple Watch SE" ← これはOK（製品名を含む）

4. **既にマークダウンリンク内にある商品名**
   - ❌ [商品名](URL) の形式で既にリンクされているもの

5. **不完全な商品名**
   - ❌ "RTX 4080" ← ブランド名がない
   - ✅ "NVIDIA GeForce RTX 4080" ← これはOK

【🎯 抽出の重要ルール】

1. **完全性**: ブランド名とモデル名の両方を含む完全な商品名を抽出
2. **正確性**: 記事本文に書かれている通りの表記を使用（略称や省略形は避ける）
3. **一意性**: 各商品名について、記事本文内で最初に出現する箇所のみを抽出
4. **文脈理解**: 文脈から明らかに商品として言及されているもののみを抽出
5. **位置精度**: start_posとend_posは記事本文内の正確な文字位置を指定

【📋 出力形式】

以下のJSON形式で出力してください。**JSONのみを出力し、他の説明文は一切含めないでください。**

**重要**: start_posとend_posは、記事本文内で商品名が**最初に出現する位置**を正確に指定してください。
位置の計算方法:
1. 記事本文の先頭から商品名を検索
2. 見つかった位置のインデックスをstart_posに設定
3. start_pos + len(商品名) をend_posに設定

{{
    "products": [
        {{
            "name": "記事本文に書かれている通りの完全な商品名（大文字小文字も正確に）",
            "start_pos": 記事本文内の開始位置（0から始まる文字インデックス）,
            "end_pos": 記事本文内の終了位置（0から始まる文字インデックス）,
            "confidence": 0.0から1.0の信頼度（0.9以上を推奨）,
            "search_query": "Amazon検索用の最適化されたクエリ"
        }}
    ]
}}

【💡 出力例】

記事本文が「...NVIDIA GeForce RTX 4080は高性能なGPUです...」の場合:

{{
    "products": [
        {{
            "name": "NVIDIA GeForce RTX 4080",
            "start_pos": 3,
            "end_pos": 27,
            "confidence": 0.95,
            "search_query": "NVIDIA RTX 4080"
        }}
    ]
}}

**注意**: 位置が不正確な場合、リンクが正しく適用されません。必ず記事本文内の正確な位置を指定してください。

【⚙️ 処理パラメータ】

- 最大抽出数: 50個（記事内のすべての商品名を抽出）
- 最小信頼度: 0.7
- 優先順位: 出現順（記事の最初から順番に）

【📄 記事本文】

{article_content}

---

**重要**: 上記の指示に厳密に従い、購入可能な具体的な商品の固有名詞のみを抽出してください。一般的な単語やカテゴリー名は絶対に含めないでください。
"""
    
    def _detect_product_names(self, article_content: str) -> List[ProductMention]:
        """
        記事本文から商品名を検出（リトライ機能付き、モデルフォールバック対応）
        
        改善版: AIには商品名のみを抽出させ、位置はPythonコードで正確に計算
        
        Args:
            article_content: 記事本文
            
        Returns:
            List[ProductMention]: 検出された商品名のリスト
        """
        max_retries = self.DEFAULT_CONFIG['retry_count']
        timeout = self.DEFAULT_CONFIG['timeout']
        
        # モデルフォールバックを試行
        for model_name in self.model_names:
            try:
                model = genai.GenerativeModel(model_name)
                logger.debug(f"🤖 {model_name}で商品名を検出中...")
                
                # プロンプトを構築
                prompt = self._build_detection_prompt(article_content)
                
                # Gemini APIを呼び出し（タイムアウト付き）
                start_time = time.time()
                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.3,  # 低めの温度で一貫性を保つ
                        max_output_tokens=2048,
                    ),
                    request_options={'timeout': timeout}
                )
                elapsed_time = time.time() - start_time
                logger.debug(f"⏱️ API呼び出し時間: {elapsed_time:.2f}秒")
                
                # レスポンスからテキストを取得
                response_text = response.text.strip()
                logger.debug(f"📝 Gemini APIレスポンス: {response_text[:200]}...")
                
                # JSONをパース
                # コードブロックで囲まれている場合は除去
                json_text = response_text
                if "```json" in json_text:
                    json_match = re.search(r'```json\s*(.*?)\s*```', json_text, re.DOTALL)
                    if json_match:
                        json_text = json_match.group(1)
                elif "```" in json_text:
                    json_match = re.search(r'```\s*(.*?)\s*```', json_text, re.DOTALL)
                    if json_match:
                        json_text = json_match.group(1)
                
                data = json.loads(json_text)
                
                # ProductMentionリストを生成
                mentions = []
                products = data.get("products", [])
                
                # 最大10個に制限
                for product in products[:self.DEFAULT_CONFIG['max_products']]:
                    try:
                        product_name = product.get("name", "").strip()
                        if not product_name:
                            continue
                        
                        # 信頼度が閾値以上の商品のみを追加
                        confidence = float(product.get("confidence", 0.0))
                        if confidence < self.DEFAULT_CONFIG['min_confidence']:
                            continue
                        
                        # 位置をPythonコードで正確に計算（AIの位置情報は使わない）
                        start_pos = article_content.find(product_name)
                        
                        if start_pos == -1:
                            # 完全一致で見つからない場合は、大文字小文字を無視して検索
                            start_pos = article_content.lower().find(product_name.lower())
                            if start_pos != -1:
                                # 実際の商品名を記事本文から抽出
                                product_name = article_content[start_pos:start_pos + len(product_name)]
                        
                        if start_pos == -1:
                            logger.debug(f"⏭️ 商品「{product_name}」が記事本文内に見つかりませんでした")
                            continue
                        
                        end_pos = start_pos + len(product_name)
                        
                        mention = ProductMention(
                            product_name=product_name,
                            start_pos=start_pos,
                            end_pos=end_pos,
                            confidence=confidence,
                            search_query=product.get("search_query", product_name)
                        )
                        mentions.append(mention)
                        logger.debug(f"  ✓ {mention.product_name} (位置: {start_pos}-{end_pos}, 信頼度: {mention.confidence:.2f})")
                    except (ValueError, TypeError) as e:
                        logger.warning(f"⚠️ 商品データのパースに失敗しました: {e}")
                        continue
                
                logger.info(f"✅ {len(mentions)}個の商品名を検出しました（信頼度 >= {self.DEFAULT_CONFIG['min_confidence']}）")
                return mentions
                
            except json.JSONDecodeError as e:
                logger.warning(f"⚠️ {model_name}のレスポンスをJSONとしてパースできませんでした: {e}")
                if 'response_text' in locals():
                    logger.debug(f"レスポンステキスト: {response_text[:500]}")
                # 次のモデルを試行
                continue
                    
            except TimeoutError as e:
                logger.warning(f"⚠️ {model_name}のAPI呼び出しがタイムアウトしました（{timeout}秒）: {e}")
                # 次のモデルを試行
                continue
                    
            except Exception as e:
                logger.warning(f"⚠️ {model_name}で商品名検出中にエラーが発生しました: {e}")
                logger.debug(f"エラー詳細: {type(e).__name__}: {str(e)}")
                # 次のモデルを試行
                continue
        
        # 全てのモデルで失敗した場合
        logger.error("❌ 全てのGeminiモデルで商品名検出に失敗しました")
        return []
    
    def _generate_amazon_link(self, product_name: str) -> str:
        """
        商品名からAmazonリンクを生成
        
        Args:
            product_name: 商品名
            
        Returns:
            str: Amazonアソシエイトリンク
        """
        from urllib.parse import quote_plus
        
        # アソシエイトタグが設定されていない場合は警告を出力してスキップ
        if not self.partner_tag:
            logger.warning(f"⚠️ Amazonアソシエイトタグが設定されていないため、商品「{product_name}」のリンク生成をスキップします")
            return ""
        
        # 商品名をURLエンコード
        encoded_product_name = quote_plus(product_name)
        
        # Amazonアソシエイトリンクを生成
        amazon_link = f"https://www.amazon.co.jp/s?k={encoded_product_name}&tag={self.partner_tag}"
        
        logger.debug(f"🔗 Amazonリンクを生成: {product_name} -> {amazon_link}")
        
        return amazon_link
    
    def _apply_links_to_content(
        self, 
        content: str, 
        mentions: List[ProductMention]
    ) -> str:
        """
        記事本文にリンクを適用
        
        アルゴリズム:
        1. 商品名を位置の降順（後ろから前）にソート
        2. 各商品名について:
           a. 既にリンク内にある場合はスキップ
           b. 商品名をマークダウンリンク形式に置換
        3. 置換後の記事本文を返す
        
        Args:
            content: 元の記事本文
            mentions: 商品名のリスト
            
        Returns:
            str: リンク適用後の記事本文
        """
        # 後ろから前に向かって処理（文字位置のずれを防ぐ）
        sorted_mentions = sorted(mentions, key=lambda m: m.start_pos, reverse=True)
        
        result = content
        applied_count = 0
        
        for mention in sorted_mentions:
            try:
                # 位置が有効範囲内かチェック
                if mention.start_pos < 0 or mention.end_pos > len(result):
                    logger.warning(f"⚠️ 商品「{mention.product_name}」の位置が無効です（start: {mention.start_pos}, end: {mention.end_pos}, length: {len(result)}）")
                    continue
                
                if mention.start_pos >= mention.end_pos:
                    logger.warning(f"⚠️ 商品「{mention.product_name}」の位置が不正です（start: {mention.start_pos}, end: {mention.end_pos}）")
                    continue
                
                # 既にリンク内にある場合はスキップ
                if self._is_inside_link(result, mention.start_pos):
                    logger.debug(f"⏭️ 商品「{mention.product_name}」は既にリンク内にあるためスキップします")
                    continue
                
                # Amazonリンクを生成
                amazon_link = self._generate_amazon_link(mention.search_query)
                
                if not amazon_link:
                    logger.warning(f"⚠️ 商品「{mention.product_name}」のリンク生成に失敗しました")
                    continue
                
                # 実際の商品名を取得（位置から抽出）
                actual_product_name = result[mention.start_pos:mention.end_pos]
                
                # マークダウンリンク形式に置換
                before = result[:mention.start_pos]
                after = result[mention.end_pos:]
                
                result = f"{before}[{actual_product_name}]({amazon_link}){after}"
                applied_count += 1
                
                logger.debug(f"✅ 商品「{actual_product_name}」にリンクを適用しました")
                
            except Exception as e:
                logger.warning(f"⚠️ 商品「{mention.product_name}」のリンク適用中にエラーが発生しました: {e}")
                continue
        
        logger.info(f"🔗 {applied_count}個の商品名にリンクを適用しました")
        
        return result
    
    def _is_inside_link(self, content: str, position: int) -> bool:
        """
        指定位置が既存のマークダウンリンク内にあるかを判定
        
        Args:
            content: 記事本文
            position: 判定する位置
            
        Returns:
            bool: リンク内にある場合True
        """
        # マークダウンリンクのパターン: [テキスト](URL)
        # 指定位置の前後を探索して、リンク内にあるかを判定
        
        # 指定位置より前の部分で最も近い '[' と ']' を探す
        before = content[:position]
        last_open_bracket = before.rfind('[')
        last_close_bracket = before.rfind(']')
        
        # 指定位置より後の部分で最も近い ']' と ')' を探す
        after = content[position:]
        next_close_bracket = after.find(']')
        next_open_paren = after.find('(')
        next_close_paren = after.find(')')
        
        # パターン1: [テキスト](URL) の [テキスト] 部分にいる場合
        # 条件: 直前に '[' があり、直後に '](' がある
        if last_open_bracket != -1 and next_close_bracket != -1:
            # '[' の後に ']' がない、または '[' が ']' より後にある
            if last_close_bracket == -1 or last_open_bracket > last_close_bracket:
                # 直後に '](' のパターンがあるかチェック
                if next_close_bracket != -1 and next_open_paren != -1:
                    if next_open_paren == next_close_bracket + 1:
                        logger.debug(f"位置 {position} はマークダウンリンクのテキスト部分内です")
                        return True
        
        # パターン2: [テキスト](URL) の (URL) 部分にいる場合
        # 条件: 直前に '](' があり、直後に ')' がある
        if len(before) >= 2 and before[-1] == '(' and before[-2] == ']':
            if next_close_paren != -1:
                logger.debug(f"位置 {position} はマークダウンリンクのURL部分内です")
                return True
        
        # より厳密なチェック: 直前に '](' パターンがあるか
        if last_close_bracket != -1:
            # ']' の直後に '(' があるかチェック
            if last_close_bracket + 1 < len(content) and content[last_close_bracket + 1] == '(':
                # その '(' より後ろで、まだ ')' が閉じられていない位置にいる
                paren_pos = last_close_bracket + 1
                if paren_pos < position and next_close_paren != -1:
                    logger.debug(f"位置 {position} はマークダウンリンクのURL部分内です")
                    return True
        
        return False
