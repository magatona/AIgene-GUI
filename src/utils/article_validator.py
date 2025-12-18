#!/usr/bin/env python3
"""
記事品質検証ユーティリティ

生成された記事の品質を検証します。
"""

import re
import logging
from typing import Dict, Any, Tuple, Optional, List

logger = logging.getLogger(__name__)

class ArticleValidator:
    """記事の品質を検証するクラス"""
    
    @staticmethod
    def validate_article(content: str, title: str) -> Dict[str, Any]:
        """
        記事を検証
        
        Args:
            content: 検証する記事コンテンツ
            title: 記事のタイトル
            
        Returns:
            {
                'valid': bool,
                'errors': List[str],
                'warnings': List[str],
                'metrics': Dict[str, Any]
            }
        """
        errors = []
        warnings = []
        metrics = {}
        
        # 1. 文字数検証
        valid_length, length_error = ArticleValidator.validate_length(content)
        metrics['content_length'] = len(content)
        if not valid_length:
            errors.append(length_error)
        
        # 2. Markdown構造検証
        valid_markdown, markdown_error = ArticleValidator.validate_markdown_structure(content)
        if not valid_markdown:
            warnings.append(markdown_error)
        
        # 3. 生コード検証
        valid_no_raw, raw_error = ArticleValidator.validate_no_raw_code(content)
        if not valid_no_raw:
            errors.append(raw_error)
        
        # 4. タイトル検証
        if not title or len(title.strip()) == 0:
            errors.append("タイトルが空です")
        elif len(title) > 200:
            warnings.append(f"タイトルが長すぎます: {len(title)}文字")
        
        metrics['title_length'] = len(title) if title else 0
        
        # 5. 見出し数をカウント
        heading_count = len(re.findall(r'^#{1,6}\s+', content, re.MULTILINE))
        metrics['heading_count'] = heading_count
        
        if heading_count < 2:
            warnings.append(f"見出しが少なすぎます: {heading_count}個")
        
        # 6. 段落数をカウント
        paragraphs = [p for p in content.split('\n\n') if p.strip()]
        metrics['paragraph_count'] = len(paragraphs)
        
        if len(paragraphs) < 3:
            warnings.append(f"段落が少なすぎます: {len(paragraphs)}個")
        
        valid = len(errors) == 0
        
        return {
            'valid': valid,
            'errors': errors,
            'warnings': warnings,
            'metrics': metrics
        }
    
    @staticmethod
    def validate_length(content: str, min_length: int = 1000, max_length: int = 50000) -> Tuple[bool, Optional[str]]:
        """
        文字数を検証
        
        Args:
            content: 検証する記事コンテンツ
            min_length: 最小文字数（デフォルト: 1,000文字）
            max_length: 最大文字数（デフォルト: 50,000文字）
            
        Returns:
            (valid, error_message)
        """
        length = len(content)
        
        if length < min_length:
            return False, f"文字数が少なすぎます: {length}文字（最小: {min_length}文字）"
        
        if length > max_length:
            return False, f"文字数が多すぎます: {length:,}文字（最大: {max_length:,}文字）"
        
        return True, None
    
    @staticmethod
    def validate_markdown_structure(content: str) -> Tuple[bool, Optional[str]]:
        """
        Markdown構造を検証
        
        Args:
            content: 検証する記事コンテンツ
            
        Returns:
            (valid, error_message)
        """
        # 1. 見出しが存在するか
        headings = re.findall(r'^#{1,6}\s+', content, re.MULTILINE)
        if len(headings) == 0:
            return False, "見出しが見つかりません"
        
        # 2. H1見出しが複数ないか（WordPressではタイトルがH1になるため）
        h1_headings = re.findall(r'^#\s+', content, re.MULTILINE)
        if len(h1_headings) > 1:
            return False, f"H1見出しが複数あります: {len(h1_headings)}個（1個以下にしてください）"
        
        # 3. 見出しレベルが適切か（H1→H2→H3のように段階的）
        heading_levels = []
        for match in re.finditer(r'^(#{1,6})\s+', content, re.MULTILINE):
            level = len(match.group(1))
            heading_levels.append(level)
        
        # 見出しレベルが2段階以上飛んでいないかチェック
        for i in range(1, len(heading_levels)):
            if heading_levels[i] - heading_levels[i-1] > 2:
                return False, f"見出しレベルが不適切です: H{heading_levels[i-1]}からH{heading_levels[i]}に飛んでいます"
        
        return True, None
    
    @staticmethod
    def validate_no_raw_code(content: str) -> Tuple[bool, Optional[str]]:
        """
        生コードが含まれていないことを検証
        
        Args:
            content: 検証する記事コンテンツ
            
        Returns:
            (valid, error_message)
        """
        from src.utils.raw_code_detector import RawCodeDetector
        
        detection_result = RawCodeDetector.detect_raw_code_patterns(content)
        
        if detection_result['severity'] == 'error':
            issues_str = ', '.join(detection_result['issues'])
            return False, f"生コード問題が検出されました: {issues_str}"
        
        return True, None


# テスト用のコード
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # テスト1: 正常な記事
    test_content_valid = """
# テスト記事

## はじめに

これは正常な記事です。文字数も適切で、見出し構造も正しいです。

## セクション1

内容です。

### サブセクション1.1

詳細な内容です。

## セクション2

さらに内容です。

## まとめ

まとめの内容です。
""" * 10  # 文字数を増やす
    
    result = ArticleValidator.validate_article(test_content_valid, "テスト記事")
    print("テスト1: 正常な記事")
    print(f"  valid: {result['valid']}")
    print(f"  errors: {result['errors']}")
    print(f"  warnings: {result['warnings']}")
    print(f"  metrics: {result['metrics']}")
    print()
    
    # テスト2: 文字数が少ない記事
    test_content_short = """
# 短い記事

これは短すぎる記事です。
"""
    
    result = ArticleValidator.validate_article(test_content_short, "短い記事")
    print("テスト2: 文字数が少ない記事")
    print(f"  valid: {result['valid']}")
    print(f"  errors: {result['errors']}")
    print()
    
    # テスト3: 見出し構造が不適切な記事
    test_content_bad_structure = """
# タイトル

## セクション1

##### サブサブサブサブセクション（H2からH5に飛んでいる）

内容です。
""" * 10
    
    result = ArticleValidator.validate_article(test_content_bad_structure, "構造が不適切な記事")
    print("テスト3: 見出し構造が不適切な記事")
    print(f"  valid: {result['valid']}")
    print(f"  errors: {result['errors']}")
    print(f"  warnings: {result['warnings']}")
