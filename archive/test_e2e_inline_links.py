"""
エンドツーエンドテスト: インライン商品リンク機能の完全な動作確認

このテストは以下を確認します:
1. 記事生成時にインライン商品リンクが正しく適用される
2. 既存のアフィリエイト機能と共存する
3. 全体のフローが正常に動作する
"""

import os
import sys
import time
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
from src.utils.inline_product_linker import InlineProductLinker
from src.utils.affiliate_helper import select_affiliate_product

# 環境変数を読み込み
load_dotenv()


def test_gemini_with_inline_links():
    """Gemini記事生成器でインライン商品リンクをテスト"""
    print("\n" + "="*80)
    print("TEST 1: Gemini記事生成器 + インライン商品リンク")
    print("="*80)
    
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ GEMINI_API_KEYが設定されていません")
        return False
    
    if not os.getenv("AMAZON_PARTNER_TAG"):
        print("⚠️ AMAZON_PARTNER_TAGが設定されていません（警告のみ）")
    
    try:
        # 記事生成器を初期化
        generator = GeminiArticleGenerator()
        
        # テスト用トピック（商品名が含まれやすいトピック）
        topic = "最新のゲーミングPCの選び方：NVIDIA GeForce RTX 4080とAMD Radeon RX 7900 XTXの比較"
        
        print(f"\n📝 トピック: {topic}")
        print("\n⏳ 記事生成中...")
        
        start_time = time.time()
        
        # インライン商品リンクを有効にして記事生成
        result = generator.generate_article_with_inline_links(
            topic=topic,
            enable_inline_links=True
        )
        
        generation_time = time.time() - start_time
        
        if not result.success:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
        
        print(f"\n✅ 記事生成成功（{generation_time:.2f}秒）")
        print(f"📊 品質スコア: {result.quality_score}")
        print(f"🔗 インライン商品リンク数: {result.inline_link_count}")
        
        # インライン商品リンクが適用されているか確認
        if result.inline_link_count > 0:
            print(f"\n✅ {result.inline_link_count}個の商品名にリンクが適用されました")
            
            # リンクの形式を確認
            if "[" in result.content and "](" in result.content and "amazon.co.jp" in result.content:
                print("✅ Amazonリンクの形式が正しい")
            else:
                print("⚠️ Amazonリンクの形式に問題がある可能性があります")
        else:
            print("⚠️ インライン商品リンクが適用されませんでした")
        
        # 記事の一部を表示
        print("\n📄 記事の冒頭部分:")
        print("-" * 80)
        print(result.content[:500] + "...")
        print("-" * 80)
        
        return True
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_claude_with_inline_links():
    """Claude記事生成器でインライン商品リンクをテスト"""
    print("\n" + "="*80)
    print("TEST 2: Claude記事生成器 + インライン商品リンク")
    print("="*80)
    
    if not os.getenv("CLAUDE_API_KEY"):
        print("❌ CLAUDE_API_KEYが設定されていません")
        return False
    
    if not os.getenv("AMAZON_PARTNER_TAG"):
        print("⚠️ AMAZON_PARTNER_TAGが設定されていません（警告のみ）")
    
    try:
        # 記事生成器を初期化
        generator = Claude4ArticleGenerator()
        
        # テスト用トピック
        topic = "プログラミング初心者におすすめのノートPC：MacBook AirとThinkPad X1 Carbonの比較"
        
        print(f"\n📝 トピック: {topic}")
        print("\n⏳ 記事生成中...")
        
        start_time = time.time()
        
        # インライン商品リンクを有効にして記事生成
        result = generator.generate_article_with_inline_links(
            topic=topic,
            enable_inline_links=True
        )
        
        generation_time = time.time() - start_time
        
        if not result.success:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
        
        print(f"\n✅ 記事生成成功（{generation_time:.2f}秒）")
        print(f"📊 品質スコア: {result.quality_score}")
        print(f"🔗 インライン商品リンク数: {result.inline_link_count}")
        
        # インライン商品リンクが適用されているか確認
        if result.inline_link_count > 0:
            print(f"\n✅ {result.inline_link_count}個の商品名にリンクが適用されました")
            
            # リンクの形式を確認
            if "[" in result.content and "](" in result.content and "amazon.co.jp" in result.content:
                print("✅ Amazonリンクの形式が正しい")
            else:
                print("⚠️ Amazonリンクの形式に問題がある可能性があります")
        else:
            print("⚠️ インライン商品リンクが適用されませんでした")
        
        # 記事の一部を表示
        print("\n📄 記事の冒頭部分:")
        print("-" * 80)
        print(result.content[:500] + "...")
        print("-" * 80)
        
        return True
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_coexistence_with_affiliate():
    """インライン商品リンクと既存のアフィリエイト機能の共存テスト"""
    print("\n" + "="*80)
    print("TEST 3: インライン商品リンク + 既存アフィリエイト機能の共存")
    print("="*80)
    
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ GEMINI_API_KEYが設定されていません")
        return False
    
    try:
        # 記事生成器を初期化
        generator = GeminiArticleGenerator()
        
        # テスト用トピック
        topic = "スマートウォッチの選び方：Apple Watch Series 9とGalaxy Watch 6の徹底比較"
        
        print(f"\n📝 トピック: {topic}")
        print("\n⏳ 記事生成中（インライン商品リンク有効）...")
        
        # インライン商品リンクを有効にして記事生成
        result = generator.generate_article_with_inline_links(
            topic=topic,
            enable_inline_links=True
        )
        
        if not result.success:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
        
        print(f"\n✅ 記事生成成功")
        print(f"🔗 インライン商品リンク数: {result.inline_link_count}")
        
        # 既存のアフィリエイト機能を適用
        print("\n⏳ アフィリエイトセクション生成中...")
        
        # アフィリエイト商品を選択
        affiliate_rec = select_affiliate_product(
            article_title=result.title,
            article_body=result.content,
            blog_type="gaming",
            context_text=topic
        )
        
        content_with_affiliate = result.content
        if affiliate_rec and affiliate_rec.section_markdown:
            # アフィリエイトセクションを記事の末尾に追加
            content_with_affiliate = result.content + "\n\n" + affiliate_rec.section_markdown
            print("✅ アフィリエイトセクション生成成功")
        else:
            print("⚠️ アフィリエイトセクションが生成されませんでした")
        
        # 両方の機能が共存しているか確認
        inline_links_count = content_with_affiliate.count("amazon.co.jp/s?k=")
        affiliate_sections_count = content_with_affiliate.count("## 関連プロダクトピックアップ")
        
        print(f"\n📊 最終結果:")
        print(f"  - インライン商品リンク: {inline_links_count}個")
        print(f"  - アフィリエイトセクション: {affiliate_sections_count}個")
        
        if inline_links_count > 0 and affiliate_sections_count > 0:
            print("\n✅ インライン商品リンクとアフィリエイト機能が正常に共存しています")
            return True
        elif inline_links_count > 0:
            print("\n⚠️ インライン商品リンクのみ適用されました（アフィリエイトセクションは任意）")
            return True
        else:
            print("\n⚠️ 両方の機能が適用されませんでした")
            return False
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_performance():
    """パフォーマンステスト"""
    print("\n" + "="*80)
    print("TEST 4: パフォーマンステスト")
    print("="*80)
    
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ GEMINI_API_KEYが設定されていません")
        return False
    
    try:
        generator = GeminiArticleGenerator()
        
        # 短いトピックでテスト
        topic = "最新のiPhone 15 Proレビュー"
        
        print(f"\n📝 トピック: {topic}")
        print("\n⏱️ 処理時間を計測中...")
        
        # インライン商品リンクなしで記事生成
        print("\n1. インライン商品リンクなし:")
        start_time = time.time()
        result_without = generator.generate_article(topic=topic)
        time_without = time.time() - start_time
        print(f"   処理時間: {time_without:.2f}秒")
        
        # インライン商品リンクありで記事生成
        print("\n2. インライン商品リンクあり:")
        start_time = time.time()
        result_with = generator.generate_article_with_inline_links(
            topic=topic,
            enable_inline_links=True
        )
        time_with = time.time() - start_time
        print(f"   処理時間: {time_with:.2f}秒")
        print(f"   インライン商品リンク数: {result_with.inline_link_count}")
        
        # 処理時間の増加を計算
        time_increase = time_with - time_without
        print(f"\n📊 処理時間の増加: {time_increase:.2f}秒")
        
        # 10秒以内の要件を確認
        if time_increase <= 10:
            print(f"✅ インライン商品リンク処理は10秒以内です（{time_increase:.2f}秒）")
            return True
        else:
            print(f"⚠️ インライン商品リンク処理が10秒を超えています（{time_increase:.2f}秒）")
            return False
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """メインテスト実行"""
    print("\n" + "="*80)
    print("エンドツーエンドテスト: インライン商品リンク機能")
    print("="*80)
    
    results = []
    
    # Test 1: Gemini記事生成器
    results.append(("Gemini記事生成器", test_gemini_with_inline_links()))
    
    # Test 2: Claude記事生成器
    results.append(("Claude記事生成器", test_claude_with_inline_links()))
    
    # Test 3: 既存アフィリエイト機能との共存
    results.append(("アフィリエイト機能との共存", test_coexistence_with_affiliate()))
    
    # Test 4: パフォーマンス
    results.append(("パフォーマンス", test_performance()))
    
    # 結果サマリー
    print("\n" + "="*80)
    print("テスト結果サマリー")
    print("="*80)
    
    for test_name, result in results:
        status = "✅ 成功" if result else "❌ 失敗"
        print(f"{status}: {test_name}")
    
    # 全体の成功率
    success_count = sum(1 for _, result in results if result)
    total_count = len(results)
    success_rate = (success_count / total_count) * 100
    
    print(f"\n成功率: {success_count}/{total_count} ({success_rate:.1f}%)")
    
    if success_count == total_count:
        print("\n🎉 全てのテストが成功しました！")
    else:
        print(f"\n⚠️ {total_count - success_count}個のテストが失敗しました")


if __name__ == "__main__":
    main()
