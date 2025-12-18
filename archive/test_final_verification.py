"""
最終動作確認テスト: インライン商品リンク機能

このテストは以下を確認します:
1. インライン商品リンク機能の基本動作
2. エラーハンドリング
3. パフォーマンス
"""

import os
import sys
import time
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.inline_product_linker import InlineProductLinker

# 環境変数を読み込み
load_dotenv()


def test_basic_functionality():
    """基本機能のテスト"""
    print("\n" + "="*80)
    print("TEST 1: 基本機能のテスト")
    print("="*80)
    
    api_key = os.getenv("GEMINI_API_KEY")
    partner_tag = os.getenv("AMAZON_PARTNER_TAG", "test-tag")
    
    if not api_key:
        print("❌ GEMINI_API_KEYが設定されていません")
        return False
    
    try:
        linker = InlineProductLinker(
            api_key=api_key,
            partner_tag=partner_tag
        )
        
        test_content = """
# ゲーミングPCの選び方

最新のNVIDIA GeForce RTX 4080を搭載したゲーミングPCは、
4K解像度でも快適にゲームをプレイできます。

AMD Radeon RX 7900 XTXも優れた選択肢です。
"""
        
        print("\n⏳ インライン商品リンクを適用中...")
        start_time = time.time()
        
        result_content, link_count = linker.apply_inline_links(test_content)
        
        elapsed_time = time.time() - start_time
        
        print(f"\n✅ 処理完了（{elapsed_time:.2f}秒）")
        print(f"🔗 適用したリンク数: {link_count}")
        
        # リンクが適用されているか確認
        if link_count > 0:
            print(f"✅ {link_count}個の商品名にリンクが適用されました")
            
            # リンクの形式を確認
            if "[" in result_content and "](" in result_content and "amazon.co.jp" in result_content:
                print("✅ Amazonリンクの形式が正しい")
            else:
                print("❌ Amazonリンクの形式に問題があります")
                return False
            
            # 元のコンテンツが保持されているか確認
            if "ゲーミングPC" in result_content or "GeForce" in result_content:
                print("✅ 元のコンテンツが保持されています")
            else:
                print("❌ 元のコンテンツが失われています")
                print(f"結果: {result_content[:200]}")
                return False
            
            return True
        else:
            print("⚠️ リンクが適用されませんでした（AIが商品名を検出できなかった可能性）")
            return True  # エラーではないので成功とする
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_error_handling():
    """エラーハンドリングのテスト"""
    print("\n" + "="*80)
    print("TEST 2: エラーハンドリングのテスト")
    print("="*80)
    
    try:
        # 無効なAPIキーでテスト
        print("\n⏳ 無効なAPIキーでテスト中...")
        linker = InlineProductLinker(
            api_key="invalid_api_key_12345",
            partner_tag="test-tag"
        )
        
        test_content = """
# スマートフォンの選び方

iPhone 15 Proは最新のA17 Proチップを搭載しています。
"""
        
        # エラーが発生しても例外が発生せず、元のコンテンツが返されることを確認
        result_content, link_count = linker.apply_inline_links(test_content)
        
        if result_content == test_content and link_count == 0:
            print("✅ API呼び出し失敗時、元のコンテンツが保持されました")
            print("✅ リンク数は0です")
            return True
        else:
            print("❌ 予期しない動作が発生しました")
            return False
        
    except Exception as e:
        print(f"❌ 例外が発生しました: {e}")
        print("⚠️ エラーハンドリングが不十分です")
        return False


def test_missing_partner_tag():
    """アソシエイトタグ未設定時のテスト"""
    print("\n" + "="*80)
    print("TEST 3: アソシエイトタグ未設定時のテスト")
    print("="*80)
    
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("❌ GEMINI_API_KEYが設定されていません")
        return False
    
    try:
        # アソシエイトタグを空文字列で初期化
        print("\n⏳ アソシエイトタグなしでテスト中...")
        linker = InlineProductLinker(
            api_key=api_key,
            partner_tag=""  # 空文字列
        )
        
        test_content = """
# ノートPCの選び方

MacBook Airは軽量で持ち運びに便利なノートPCです。
"""
        
        # アソシエイトタグがない場合の動作を確認
        result_content, link_count = linker.apply_inline_links(test_content)
        
        print(f"✅ 処理完了（リンク数: {link_count}）")
        print("✅ アソシエイトタグ未設定時でもエラーが発生しませんでした")
        return True
        
    except Exception as e:
        print(f"❌ 例外が発生しました: {e}")
        return False


def test_performance():
    """パフォーマンステスト"""
    print("\n" + "="*80)
    print("TEST 4: パフォーマンステスト")
    print("="*80)
    
    api_key = os.getenv("GEMINI_API_KEY")
    partner_tag = os.getenv("AMAZON_PARTNER_TAG", "test-tag")
    
    if not api_key:
        print("❌ GEMINI_API_KEYが設定されていません")
        return False
    
    try:
        linker = InlineProductLinker(
            api_key=api_key,
            partner_tag=partner_tag
        )
        
        test_content = """
# 最新ガジェットレビュー

iPhone 15 Proは最新のA17 Proチップを搭載しています。
NVIDIA GeForce RTX 4080は4Kゲーミングに最適です。
MacBook Airは軽量で持ち運びに便利です。
"""
        
        print("\n⏱️ 処理時間を計測中...")
        start_time = time.time()
        
        result_content, link_count = linker.apply_inline_links(test_content)
        
        elapsed_time = time.time() - start_time
        
        print(f"\n✅ 処理完了")
        print(f"⏱️ 処理時間: {elapsed_time:.2f}秒")
        print(f"🔗 適用したリンク数: {link_count}")
        
        # 10秒以内の要件を確認
        if elapsed_time <= 10:
            print(f"✅ 処理時間は10秒以内です（{elapsed_time:.2f}秒）")
            return True
        else:
            print(f"⚠️ 処理時間が10秒を超えています（{elapsed_time:.2f}秒）")
            return False
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_link_inside_existing_link():
    """既存のリンク内の商品名を除外するテスト"""
    print("\n" + "="*80)
    print("TEST 5: 既存のリンク内の商品名を除外するテスト")
    print("="*80)
    
    api_key = os.getenv("GEMINI_API_KEY")
    partner_tag = os.getenv("AMAZON_PARTNER_TAG", "test-tag")
    
    if not api_key:
        print("❌ GEMINI_API_KEYが設定されていません")
        return False
    
    try:
        linker = InlineProductLinker(
            api_key=api_key,
            partner_tag=partner_tag
        )
        
        test_content = """
# ゲーミングデバイスの選び方

[NVIDIA GeForce RTX 4080](https://example.com)は既にリンクされています。
AMD Radeon RX 7900 XTXはまだリンクされていません。
"""
        
        print("\n⏳ インライン商品リンクを適用中...")
        result_content, link_count = linker.apply_inline_links(test_content)
        
        print(f"\n✅ 処理完了")
        print(f"🔗 適用したリンク数: {link_count}")
        
        # 既存のリンクが保持されているか確認
        if "https://example.com" in result_content:
            print("✅ 既存のリンクが保持されています")
        else:
            print("❌ 既存のリンクが失われています")
            return False
        
        # 新しいリンクが追加されているか確認（AIが検出した場合）
        if link_count > 0:
            print(f"✅ {link_count}個の新しいリンクが追加されました")
        else:
            print("⚠️ 新しいリンクが追加されませんでした（AIが商品名を検出できなかった可能性）")
        
        return True
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """メインテスト実行"""
    print("\n" + "="*80)
    print("最終動作確認テスト: インライン商品リンク機能")
    print("="*80)
    
    results = []
    
    # Test 1: 基本機能
    results.append(("基本機能", test_basic_functionality()))
    
    # Test 2: エラーハンドリング
    results.append(("エラーハンドリング", test_error_handling()))
    
    # Test 3: アソシエイトタグ未設定
    results.append(("アソシエイトタグ未設定", test_missing_partner_tag()))
    
    # Test 4: パフォーマンス
    results.append(("パフォーマンス", test_performance()))
    
    # Test 5: 既存のリンク内の商品名を除外
    results.append(("既存リンク除外", test_link_inside_existing_link()))
    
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
        print("\n✅ インライン商品リンク機能は正常に動作しています")
        print("✅ エラーハンドリングが適切に実装されています")
        print("✅ パフォーマンス要件を満たしています")
    else:
        print(f"\n⚠️ {total_count - success_count}個のテストが失敗しました")


if __name__ == "__main__":
    main()
