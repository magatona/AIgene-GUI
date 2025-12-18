#!/usr/bin/env python3
"""
生コードクリーニングユーティリティ

記事内の生コード（Base64画像、JSON構造、プロンプト指示など）を除去します。
"""

import re
import json
import logging
from typing import Tuple, Dict, Any, Optional

logger = logging.getLogger(__name__)

class RawCodeCleaner:
    """生コードを除去してクリーンな記事を生成するクラス"""
    
    @staticmethod
    def clean_content(content: str) -> Tuple[str, Dict[str, Any]]:
        """
        生コードを除去
        
        Args:
            content: クリーニングする記事コンテンツ
            
        Returns:
            (cleaned_content, cleaning_report)
        """
        original_length = len(content)
        operations = []
        removed_patterns = []
        
        cleaned = content
        
        # 1. Base64画像を除去（最優先）
        cleaned, base64_count = RawCodeCleaner.remove_base64_images(cleaned)
        if base64_count > 0:
            operations.append(f'Base64画像を{base64_count}個除去')
            removed_patterns.append('base64_images')
        
        # 2. JSONブロックを除去
        before_len = len(cleaned)
        cleaned = RawCodeCleaner.remove_json_blocks(cleaned)
        if len(cleaned) < before_len:
            operations.append('JSONブロックを除去')
            removed_patterns.append('json_blocks')
        
        # 3. プロンプト指示を除去
        before_len = len(cleaned)
        cleaned = RawCodeCleaner.remove_prompt_instructions(cleaned)
        if len(cleaned) < before_len:
            operations.append('プロンプト指示を除去')
            removed_patterns.append('prompt_instructions')
        
        cleaned_length = len(cleaned)
        
        report = {
            'cleaned': len(operations) > 0,
            'operations': operations,
            'removed_patterns': removed_patterns,
            'original_length': original_length,
            'cleaned_length': cleaned_length
        }
        
        return cleaned, report
    
    @staticmethod
    def remove_base64_images(content: str) -> Tuple[str, int]:
        """
        Base64エンコードされた画像を除去
        
        Args:
            content: クリーニングする記事コンテンツ
            
        Returns:
            (cleaned_content, removed_count)
        """
        # data:image/png;base64,... の形式を検出して除去
        pattern = r'!\[([^\]]*)\]\(data:image/[^;]+;base64,[A-Za-z0-9+/=]+\)'
        
        removed_count = len(re.findall(pattern, content))
        
        if removed_count > 0:
            # プレースホルダーに置換
            cleaned = re.sub(pattern, r'[画像: \1]', content)
            logger.info(f"Base64画像を{removed_count}個除去しました")
            return cleaned, removed_count
        
        return content, 0
    
    @staticmethod
    def remove_json_blocks(content: str) -> str:
        """
        JSONブロック（```json ... ```）を除去
        
        Args:
            content: クリーニングする記事コンテンツ
            
        Returns:
            クリーニングされたコンテンツ
        """
        # ```json ... ``` ブロックを除去
        pattern = r'```json\s*\n.*?\n```'
        cleaned = re.sub(pattern, '', content, flags=re.DOTALL)
        
        if cleaned != content:
            logger.info("JSONブロックを除去しました")
        
        return cleaned
    
    @staticmethod
    def remove_prompt_instructions(content: str) -> str:
        """
        プロンプト指示を除去
        
        Args:
            content: クリーニングする記事コンテンツ
            
        Returns:
            クリーニングされたコンテンツ
        """
        # プロンプト指示のパターン
        patterns = [
            r'以下のトピックについて.*?\n\n',
            r'記事を生成してください.*?\n\n',
            r'【.*出力形式.*】.*?\n\n',
            r'【.*アフィリエイトリンクの適用】.*?(?=\n\n|\n#|$)',
            r'JSON形式を厳守.*?\n',
            r'必ず以下のキーを持つ.*?\n'
        ]
        
        cleaned = content
        for pattern in patterns:
            before_len = len(cleaned)
            cleaned = re.sub(pattern, '', cleaned, flags=re.DOTALL)
            if len(cleaned) < before_len:
                logger.debug(f"プロンプト指示を除去: {pattern[:30]}...")
        
        if cleaned != content:
            logger.info("プロンプト指示を除去しました")
        
        return cleaned
    
    @staticmethod
    def extract_content_from_json_text(text: str) -> Optional[str]:
        """
        JSON構造のテキストからcontentフィールドを抽出
        
        Args:
            text: JSON構造を含むテキスト
            
        Returns:
            抽出されたコンテンツ（失敗時はNone）
        """
        try:
            # JSON部分を抽出
            json_match = re.search(r'\{.*"content"\s*:\s*".*?\}', text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                
                if 'content' in data:
                    content = data['content']
                    # エスケープ文字を変換
                    content = content.replace('\\n', '\n').replace('\\r', '\r')
                    content = content.replace('\\"', '"').replace("\\'", "'")
                    logger.info("JSON構造からcontentフィールドを抽出しました")
                    return content
        except Exception as e:
            logger.debug(f"JSON抽出失敗: {e}")
        
        return None
    
    @staticmethod
    def remove_duplicate_titles(content: str, title: str) -> str:
        """
        重複したタイトルを除去
        
        Args:
            content: クリーニングする記事コンテンツ
            title: 記事のタイトル
            
        Returns:
            クリーニングされたコンテンツ
        """
        if not title:
            return content
        
        lines = content.split('\n')
        
        # 最初の行がMarkdownのH1タイトルで、記事タイトルと一致する場合は除去
        if lines and lines[0].strip().startswith('# '):
            first_line_title = lines[0].strip()[2:].strip()
            if first_line_title == title or first_line_title in title or title in first_line_title:
                # タイトル行を除去
                lines = lines[1:]
                # 空行も除去
                while lines and not lines[0].strip():
                    lines = lines[1:]
                logger.debug("重複したタイトルを除去しました")
        
        return '\n'.join(lines)


# テスト用のコード
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # テスト1: Base64画像の除去
    test_content_with_base64 = """
# テスト記事

本文です。

![テスト画像](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==)

続きの本文です。
"""
    
    cleaned, report = RawCodeCleaner.clean_content(test_content_with_base64)
    print("テスト1: Base64画像の除去")
    print(f"  cleaned: {report['cleaned']}")
    print(f"  operations: {report['operations']}")
    print(f"  original_length: {report['original_length']}")
    print(f"  cleaned_length: {report['cleaned_length']}")
    print(f"  結果: {cleaned[:100]}...")
    print()
    
    # テスト2: JSONブロックの除去
    test_content_with_json = """
# テスト記事

```json
{
  "title": "テスト",
  "content": "本文"
}
```

本文です。
"""
    
    cleaned, report = RawCodeCleaner.clean_content(test_content_with_json)
    print("テスト2: JSONブロックの除去")
    print(f"  cleaned: {report['cleaned']}")
    print(f"  operations: {report['operations']}")
    print()
    
    # テスト3: プロンプト指示の除去
    test_content_with_prompt = """
以下のトピックについて記事を生成してください。

# テスト記事

本文です。
"""
    
    cleaned, report = RawCodeCleaner.clean_content(test_content_with_prompt)
    print("テスト3: プロンプト指示の除去")
    print(f"  cleaned: {report['cleaned']}")
    print(f"  operations: {report['operations']}")
    print(f"  結果: {cleaned[:100]}...")
