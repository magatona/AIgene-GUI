#!/usr/bin/env python3
"""
区切り文字形式パーサー

JSON形式の代替として、区切り文字を使った形式を解析します。
"""

import re
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class DelimiterParser:
    """区切り文字形式のパーサー"""
    
    @staticmethod
    def parse_response(response_text: str) -> Dict[str, Any]:
        """区切り文字形式のレスポンスを解析
        
        期待される形式:
        ===TITLE===
        記事のタイトル
        ===SLUG===
        article-slug
        ===META===
        メタディスクリプション
        ===CONTENT===
        # 記事本文
        本文がここに続く...
        
        Args:
            response_text: AIからのレスポンステキスト
            
        Returns:
            Dict[str, Any]: 解析された記事データ
        """
        try:
            logger.info("🔍 区切り文字形式の解析を開始...")
            
            # 区切り文字のパターン
            sections = {
                'title': r'===TITLE===\s*(.*?)(?=\s*===\w+===|$)',
                'slug': r'===SLUG===\s*(.*?)(?=\s*===\w+===|$)',
                'meta_description': r'===META===\s*(.*?)(?=\s*===\w+===|$)',
                'content': r'===CONTENT===\s*(.*?)(?=\s*===\w+===|$)'
            }
            
            result = {}
            
            for key, pattern in sections.items():
                match = re.search(pattern, response_text, re.DOTALL)
                if match:
                    value = match.group(1).strip()
                    # 改行を除去（slug以外は改行を保持）
                    if key == 'slug':
                        value = value.replace('\n', '').replace('\r', '')
                    elif key in ['title', 'meta_description']:
                        value = value.replace('\n', ' ').replace('\r', ' ')
                    result[key] = value
                    logger.debug(f"✅ {key}を抽出: {value[:50]}...")
                else:
                    logger.warning(f"⚠️ {key}が見つかりません")
                    result[key] = ""
            
            # 必須フィールドが空の場合はフォールバック
            if not result.get('title') or not result.get('content'):
                logger.warning("必須フィールドが不足しています。フォールバック処理を実行します。")
                return DelimiterParser._parse_fallback(response_text)
            
            logger.info("✅ 区切り文字形式の解析完了")
            return result
            
        except Exception as e:
            logger.error(f"❌ 区切り文字形式の解析エラー: {e}")
            return DelimiterParser._parse_fallback(response_text)
    
    @staticmethod
    def _parse_fallback(text: str) -> Dict[str, Any]:
        """フォールバック処理: 通常のテキストから情報を抽出"""
        logger.info("🔄 フォールバック処理を実行中...")
        
        lines = text.split('\n')
        title = ""
        content_lines = []
        
        # 最初の # で始まる行をタイトルとして抽出
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith('# ') and not title:
                title = stripped[2:].strip()
                content_lines = lines[i:]
                break
        
        if not title:
            # タイトルが見つからない場合は最初の非空行を使用
            for line in lines:
                if line.strip():
                    title = line.strip()[:100]
                    break
            if not title:
                title = "記事タイトル"
        
        # 本文が設定されていない場合は全体を使用
        if not content_lines:
            content_lines = lines
        
        content = '\n'.join(content_lines).strip()
        if not content:
            content = text.strip()
        
        # スラッグ生成（日本語対応）
        import unicodedata
        # 日本語を削除
        slug = ''.join(c for c in title if ord(c) < 128)
        slug = re.sub(r'[^\w\s-]', '', slug.lower())
        slug = re.sub(r'[-\s]+', '-', slug)[:50].strip('-')
        
        if not slug:
            slug = f"article-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        meta_description = content[:160].replace('\n', ' ').strip()
        if not meta_description:
            meta_description = f"{title}について詳しく解説します。"
        
        logger.info(f"フォールバック結果: タイトル={title[:30]}...")
        
        return {
            "title": title,
            "content": content,
            "slug": slug,
            "meta_description": meta_description
        }
    
    @staticmethod
    def build_delimiter_prompt_suffix() -> str:
        """区切り文字形式用のプロンプト末尾を生成"""
        return """

【出力形式 - 区切り文字形式】
必ず以下の区切り文字形式で出力してください。JSON形式は使用しないでください。

===TITLE===
技術的で魅力的なタイトル（最大60文字、特殊文字を含めない）

===SLUG===
appropriate-url-slug（英数字とハイフンのみ、小文字、最大50文字）

===META===
160文字以内のSEO最適化された説明

===CONTENT===
# 記事タイトル

## はじめに
記事の導入部分...

## 本文
詳細な内容...

## まとめ
記事のまとめ...

【重要】
- 区切り文字形式を厳守し、それ以外のテキストは絶対に出力しないでください
- TITLEには特殊文字やJSON構造を含めないでください
- SLUGには必ず英数字とハイフンのみを使用してください
- CONTENTは3000文字以上のMarkdown形式で記述してください
"""