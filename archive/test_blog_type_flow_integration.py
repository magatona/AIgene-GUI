#!/usr/bin/env python3
"""
Task 3の実装を検証するテスト
MultiSourceWordPressFlowがblog_typeを記事生成器に正しく渡すことを確認
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator


def test_gemini_blog_type_ai():
    """GeminiArticleGeneratorにblog_type='ai'が渡されることを確認"""
    print("🧪 Test 1: Gemini with blog_type='ai'")
    
    flow = MultiSourceWordPressFlow(provider="gemini", blog_type="ai")
    
    # 記事生成器がGeminiArticleGeneratorのインスタンスであることを確認
    assert isinstance(flow.article_generator, GeminiArticleGenerator), \
        "記事生成器がGeminiArticleGeneratorではありません"
    
    # blog_typeが正しく設定されていることを確認
    assert flow.article_generator.blog_type == "ai", \
        f"blog_typeが'ai'ではありません: {flow.article_generator.blog_type}"
    
    print("✅ Gemini with blog_type='ai' - PASSED")


def test_gemini_blog_type_gaming():
    """GeminiArticleGeneratorにblog_type='gaming'が渡されることを確認"""
    print("\n🧪 Test 2: Gemini with blog_type='gaming'")
    
    flow = MultiSourceWordPressFlow(provider="gemini", blog_type="gaming")
    
    # 記事生成器がGeminiArticleGeneratorのインスタンスであることを確認
    assert isinstance(flow.article_generator, GeminiArticleGenerator), \
        "記事生成器がGeminiArticleGeneratorではありません"
    
    # blog_typeが正しく設定されていることを確認
    assert flow.article_generator.blog_type == "gaming", \
        f"blog_typeが'gaming'ではありません: {flow.article_generator.blog_type}"
    
    print("✅ Gemini with blog_type='gaming' - PASSED")


def test_claude_blog_type_ai():
    """Claude4ArticleGeneratorにblog_type='ai'が渡されることを確認"""
    print("\n🧪 Test 3: Claude4 with blog_type='ai'")
    
    flow = MultiSourceWordPressFlow(provider="claude4", blog_type="ai")
    
    # 記事生成器がClaude4ArticleGeneratorのインスタンスであることを確認
    assert isinstance(flow.article_generator, Claude4ArticleGenerator), \
        "記事生成器がClaude4ArticleGeneratorではありません"
    
    # blog_typeが正しく設定されていることを確認
    assert flow.article_generator.blog_type == "ai", \
        f"blog_typeが'ai'ではありません: {flow.article_generator.blog_type}"
    
    print("✅ Claude4 with blog_type='ai' - PASSED")


def test_claude_blog_type_gaming():
    """Claude4ArticleGeneratorにblog_type='gaming'が渡されることを確認"""
    print("\n🧪 Test 4: Claude4 with blog_type='gaming'")
    
    flow = MultiSourceWordPressFlow(provider="claude4", blog_type="gaming")
    
    # 記事生成器がClaude4ArticleGeneratorのインスタンスであることを確認
    assert isinstance(flow.article_generator, Claude4ArticleGenerator), \
        "記事生成器がClaude4ArticleGeneratorではありません"
    
    # blog_typeが正しく設定されていることを確認
    assert flow.article_generator.blog_type == "gaming", \
        f"blog_typeが'gaming'ではありません: {flow.article_generator.blog_type}"
    
    print("✅ Claude4 with blog_type='gaming' - PASSED")


def test_fallback_with_blog_type():
    """無効なプロバイダーでもblog_typeが正しく渡されることを確認"""
    print("\n🧪 Test 5: Fallback provider with blog_type='gaming'")
    
    flow = MultiSourceWordPressFlow(provider="invalid", blog_type="gaming")
    
    # フォールバックでGeminiArticleGeneratorが使用されることを確認
    assert isinstance(flow.article_generator, GeminiArticleGenerator), \
        "フォールバック時にGeminiArticleGeneratorが使用されていません"
    
    # blog_typeが正しく設定されていることを確認
    assert flow.article_generator.blog_type == "gaming", \
        f"blog_typeが'gaming'ではありません: {flow.article_generator.blog_type}"
    
    print("✅ Fallback provider with blog_type='gaming' - PASSED")


def main():
    """すべてのテストを実行"""
    print("=" * 60)
    print("Task 3 実装検証テスト")
    print("MultiSourceWordPressFlowがblog_typeを記事生成器に渡すことを確認")
    print("=" * 60)
    
    try:
        test_gemini_blog_type_ai()
        test_gemini_blog_type_gaming()
        test_claude_blog_type_ai()
        test_claude_blog_type_gaming()
        test_fallback_with_blog_type()
        
        print("\n" + "=" * 60)
        print("✅ すべてのテストが成功しました！")
        print("=" * 60)
        print("\n📋 検証結果:")
        print("  ✓ GeminiArticleGeneratorにblog_typeが正しく渡される")
        print("  ✓ Claude4ArticleGeneratorにblog_typeが正しく渡される")
        print("  ✓ AIブログタイプとゲーミングブログタイプの両方で動作する")
        print("  ✓ フォールバック時もblog_typeが正しく渡される")
        
    except AssertionError as e:
        print(f"\n❌ テスト失敗: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ エラー: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
