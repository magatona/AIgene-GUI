#!/usr/bin/env python3
"""
WordPress メタデータ最適化エージェント

記事のタイトル、スラッグ、メタディスクリプションをWordPress/SEO向けに最適化します。
"""

import os
import re
import logging
from typing import Dict, Any, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class WordPressMetadataOptimizer:
    """WordPress メタデータ最適化クラス"""
    
    def __init__(self, api_key: str = None):
        """初期化
        
        Args:
            api_key: Gemini APIキー（最適化にAIを使用する場合）
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
    
    def optimize_metadata(self, title: str, content: str, original_slug: str = "", 
                         original_meta_description: str = "") -> Dict[str, str]:
        """
        タイトル、スラッグ、メタディスクリプションを最適化
        
        Args:
            title: 元のタイトル
            content: 記事コンテンツ
            original_slug: 元のスラッグ
            original_meta_description: 元のメタディスクリプション
            
        Returns:
            {
                'title': 最適化されたタイトル,
                'slug': 最適化されたスラッグ,
                'meta_description': 最適化されたメタディスクリプション
            }
        """
        logger.info("🔧 WordPress メタデータを最適化中...")
        logger.debug(f"入力 - タイトル: {title[:100]}..., コンテンツ長: {len(content)}文字")
        
        method_used = "unknown"
        
        # AIを使ってメタデータを生成（推奨）
        if self.api_key:
            logger.info("📡 AI生成パスを使用（Gemini 2.5 Flash）")
            try:
                ai_metadata = self._generate_metadata_with_ai(content)
                if ai_metadata:
                    method_used = "ai"
                    logger.info(f"✅ AIでメタデータ最適化完了")
                    logger.info(f"   タイトル: {ai_metadata['title']}")
                    logger.info(f"   スラッグ: {ai_metadata['slug']}")
                    logger.info(f"   メタディスクリプション: {ai_metadata['meta_description'][:50]}...")
                    return ai_metadata
                else:
                    logger.warning("AI生成が失敗、フォールバック処理に切り替え")
            except Exception as e:
                logger.warning(f"AI最適化中に例外発生、フォールバック処理を使用: {type(e).__name__}: {str(e)}")
        else:
            logger.info("ℹ️ APIキー未設定のため、フォールバック処理を使用")
        
        # フォールバック: 正規表現ベースの処理
        method_used = "fallback"
        logger.info("🔄 正規表現ベースの最適化を使用")
        
        # 1. タイトルのクリーニング
        optimized_title = self._clean_title(title)
        logger.debug(f"タイトルクリーニング: {title[:50]}... → {optimized_title}")
        
        # 2. スラッグの生成
        optimized_slug = self._generate_slug(optimized_title, original_slug)
        logger.debug(f"スラッグ生成: {optimized_slug}")
        
        # 3. メタディスクリプションの生成
        optimized_meta_description = self._generate_meta_description(
            optimized_title, 
            content, 
            original_meta_description
        )
        logger.debug(f"メタディスクリプション生成: {optimized_meta_description[:50]}...")
        
        logger.info(f"✅ メタデータ最適化完了（方法: {method_used}）")
        logger.info(f"   タイトル: {optimized_title}")
        logger.info(f"   スラッグ: {optimized_slug}")
        logger.info(f"   メタディスクリプション: {optimized_meta_description[:50]}...")
        
        return {
            'title': optimized_title,
            'slug': optimized_slug,
            'meta_description': optimized_meta_description
        }
    
    def _generate_metadata_with_ai(self, content: str) -> Dict[str, str]:
        """AIを使ってメタデータを生成（記事本文から抽出）
        
        Gemini 2.5 Flash（gemini-2.0-flash-exp）を使用して、
        記事本文からSEO最適化されたメタデータを生成します。
        
        Args:
            content: 記事コンテンツ
            
        Returns:
            最適化されたメタデータ、または None（失敗時）
        """
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            
            # コンテンツの最初の3000文字のみ使用（コスト削減）
            content_sample = content[:3000]
            
            prompt = f"""
以下の記事から、WordPress投稿用のメタデータを生成してください。

記事内容:
{content_sample}

【要件】
1. タイトル: 
   - 記事の内容を正確に表す魅力的なタイトル
   - SEOキーワードを含める
   - 最大60文字
   - JSONや特殊文字（```、{{、}}など）を含めない
   - 読者の興味を引く表現

2. スラッグ: 
   - SEO最適化されたURL用スラッグ
   - 英数字とハイフン（-）のみ使用
   - 小文字のみ
   - 最大50文字
   - 日本語や特殊文字を含めない
   - 記事内容を表すキーワードを使用

3. メタディスクリプション: 
   - 記事の要約
   - 最大160文字
   - 記事の主要ポイントを含める
   - 読者に価値を伝える
   - 検索結果でクリックを促す内容

【出力形式】
必ず以下の形式で出力してください：

タイトル: [ここにタイトル]
スラッグ: [ここにスラッグ（英数字とハイフンのみ）]
メタディスクリプション: [ここにメタディスクリプション]

【重要】
- 上記の形式以外のテキストは出力しないでください
- 各フィールドは1行で記述してください
- スラッグには必ず英数字とハイフンのみを使用してください
"""
            
            logger.debug(f"AI生成リクエスト送信中（コンテンツ長: {len(content_sample)}文字）")
            response = model.generate_content(prompt)
            
            if not response or not response.text:
                logger.error("AIメタデータ生成に失敗: 空のレスポンス")
                return None
            
            logger.debug(f"AI応答受信: {response.text[:200]}...")
            
            # レスポンスを解析
            metadata = self._parse_ai_response(response.text)
            
            if not metadata:
                logger.error("AIメタデータ解析に失敗")
                return None
            
            # 検証と自動修正
            metadata = self._validate_and_fix_metadata(metadata)
            
            logger.info(f"✅ AI生成成功（モデル: gemini-2.0-flash-exp）")
            return metadata
            
        except Exception as e:
            logger.error(f"AI生成中にエラー: {type(e).__name__}: {str(e)}")
            logger.debug(f"エラー詳細", exc_info=True)
            return None
    
    def _parse_ai_response(self, response_text: str) -> Dict[str, str]:
        """AI応答を解析してメタデータを抽出
        
        Args:
            response_text: AI応答テキスト
            
        Returns:
            メタデータ辞書、または None（解析失敗時）
        """
        lines = response_text.strip().split('\n')
        metadata = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            if line.startswith('タイトル:') or line.startswith('Title:'):
                metadata['title'] = line.split(':', 1)[1].strip()
            elif line.startswith('スラッグ:') or line.startswith('Slug:'):
                metadata['slug'] = line.split(':', 1)[1].strip()
            elif line.startswith('メタディスクリプション:') or line.startswith('Meta Description:'):
                metadata['meta_description'] = line.split(':', 1)[1].strip()
        
        # 必須フィールドの確認
        if not metadata.get('title'):
            logger.warning("タイトルが見つかりませんでした")
            return None
        
        if not metadata.get('slug'):
            logger.warning("スラッグが見つかりませんでした")
            return None
        
        if not metadata.get('meta_description'):
            logger.warning("メタディスクリプションが見つかりませんでした")
            # メタディスクリプションは必須ではないので、空文字列を設定
            metadata['meta_description'] = ""
        
        return metadata
    
    def _validate_and_fix_metadata(self, metadata: Dict[str, str]) -> Dict[str, str]:
        """メタデータを検証し、必要に応じて自動修正
        
        Args:
            metadata: 検証対象のメタデータ
            
        Returns:
            検証・修正済みのメタデータ
        """
        fixes_applied = []
        
        # 1. タイトルの検証と修正
        title = metadata.get('title', '')
        
        # JSONパターンを除去
        if '```' in title or '{' in title or '}' in title:
            title = self._clean_title(title)
            fixes_applied.append("タイトルからJSON構造を除去")
        
        # 長さ制限
        if len(title) > 60:
            title = title[:57] + '...'
            fixes_applied.append(f"タイトルを60文字に制限")
        
        metadata['title'] = title
        
        # 2. スラッグの検証と修正
        slug = metadata.get('slug', '')
        
        # 英数字とハイフンのみかチェック
        if not re.match(r'^[a-z0-9-]+$', slug):
            logger.warning(f"スラッグが無効（英数字とハイフン以外を含む）: {slug}")
            # 自動修正
            slug = self._generate_slug(title, "")
            fixes_applied.append("スラッグを自動生成")
        
        # 長さ制限
        if len(slug) > 50:
            slug = slug[:50].rstrip('-')
            fixes_applied.append("スラッグを50文字に制限")
        
        # 短すぎる場合
        if len(slug) < 3:
            logger.warning(f"スラッグが短すぎます: {slug}")
            slug = self._generate_slug(title, "")
            fixes_applied.append("スラッグを再生成（短すぎる）")
        
        metadata['slug'] = slug
        
        # 3. メタディスクリプションの検証と修正
        meta_desc = metadata.get('meta_description', '')
        
        # 長さ制限
        if len(meta_desc) > 160:
            meta_desc = meta_desc[:157] + '...'
            fixes_applied.append("メタディスクリプションを160文字に制限")
        
        # 短すぎる場合（50文字未満）
        if len(meta_desc) < 50:
            logger.warning(f"メタディスクリプションが短すぎます（{len(meta_desc)}文字）")
            fixes_applied.append("メタディスクリプションが短い（警告のみ）")
        
        metadata['meta_description'] = meta_desc
        
        # 修正内容をログに記録
        if fixes_applied:
            logger.info(f"🔧 メタデータ自動修正: {', '.join(fixes_applied)}")
        else:
            logger.debug("メタデータ検証OK（修正不要）")
        
        return metadata
    
    def _clean_title(self, title: str) -> str:
        """タイトルをクリーニング
        
        - JSONの生テキストを除去
        - 余分な空白を削除
        - 特殊文字を正規化
        """
        # JSONパターンを除去
        title = re.sub(r'```json.*?```', '', title, flags=re.DOTALL)
        title = re.sub(r'\{.*?"title"\s*:\s*"', '', title)
        title = re.sub(r'",.*?\}', '', title)
        
        # 余分な空白を削除
        title = ' '.join(title.split())
        
        # 前後の引用符を削除
        title = title.strip('"\'')
        
        # 最大文字数制限（WordPressの推奨: 60文字）
        if len(title) > 60:
            title = title[:57] + '...'
        
        return title.strip()
    
    def _generate_slug(self, title: str, original_slug: str = "") -> str:
        """SEO最適化されたスラッグを生成
        
        - 日本語を完全に除去
        - 英数字とハイフンのみ
        - 小文字化
        - 最大50文字
        """
        # 元のスラッグが有効な場合はそれを使用
        if original_slug and self._is_valid_slug(original_slug):
            logger.debug(f"元のスラッグを使用: {original_slug}")
            return original_slug
        
        # タイトルからスラッグを生成
        slug = title
        
        # 日本語と特殊文字を除去（ASCII文字のみ残す）
        slug = ''.join(c for c in slug if ord(c) < 128)
        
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
        
        # スラッグが空または短すぎる場合はタイムスタンプベースのデフォルト値
        if not slug or len(slug) < 3:
            slug = f"article-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            logger.warning(f"スラッグが生成できなかったため、デフォルト値を使用: {slug}")
        
        return slug
    
    def _is_valid_slug(self, slug: str) -> bool:
        """スラッグが有効かチェック"""
        if not slug or len(slug) < 3:
            return False
        
        # 英数字とハイフンのみで構成されているか
        if not re.match(r'^[a-z0-9-]+$', slug):
            return False
        
        # 日本語が含まれていないか
        if any(ord(c) > 127 for c in slug):
            return False
        
        return True
    
    def _generate_meta_description(self, title: str, content: str, 
                                   original_meta_description: str = "") -> str:
        """SEO最適化されたメタディスクリプションを生成
        
        - 最大160文字
        - 記事の要約
        - キーワードを含む
        """
        # 元のメタディスクリプションが有効な場合はそれを使用
        if original_meta_description and len(original_meta_description) > 50:
            meta_desc = original_meta_description[:160]
            logger.debug(f"元のメタディスクリプションを使用")
            return meta_desc
        
        # コンテンツから最初の段落を抽出
        # Markdown見出しを除去
        content_clean = re.sub(r'^#+\s+.*$', '', content, flags=re.MULTILINE)
        
        # 空行で分割して最初の段落を取得
        paragraphs = [p.strip() for p in content_clean.split('\n\n') if p.strip()]
        
        if paragraphs:
            first_paragraph = paragraphs[0]
            # Markdownリンクを除去
            first_paragraph = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', first_paragraph)
            # 改行を空白に変換
            first_paragraph = first_paragraph.replace('\n', ' ')
            # 余分な空白を削除
            first_paragraph = ' '.join(first_paragraph.split())
            
            # 最大160文字
            if len(first_paragraph) > 160:
                meta_desc = first_paragraph[:157] + '...'
            else:
                meta_desc = first_paragraph
        else:
            # フォールバック: タイトルを使用
            meta_desc = f"{title}について詳しく解説します。"
        
        return meta_desc


# テスト用のコード
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    optimizer = WordPressMetadataOptimizer()
    
    # テスト1: 正常なタイトル
    test_title = "【2025年最新】ゲーミングマウスの選び方"
    test_content = """
# ゲーミングマウスの選び方

ゲーミングマウスは、FPSやMOBAなどの競技性の高いゲームで重要な役割を果たします。

## 選び方のポイント

1. DPI（感度）
2. ポーリングレート
3. 重量
"""
    
    result = optimizer.optimize_metadata(test_title, test_content)
    print("テスト1: 正常なタイトル")
    print(f"  タイトル: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    print(f"  メタディスクリプション: {result['meta_description']}")
    print()
    
    # テスト2: JSON混入タイトル
    test_title_json = '```json { "title": "【2025年最新】ゲーミングマウスの選び方", "slug": "gaming-mouse-guide"'
    
    result = optimizer.optimize_metadata(test_title_json, test_content)
    print("テスト2: JSON混入タイトル")
    print(f"  タイトル: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    print(f"  メタディスクリプション: {result['meta_description']}")
