#!/usr/bin/env python3
"""
区切り文字形式のテスト

JSON形式の代替として、区切り文字を使った形式をテストします。
"""

import re
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DelimiterParser:
    """区切り文字形式のパーサー"""
    
    @staticmethod
    def parse_response(response_text: str) -> Dict[str, Any]:
        """区切り文字形式のレスポンスを解析"""
        try:
            # 区切り文字のパターン
            sections = {
                'title': r'===TITLE===(.*?)(?===\w+===|$)',
                'slug': r'===SLUG===(.*?)(?===\w+===|$)',
                'meta_description': r'===META===(.*?)(?===\w+===|$)',
                'content': r'===CONTENT===(.*?)(?===\w+===|$)'
            }
            
            result = {}
            
            for key, pattern in sections.items():
                match = re.search(pattern, response_text, re.DOTALL)
                if match:
                    value = match.group(1).strip()
                    result[key] = value
                    logger.info(f"✅ {key}を抽出: {value[:50]}...")
                else:
                    logger.warning(f"⚠️ {key}が見つかりません")
                    result[key] = ""
            
            # 必須フィールドが空の場合はフォールバック
            if not result.get('title') or not result.get('content'):
                logger.warning("必須フィールドが不足しています。フォールバック処理を実行します。")
                return DelimiterParser._parse_fallback(response_text)
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 解析エラー: {e}")
            return DelimiterParser._parse_fallback(response_text)
    
    @staticmethod
    def _parse_fallback(text: str) -> Dict[str, Any]:
        """フォールバック処理"""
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
            from datetime import datetime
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

def test_delimiter_format():
    """区切り文字形式のテスト"""
    print("🧪 区切り文字形式テスト開始")
    
    # テストデータ1: 正常な区切り文字形式
    test_response1 = """
===TITLE===
AIが変える2025年のビジネス戦略

===SLUG===
ai-business-strategy-2025

===META===
2025年のAIトレンドとビジネスへの影響について詳しく解説します。最新技術と実践的な活用法を紹介。

===CONTENT===
# AIが変える2025年のビジネス戦略

## はじめに

2025年、AI技術はビジネスの根幹を変えようとしています。

## AI技術の最新動向

最新のAI技術について詳しく見ていきましょう。

## まとめ

AIの活用により、ビジネスは大きく変化していくでしょう。
"""
    
    # テストデータ2: 区切り文字が不完全な場合
    test_response2 = """
# AIツールの選び方

AIツールを選ぶ際のポイントについて説明します。

## 重要なポイント

1. 使いやすさ
2. 機能性
3. コスト

## まとめ

適切なAIツールを選ぶことで、作業効率が大幅に向上します。
"""
    
    parser = DelimiterParser()
    
    # テスト1
    print("\n📝 テスト1: 正常な区切り文字形式")
    result1 = parser.parse_response(test_response1)
    print(f"タイトル: {result1['title']}")
    print(f"スラッグ: {result1['slug']}")
    print(f"メタ: {result1['meta_description']}")
    print(f"本文文字数: {len(result1['content'])}")
    
    # テスト2
    print("\n📝 テスト2: フォールバック処理")
    result2 = parser.parse_response(test_response2)
    print(f"タイトル: {result2['title']}")
    print(f"スラッグ: {result2['slug']}")
    print(f"メタ: {result2['meta_description']}")
    print(f"本文文字数: {len(result2['content'])}")
    
    print("\n✅ 区切り文字形式テスト完了")

if __name__ == "__main__":
    test_delimiter_format()