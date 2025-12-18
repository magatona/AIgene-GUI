#!/usr/bin/env python3
"""
生コード検出ユーティリティ

記事内の生コードパターン（Base64画像、JSON構造、プロンプト指示など）を検出します。
"""

import re
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class RawCodeDetector:
    """生コードパターンを検出するユーティリティクラス"""
    
    @staticmethod
    def detect_raw_code_patterns(content: str) -> Dict[str, Any]:
        """
        生コードパターンを検出
        
        Args:
            content: 検査する記事コンテンツ
            
        Returns:
            {
                'has_issues': bool,
                'issues': List[str],
                'severity': str,  # 'none', 'warning', 'error'
                'details': Dict[str, Any]
            }
        """
        issues = []
        details = {}
        severity = 'none'
        
        # 1. Base64画像の検出（最優先）
        if RawCodeDetector.has_base64_images(content):
            base64_count = RawCodeDetector.count_base64_images(content)
            issues.append(f'Base64エンコードされた画像が{base64_count}個含まれています')
            details['base64_images'] = base64_count
            severity = 'error'  # Base64画像は重大な問題
        
        # 2. 異常な文字数の検出
        if RawCodeDetector.is_excessive_length(content):
            length = len(content)
            issues.append(f'異常な文字数です: {length:,}文字')
            details['content_length'] = length
            severity = 'error'
        
        # 3. コードブロックの数をチェック
        code_block_count = RawCodeDetector.count_code_blocks(content)
        if code_block_count > 10:
            issues.append(f'コードブロックが多すぎます: {code_block_count}個')
            details['code_blocks'] = code_block_count
            if severity == 'none':
                severity = 'warning'
        
        # 4. JSON構造の検出
        if RawCodeDetector.has_json_structure(content):
            issues.append('JSON構造が含まれています')
            details['has_json'] = True
            if severity == 'none':
                severity = 'warning'
        
        # 5. プロンプト指示の検出
        if RawCodeDetector.has_prompt_instructions(content):
            issues.append('プロンプト指示が含まれています')
            details['has_prompt'] = True
            if severity == 'none':
                severity = 'warning'
        
        has_issues = len(issues) > 0
        
        return {
            'has_issues': has_issues,
            'issues': issues,
            'severity': severity,
            'details': details
        }
    
    @staticmethod
    def has_base64_images(content: str) -> bool:
        """
        Base64エンコードされた画像が含まれているかチェック
        
        Args:
            content: 検査する記事コンテンツ
            
        Returns:
            Base64画像が含まれている場合True
        """
        # data:image/png;base64, または data:image/jpeg;base64, を検出
        pattern = r'data:image/[^;]+;base64,[A-Za-z0-9+/=]{100,}'
        return bool(re.search(pattern, content))
    
    @staticmethod
    def count_base64_images(content: str) -> int:
        """
        Base64画像の数をカウント
        
        Args:
            content: 検査する記事コンテンツ
            
        Returns:
            Base64画像の数
        """
        pattern = r'data:image/[^;]+;base64,'
        return len(re.findall(pattern, content))
    
    @staticmethod
    def is_excessive_length(content: str, threshold: int = 100000) -> bool:
        """
        異常な文字数をチェック
        
        Args:
            content: 検査する記事コンテンツ
            threshold: 異常と判断する文字数の閾値（デフォルト: 100,000文字）
            
        Returns:
            異常な文字数の場合True
        """
        return len(content) > threshold
    
    @staticmethod
    def count_code_blocks(content: str) -> int:
        """
        コードブロック（```）の数をカウント
        
        Args:
            content: 検査する記事コンテンツ
            
        Returns:
            コードブロックの数
        """
        # ``` で始まるコードブロックをカウント
        pattern = r'```'
        matches = re.findall(pattern, content)
        # ペアで数えるため2で割る
        return len(matches) // 2
    
    @staticmethod
    def has_json_structure(content: str) -> bool:
        """
        JSON構造が含まれているかチェック
        
        Args:
            content: 検査する記事コンテンツ
            
        Returns:
            JSON構造が含まれている場合True
        """
        # JSON構造のパターン
        patterns = [
            r'\{\s*"title"\s*:',
            r'\{\s*"content"\s*:',
            r'\{\s*"slug"\s*:',
            r'```json'
        ]
        
        for pattern in patterns:
            if re.search(pattern, content):
                return True
        
        return False
    
    @staticmethod
    def has_prompt_instructions(content: str) -> bool:
        """
        プロンプト指示が含まれているかチェック
        
        Args:
            content: 検査する記事コンテンツ
            
        Returns:
            プロンプト指示が含まれている場合True
        """
        # プロンプト指示のパターン
        patterns = [
            r'以下のトピックについて',
            r'記事を生成してください',
            r'出力形式',
            r'【.*アフィリエイトリンクの適用】',
            r'JSON形式を厳守',
            r'必ず以下のキーを持つ'
        ]
        
        for pattern in patterns:
            if re.search(pattern, content):
                return True
        
        return False


# テスト用のコード
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # テスト1: Base64画像の検出
    test_content_with_base64 = """
    # テスト記事
    
    本文です。
    
    ![画像](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==)
    
    続きの本文です。
    """
    
    result = RawCodeDetector.detect_raw_code_patterns(test_content_with_base64)
    print("テスト1: Base64画像検出")
    print(f"  has_issues: {result['has_issues']}")
    print(f"  severity: {result['severity']}")
    print(f"  issues: {result['issues']}")
    print()
    
    # テスト2: 正常な記事
    test_content_normal = """
    # 正常な記事
    
    これは正常な記事です。
    
    ## セクション1
    
    内容です。
    """
    
    result = RawCodeDetector.detect_raw_code_patterns(test_content_normal)
    print("テスト2: 正常な記事")
    print(f"  has_issues: {result['has_issues']}")
    print(f"  severity: {result['severity']}")
    print()
    
    # テスト3: 異常な文字数
    test_content_long = "a" * 150000
    
    result = RawCodeDetector.detect_raw_code_patterns(test_content_long)
    print("テスト3: 異常な文字数")
    print(f"  has_issues: {result['has_issues']}")
    print(f"  severity: {result['severity']}")
    print(f"  issues: {result['issues']}")
