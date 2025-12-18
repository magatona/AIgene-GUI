#!/usr/bin/env python3
"""
記事生成器とインライン商品リンク機能の統合テスト
"""

import os
import logging
from dotenv import load_dotenv

# 環境変数を読み込み
load_dotenv()

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_gemini_with_inline_links():
    """Gemini記事生成器とインライン商品リンクの統合テスト"""
    print("\n" + "="*80)
    print("Gemini記事生成器 + インライン商品リンク統合テスト")
    print("="*80 + "\n")
    
    try:
        from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
        
        generator = GeminiArticleGenerator()
        
        # テストトピック（商品名が含まれやすいトピック）
        test_topic = "2025年最新のゲーミングPCの選び方とおすすめパーツ"
        
        print(f"📝 テストトピック: {test_topic}\n")
        
        # インライン商品リンク有効で記事生成
        print("🔗 インライン商品リンク有効で記事生成中...")
        result = generator.generate_article_with_inline_links(
            topic=test_topic,
            enable_inline_links=True
        )
        
        if result.success:
            print(f"\n✅ 記事生成成功")
            print(f"   モデル: {result.model_used}")
            print(f"   タイトル: {result.title}")
            print(f"   文字数: {len(result.content)}")
            print(f"   インライン商品リンク数: {result.inline_link_count}")
            
            # リンクが含まれているか確認
            amazon_links = result.content.count('](https://www.amazon.co.jp/s?k=')
            print(f"   Amazonリンク数（確認）: {amazon_links}")
            
            # サンプル表示
            if result.inline_link_count > 0:
                print(f"\n📄 記事の一部（最初の500文字）:")
                print("-" * 80)
                print(result.content[:500])
                print("-" * 80)
            
            return True
        else:
            print(f"\n❌ 記事生成失敗: {result.error}")
            return False
            
    except Exception as e:
        print(f"\n❌ テスト実行中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_claude_with_inline_links():
    """Claude記事生成器とインライン商品リンクの統合テスト"""
    print("\n" + "="*80)
    print("Claude記事生成器 + インライン商品リンク統合テスト")
    print("="*80 + "\n")
    
    try:
        from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
        
        generator = Claude4ArticleGenerator()
        
        # テストトピック（商品名が含まれやすいトピック）
        test_topic = "2025年最新のスマートフォンの選び方とおすすめモデル"
        
        print(f"📝 テストトピック: {test_topic}\n")
        
        # インライン商品リンク有効で記事生成
        print("🔗 インライン商品リンク有効で記事生成中...")
        result = generator.generate_article_with_inline_links(
            topic=test_topic,
            enable_inline_links=True
        )
        
        if result.success:
            print(f"\n✅ 記事生成成功")
            print(f"   モデル: {result.model_used}")
            print(f"   タイトル: {result.title}")
            print(f"   文字数: {len(result.content)}")
            print(f"   インライン商品リンク数: {result.inline_link_count}")
            
            # リンクが含まれているか確認
            amazon_links = result.content.count('](https://www.amazon.co.jp/s?k=')
            print(f"   Amazonリンク数（確認）: {amazon_links}")
            
            # サンプル表示
            if result.inline_link_count > 0:
                print(f"\n📄 記事の一部（最初の500文字）:")
                print("-" * 80)
                print(result.content[:500])
                print("-" * 80)
            
            return True
        else:
            print(f"\n❌ 記事生成失敗: {result.error}")
            return False
            
    except Exception as e:
        print(f"\n❌ テスト実行中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_inline_links_disabled():
    """インライン商品リンク無効化テスト"""
    print("\n" + "="*80)
    print("インライン商品リンク無効化テスト")
    print("="*80 + "\n")
    
    try:
        from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
        
        generator = GeminiArticleGenerator()
        
        test_topic = "AIの未来とビジネスへの影響"
        
        print(f"📝 テストトピック: {test_topic}\n")
        
        # インライン商品リンク無効で記事生成
        print("🚫 インライン商品リンク無効で記事生成中...")
        result = generator.generate_article_with_inline_links(
            topic=test_topic,
            enable_inline_links=False
        )
        
        if result.success:
            print(f"\n✅ 記事生成成功")
            print(f"   モデル: {result.model_used}")
            print(f"   タイトル: {result.title}")
            print(f"   文字数: {len(result.content)}")
            print(f"   インライン商品リンク数: {result.inline_link_count}")
            
            if result.inline_link_count == 0:
                print("   ✅ インライン商品リンクが正しく無効化されています")
                return True
            else:
                print("   ❌ インライン商品リンクが無効化されていません")
                return False
        else:
            print(f"\n❌ 記事生成失敗: {result.error}")
            return False
            
    except Exception as e:
        print(f"\n❌ テスト実行中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n" + "="*80)
    print("記事生成器とインライン商品リンク機能の統合テスト")
    print("="*80)
    
    # 環境変数チェック
    print("\n📋 環境変数チェック:")
    print(f"   GEMINI_API_KEY: {'✅ 設定済み' if os.getenv('GEMINI_API_KEY') else '❌ 未設定'}")
    print(f"   CLAUDE_API_KEY: {'✅ 設定済み' if os.getenv('CLAUDE_API_KEY') else '❌ 未設定'}")
    print(f"   AMAZON_PARTNER_TAG: {'✅ 設定済み' if os.getenv('AMAZON_PARTNER_TAG') else '❌ 未設定'}")
    
    results = []
    
    # Geminiテスト
    if os.getenv('GEMINI_API_KEY'):
        results.append(("Gemini + インライン商品リンク", test_gemini_with_inline_links()))
    else:
        print("\n⚠️ GEMINI_API_KEYが設定されていないため、Geminiテストをスキップします")
    
    # Claudeテスト
    if os.getenv('CLAUDE_API_KEY') and os.getenv('GEMINI_API_KEY'):
        results.append(("Claude + インライン商品リンク", test_claude_with_inline_links()))
    else:
        print("\n⚠️ CLAUDE_API_KEYまたはGEMINI_API_KEYが設定されていないため、Claudeテストをスキップします")
    
    # 無効化テスト
    if os.getenv('GEMINI_API_KEY'):
        results.append(("インライン商品リンク無効化", test_inline_links_disabled()))
    
    # 結果サマリー
    print("\n" + "="*80)
    print("テスト結果サマリー")
    print("="*80)
    for test_name, result in results:
        status = "✅ 成功" if result else "❌ 失敗"
        print(f"   {test_name}: {status}")
    
    total_tests = len(results)
    passed_tests = sum(1 for _, result in results if result)
    print(f"\n合計: {passed_tests}/{total_tests} テスト成功")
    
    if passed_tests == total_tests:
        print("\n🎉 すべてのテストが成功しました！")
    else:
        print(f"\n⚠️ {total_tests - passed_tests}個のテストが失敗しました")
